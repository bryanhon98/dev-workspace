#!/usr/bin/env python3
"""Local evidence retrieval and read-only skill discovery; never installs anything."""
import argparse
from collections import Counter, defaultdict
from datetime import datetime, timezone
import glob
import hashlib
import html
import json
import math
import os
from pathlib import Path
import re
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
LIBRARY = ROOT / 'knowledge/reel-library'
IMPORT = LIBRARY / 'imports/2026-11-01-meta'


def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


# Reels ask for comments, follows and saves to hand out a link. That says nothing about a tool, so it is left out.
BAIT_SENTENCE = re.compile(
    r"(?:(?:the (?:creator|caption|reel|post)|it) (?:also |therefore )?"
    r"(?:(?:asks|invites) viewers to (?:like|save|follow|comment|leave a comment)\b|"
    r"offers? (?:(?!\band (?:asks|says)\b).)*\bviewers who (?:follow and )?comment\b|"
    r"contains only a (?:call to action|save prompt)\b)|"
    r"viewers are (?:asked|invited) to (?:like|save|follow|comment)\b|"
    r"the (?:guide|link|prompt|repo|list)(?: and \w+)? (?:goes?|is sent) to viewers who comment\b)", re.I)
BAIT_EXTRA = re.compile(r', (?:and|but) (?:then )?(?:notes|says|describes|credits|explains)\b|\band (?:notes|credits)\b', re.I)
# November insights have no sentence breaks, so only the request itself is cut: "CTA comment TOKEN for guide".
BAIT_GOODS = (r'(?:(?:the|a|my|free|full|setup|install|personal|memory|platform|access|framework|GitHub|repo|DM) )*'
              r'(?:links?|guide|set|list|instructions|setup|training|files|repo|tutorial|notes|codes|methods|framework|access)\b'
              r'(?: tutorial\b| instructions\b)?(?: via DM\b| DM\b)?')
BAIT_PHRASE = re.compile(
    r'(?:\b(?:CTA|Call to action|Invites?|invites?|optional|ends with|ending call|with|asks|[Ww]orkflow|via|follow ?\+?|'
    r'and drives engagement by asking viewers to) )*(?<![-/])\b(?:[Cc]omment|Viewer comments) '
    r'(?:(?:for|to get) ' + BAIT_GOODS + r'|(?:\S+ ){1,2}(?:for|to get) ' + BAIT_GOODS +
    r'|(?:Agent OS|[A-Z0-9]{2,}(?: [A-Z]{2,})*)\b(?: CTA\b| for(?=\W*$)| ' + BAIT_GOODS + r')?|repo(?=\W*$)|prompt(?= grab repo))'
    r'|and drives engagement by asking viewers to comment(?=\W*$)|CTA follow ?\+ ?comment full list|'
    r'(?:offering repo link |Offers 30 commands )?via comment\b(?: instruction\b)?|offers free masterclass for comment|'
    r'(?<=software) comment(?=\W*$)|\blink in bio(?=\W*$)|\bDM guide(?=\W*$)')


def without_bait(text):
    """Drop sentences that only ask for comments, follows or saves; a sentence that also states a fact stays."""
    kept = [s for s in re.split(r'(?<=[.!?])\s+', text or '') if not BAIT_SENTENCE.match(s) or BAIT_EXTRA.search(s)]
    return ' '.join(kept)


def without_bait_phrase(text):
    return re.sub(r'\s{2,}', ' ', BAIT_PHRASE.sub('', text)).strip()


def entities():
    """Supplied November records; the import file keeps the original wording, bait included."""
    found = read_json(IMPORT / 'entities.json')['entities']
    for e in found:
        e['latest_insight'] = without_bait_phrase(e['latest_insight'])
        for source in e['sources']:
            source['insight_snippet'] = without_bait_phrase(source['insight_snippet'])
    return found


TRIAGE_STATUSES = {'skip', 'followed-up'}


def triage():
    """Overlay that hides off-topic reels and marks followed-up ones; unlisted entities are open leads."""
    path = LIBRARY / 'triage.json'  # read at call time so tests can point LIBRARY elsewhere
    if not path.exists():
        return {}
    entries = read_json(path)['entries']
    known = {e['id'] for e in entities()}
    for folder in batch_dirs():
        known |= {r['reel_id'] for r in read_json(folder / 'batch.json')['reels']}
    for entity_id, entry in entries.items():
        if entity_id not in known:
            raise ValueError('Triage refers to unknown entity: ' + entity_id)
        if entry.get('status') not in TRIAGE_STATUSES:
            raise ValueError('Invalid triage status for ' + entity_id)
        if entry['status'] == 'followed-up' and not entry.get('ref'):
            raise ValueError('Followed-up triage entry needs a ref: ' + entity_id)
    return entries


def triage_status(marks, entity_id):
    return marks.get(entity_id, {}).get('status', 'lead')


def catalogue():
    """Curated reel catalogue: one entry per tool or lesson, pointing at every reel that covers it.

    The first reel listed has the best description. Sources must exist and must not also be skipped.
    """
    path = LIBRARY / 'catalogue.json'
    if not path.exists():
        return []
    entries, marks, seen = read_json(path)['entries'], triage(), set()
    old = {e['id'] for e in entities()}
    reels = {r['reel_id'] for folder in batch_dirs() for r in read_json(folder / 'batch.json')['reels']}
    for e in entries:
        if not all(isinstance(e.get(k), str) and e[k].strip() for k in ('id', 'name', 'group', 'does')):
            raise ValueError('Catalogue entry needs id, name, group and does: ' + str(e.get('id')))
        if e['id'] in seen:
            raise ValueError('Duplicate catalogue ID: ' + e['id'])
        seen.add(e['id'])
        if not e['reels'] and not e['old_entries']:
            raise ValueError('Catalogue entry has no source: ' + e['id'])
        for source, known in ((e['reels'], reels), (e['old_entries'], old)):
            for s in source:
                if s not in known:
                    raise ValueError(f"Catalogue entry {e['id']} refers to unknown source: {s}")
                if triage_status(marks, s) == 'skip':
                    raise ValueError(f"Catalogue entry {e['id']} uses a skipped source: {s}")
    return entries


def repeat_reels(entries):
    """November reels that are no entry's main source, mapped to every catalogue entry they name."""
    owner = {o: e['id'] for e in entries for o in e['old_entries']}
    main = {e['primary_source_id'] for e in entities()}
    found = defaultdict(list)
    for row in report_sources():
        if row['source_id'] not in main and row['outcome'] not in ('skipped', 'blocked'):
            for entry_id in dict.fromkeys(owner[n] for n in row['entities'].split(',') if n in owner):
                found[entry_id].append(row)
    return found


def catalogue_coverage():
    """Reels and old entries that are neither catalogued nor skipped, so nothing disappears silently."""
    marks, entries = triage(), catalogue()
    placed = {s for e in entries for s in e['reels'] + e['old_entries']}
    repeats = {r['source_id'] for rows in repeat_reels(entries).values() for r in rows}
    main = {e['primary_source_id'] for e in entities()}
    unnamed = [r['source_id'] for r in report_sources() if r['outcome'] not in ('skipped', 'blocked')
               and r['source_id'] not in main | repeats
               and any(triage_status(marks, n) != 'skip' for n in r['entities'].split(','))]
    open_ids = lambda ids: sorted(i for i in ids if i not in placed and triage_status(marks, i) != 'skip')
    return {'catalogue_entries': len(entries), 'catalogue_already_saved': sum('saved' in e for e in entries),
            'uncatalogued_reels': open_ids(r['reel_id'] for folder in batch_dirs()
                                           for r in read_json(folder / 'batch.json')['reels']),
            'uncatalogued_old_reels': unnamed,
            'uncatalogued_old_entries': open_ids(e['id'] for e in entities() if e['outcome'] != 'skipped')}


def report_sources():
    rows = []
    for number, line in enumerate((IMPORT / 'FULL_REPORT.md').read_text(encoding='utf-8').splitlines(), 1):
        if re.match(r'^\| \d+ \| reel_', line):
            cells = [c.strip() for c in line.strip('|').split('|')]
            if len(cells) != 6:
                raise ValueError(f'Unexpected report table format at line {number}')
            rows.append(dict(zip(('ordinal', 'source_id', 'outcome', 'entities', 'insight', 'url'), cells),
                             report_line=number))
            rows[-1]['insight'] = without_bait_phrase(rows[-1]['insight'])
    return rows


def categories():
    groups = defaultdict(list)
    current = 'Uncategorized in supplied index'
    for line in (IMPORT / 'index.md').read_text(encoding='utf-8').splitlines():
        if line.startswith('## '):
            current = re.sub(r' \(\d+\)$', '', line[3:])
        match = re.search(r'\.\./entities/([^/)]+)\.md', line)
        if match:
            groups[match[1]].append(current)
    return groups


def stats():
    data = read_json(IMPORT / 'entities.json')
    items, rows, groups = data['entities'], report_sources(), categories()
    ids = {e['id'] for e in items}
    if len(ids) != len(items) or data['total_entities'] != len(items):
        raise ValueError('Duplicate entity IDs or inconsistent total')
    if any(not re.fullmatch(r'[a-z0-9-]+', i) for i in ids):
        raise ValueError('Unsafe entity ID')
    if len({r['source_id'] for r in rows}) != len(rows):
        raise ValueError('Duplicate report source IDs')
    if set(groups) - ids:
        raise ValueError('Index refers to unknown entities')
    report_ids = {r['source_id'] for r in rows}
    source_refs = {s['source_id'] for e in items for s in e['sources']}
    unknown = source_refs - report_ids
    if unknown:
        raise ValueError('Entity source not found in report: ' + ', '.join(sorted(unknown)))
    for e in items:
        if e['primary_source_id'] not in report_ids:
            raise ValueError('Unknown primary source: ' + e['id'])
        if not all(isinstance(e[k], str) for k in ('id', 'display_name', 'slug', 'latest_insight', 'outcome')):
            raise ValueError('Invalid entity text fields')
    return {
        'entities': len(items), 'report_sources': len(rows),
        'outcomes': dict(Counter(r['outcome'] for r in rows)),
        'original_index_unique_entities': len(groups),
        'uncategorized_entities': len(ids - set(groups)),
        'entities_with_incomplete_source_lists': sum(e['mention_count'] > len(e['sources']) for e in items),
        'distinct_latest_insights': len({e['latest_insight'] for e in items}),
        'distinct_entity_source_references': len(source_refs),
        'report_sources_without_entity_source_reference': sorted(report_ids - source_refs),
        'upstream_verification': 'not-performed-by-import',
        'original_media_review': 'not-performed-by-import',
    }


def verify():
    for entry in read_json(IMPORT / 'manifest.json')['files']:
        data = (IMPORT / entry['path']).read_bytes()
        if len(data) != entry['bytes'] or hashlib.sha256(data).hexdigest() != entry['sha256']:
            raise ValueError('Archive integrity mismatch: ' + entry['path'])
    for folder in batch_dirs():
        for entry in read_json(folder / 'manifest.json')['files']:
            data = (folder / entry['path']).read_bytes()
            if len(data) != entry['bytes'] or hashlib.sha256(data).hexdigest() != entry['sha256']:
                raise ValueError('Batch integrity mismatch: ' + folder.name + '/' + entry['path'])
    result = stats()
    for path, expected in generated().items():
        if not path.exists() or path.read_text(encoding='utf-8') != expected:
            raise ValueError('Derived file missing or stale; run build: ' + str(path.relative_to(ROOT)))
    return dict(result, archive_hashes_match=True, derived_files_match=True, **catalogue_coverage())


def generated():
    marks = triage()
    all_items, groups = entities(), categories()
    items = [e for e in all_items if triage_status(marks, e['id']) != 'skip']
    counts = Counter(triage_status(marks, e['id']) for e in all_items)
    index = ['# Reel research index', '',
             f"Generated from the {len(all_items):,} supplied entity records. {counts['skip']} records (off-topic, or stray words that are not tools) are hidden",
             '(see [triage.json](triage.json)); the archive under `imports/` is unchanged.',
             f"**{counts['followed-up']} followed up** (already saved, reviewed or installed) and **{counts['lead']} open leads**",
             '(unverified ideas, concepts and showcases; not a list of verified tools).',
             'Categories preserve the supplied index; uncategorized entries remain explicit.',
             '**Start with the [reel catalogue](CATALOGUE.md): one entry per tool, merged from every import.** This page is the older raw list.',
             'Read [coverage and limitations](REVIEW.md) and the [advisor workflow](../ADVISOR.md).', '']
    heading = ['# Supplied entity details', '',
               'Source wording, except that requests to comment for a link are left out. All descriptions below are **unverified reel claims**.',
               '“Latest”, mention counts and outcomes are source labels, not independent verification.',
               'Some descriptions and source lists were already truncated in the supplied export.',
               'Use `python3 scripts/knowledge.py show ID` for the full record and related report rows.', '']
    by_category = defaultdict(list)
    catalogs = {}
    for e in sorted(items, key=lambda x: x['id']):
        catalog = catalogs.setdefault(e['id'][0], list(heading))
        for group in groups.get(e['id'], ['Uncategorized in supplied index']):
            by_category[group].append(e)
        mark = marks.get(e['id'], {})
        status = (f"followed up → `{mark['ref']}`" if mark.get('status') == 'followed-up' else 'open lead')
        catalog.extend([f"## {e['id']}", '', f"**{html.escape(e['display_name'])}** · Source outcome: {e['outcome']} · Triage: {status}", '',
                        f"Reported mentions: {e['mention_count']}; supplied source records: {len(e['sources'])}.", '',
                        html.escape(e['latest_insight']), '', f"Primary: {e['primary_source_id']} — {e['primary_url']}", '',
                        'Supplied URLs:', '', *('- ' + u for u in e['all_urls']), '', 'Supplied source snippets:', ''])
        for source in e['sources']:
            catalog.extend([f"- {source['source_id']} ({source['outcome']}) — {source['url']}",
                            '  ' + html.escape(source['insight_snippet'])])
        catalog.append('')
    for group, entries in sorted(by_category.items()):
        index.extend([f'## {group} ({len(entries)})', ''])
        for e in entries:
            tag = (f"**followed up** → `{marks[e['id']]['ref']}`" if triage_status(marks, e['id']) == 'followed-up'
                   else 'lead')
            index.append(f"- [{html.escape(e['display_name'])}](entities/{e['id'][0]}.md#{e['id']}) — `{e['id']}` — {e['outcome']} — {tag}")
        index.append('')
    output = {LIBRARY / 'index.md': '\n'.join(index),
              LIBRARY / 'coverage.json': json.dumps(stats(), indent=2, ensure_ascii=False) + '\n'}
    if catalogue():
        output[LIBRARY / 'CATALOGUE.md'] = catalogue_page()
    output.update({LIBRARY / 'entities' / (letter + '.md'): '\n'.join(line.rstrip() for line in lines)
                   for letter, lines in catalogs.items()})
    return output


def catalogue_page():
    """Readable catalogue: one line per tool or lesson, grouped by job."""
    reels = {r['reel_id']: r for folder in batch_dirs() for r in read_json(folder / 'batch.json')['reels']}
    urls = {i: r.get('url') for i, r in reels.items()}
    old = {e['id']: e['primary_url'] for e in entities()}
    entries, marks = catalogue(), triage()
    repeats = repeat_reels(entries)
    saved = sum('saved' in e for e in entries)
    groups = defaultdict(list)
    for e in entries:
        groups[e['group']].append(e)
    lines = ['# Reel catalogue', '',
             f'One entry per tool or lesson, merged from every reel import: **{len(entries)} entries**, '
             f'{saved} already saved in this repository and {len(entries) - saved} still only seen in reels.', '',
             'Descriptions restate what the reels claim. **Nothing here has been checked, installed or approved.**',
             'The reel link is the one most focused on that entry; "+N" counts the other saved reels that mention it.',
             'Edit [catalogue.json](catalogue.json), then run `python scripts/knowledge.py build`. '
             f"Hidden reels and words ({sum(m['status'] == 'skip' for m in marks.values())}) are listed with reasons in [triage.json](triage.json).", '']
    for name, items in groups.items():
        anchor = heading_anchor('## ' + name)
        lines.append(f'- [{name}](#{anchor}) ({len(items)})')
    for name, items in groups.items():
        lines += ['', f'## {name}', '']
        for e in sorted(items, key=lambda e: e['name'].casefold()):
            sources = [urls[r] for r in e['reels']] + list(dict.fromkeys(old[o] for o in e['old_entries']))
            again = repeats.get(e['id'], [])
            if e['reels'] and len(reels[e['reels'][0]].get('tools') or []) > 5:
                # Only a long list names it: prefer an older reel that is mostly about this entry.
                sources = [r['url'] for r in again if len(r['entities'].split(',')) <= 3][:1] + sources
            sources += [r['url'] for r in again]
            extra = len(dict.fromkeys(sources)) - 1
            parts = [f"**{e['name']}** — {e['does']}"]
            if e.get('catch'):
                parts.append(f"*Note: {e['catch']}*")
            if e.get('saved'):
                parts.append('Saved as ' + ', '.join(f'`{s}`' for s in [e['saved'], *e.get('also_saved', [])]) + '.')
            parts += [f'[link shown]({u})' for u in e.get('links', [])]
            parts.append(f'[reel]({sources[0]})' + (f' +{extra}' if extra > 0 else ''))
            lines.append('- ' + ' '.join(parts))
    return '\n'.join(lines) + '\n'


def saved_github_records(library_dir):
    """Index linked GitHub project headings across saved category and research notes.

    This is a local, read-only candidate index, not verification of upstream code.
    """
    found = {}
    for path in sorted(library_dir.rglob('*.md')):
        if path.name in {'README.md', 'not-selected.md'} or path.is_symlink():
            continue
        content = path.read_text(encoding='utf-8')
        for section in re.split(r'(?=^#{2,3}\s)', content, flags=re.MULTILINE):
            heading = section.split('\n', 1)[0]
            match = re.match(
                r'^#{2,3}\s+\[([^\]]+)\]\(https://github\.com/([\w.-]+)/([\w.-]+)(?:/[^)]*)?\)',
                heading, flags=re.IGNORECASE)
            if not match:
                continue
            name, owner, repo_name = match.groups()
            repo = f'{owner}/{repo_name.removesuffix(".git")}'.lower()
            document = (Path('github-repos') / path.relative_to(library_dir)).as_posix()
            if repo not in found:
                found[repo] = {
                    'id': 'saved-github:' + repo,
                    'name': name,
                    'collection': 'saved-github',
                    'evidence_status': 'saved-library-research; not-installed-or-security-approved',
                    'purpose': section.split('\n', 1)[-1].strip()[:1200],
                    'source': 'https://github.com/' + repo,
                    'details': document,
                    'catalog_files': [document],
                    '_text': '',
                }
            entry = found[repo]
            if document not in entry['catalog_files']:
                entry['catalog_files'].append(document)
            entry.setdefault('anchors', []).append((document, heading_anchor(heading)))
            entry['_text'] += '\n' + section[:2400]
    return list(found.values())


def decision_records(directory):
    records = []
    for path in sorted(directory.glob('*.json')):
        e = read_json(path)
        if not isinstance(e, dict):
            raise ValueError('Decision note must be a JSON object: ' + path.name)
        # Historical project notes can use 'job'/'date' without a formal decision ID.
        record_id = e.get('id') or path.stem
        task = e.get('task') or e.get('job') or path.stem.replace('-', ' ')
        recorded_at = e.get('recorded_at') or e.get('date')
        records.append({'id': 'decision:' + record_id, 'name': task, 'collection': 'decisions',
                        'evidence_status': 'task-specific-decision; recheck-applicability'
                        if e.get('id') and e.get('task') and e.get('recorded_at')
                        else 'saved-project-note; recheck-applicability',
                        'purpose': task, 'recorded_at': recorded_at,
                        'details': 'knowledge/decisions/' + path.name,
                        '_text': json.dumps(e, ensure_ascii=False)})
    return records


STOP_WORDS = set('''a an and are as at be but by can could do does for from has have how i if in
into is it its like me my of on or our so than that the their them then there these this to too
up us use used using want was we what when where which while who why will with without would you
your out over via any all some one more most very just also only not no should get got make need
https http www com org io html md json github githubusercontent tree blob main master raw'''.split())
# Fields that hold identifiers, hashes or install bookkeeping, not what a tool does.
SKIP_FIELDS = {'sha', 'sha256', 'version', 'revision', 'release_version', 'backup_revision',
               'audit_detail', 'audit_status', 'restore_method', 'restorable', 'scope', 'status',
               'setup_requirements', 'required_tools', 'payload_path', 'bundle', 'backup_source',
               'device_observations', 'device_audits', 'exception_ref', 'exceptions', 'hosts',
               'host_overrides', 'previous_source', 'source_id', 'primary_source_id', 'url',
               'primary_url', 'all_urls', 'mention_count', 'outcome', 'id', 'slug', 'kind',
               'report_line', 'ordinal', 'recorded_at', 'date', 'catalog_decision', 'decision'}
SUFFIXES = ('ational', 'ations', 'ation', 'ions', 'ion', 'ings', 'ing', 'ers', 'er', 'ies',
            'ied', 'es', 'ed', 'ly', 's', 'e')
FIELD_WEIGHTS = {'name': 3.0, 'purpose': 2.0, 'body': 1.0}
EXPANSION_WEIGHT = 0.4
# Lowest value that kept every negative test query empty on 2026-12-15 (see decision note).
MIN_COVERAGE = 0.25
CAPABILITIES = ROOT / 'knowledge/capabilities.json'


def stem(word):
    """Light suffix stripping so 'animations', 'animating' and 'animate' share a key."""
    if any(c.isdigit() for c in word) or len(word) <= 4:
        return word
    for suffix in SUFFIXES:
        if word.endswith(suffix) and len(word) - len(suffix) >= 4:
            word = word[:-len(suffix)]
            if suffix == 'ies' or suffix == 'ied':
                word += 'y'
            break
    return word


def tokens(text):
    return [stem(w) for w in re.findall(r'[a-z0-9]+', str(text).casefold())
            if w not in STOP_WORDS and not re.fullmatch(r'[0-9a-f]{7,}', w)]


def content_text(value, key=None):
    """Values only, without JSON field names or bookkeeping fields."""
    if key in SKIP_FIELDS:
        return ''
    if isinstance(value, dict):
        return ' '.join(content_text(v, k) for k, v in value.items())
    if isinstance(value, list):
        return ' '.join(content_text(v) for v in value)
    if isinstance(value, str):
        return re.sub(r'https?://\S+', lambda m: ' '.join(m[0].split('/')[3:5]), value)
    return ''


def repo_of(url):
    match = re.search(r'github\.com/([\w.-]+)/([\w.-]+)', url or '', re.I)
    return f'{match[1]}/{match[2].removesuffix(".git")}'.lower() if match else None


def heading_anchor(heading):
    """GitHub-style anchor for a Markdown heading, used by catalog: triage refs."""
    text = re.sub(r'^#+\s*', '', heading)
    text = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', text).strip().casefold()
    return re.sub(r'[^\w\- ]', '', text).replace(' ', '-')


def saved_skill_description(component):
    """The saved SKILL.md description for an inventory component, when the repo keeps a copy."""
    folder = component.get('bundle') or component.get('payload_path')
    path = ROOT / folder / 'SKILL.md' if folder else None
    if not path or not path.is_file():
        return ''
    header = re.match(r'---\n(.*?)\n---', path.read_text(encoding='utf-8'), re.S)
    match = re.search(r'^description:\s*(?:[>|]-?\s*\n)?(.+?)(?=^\S|\Z)', header[1], re.M | re.S) if header else None
    return ' '.join(match[1].split()) if match else ''


def capability_vocabulary(path=CAPABILITIES):
    if not path.exists():
        return []
    jobs = read_json(path)['jobs']
    for job in jobs:
        if not job.get('id') or not job.get('triggers') or not job.get('terms'):
            raise ValueError('Capability job needs id, triggers and terms: ' + str(job.get('id')))
    return jobs


def expand_query(query_tokens, jobs):
    """Add a job's other wording when the query uses one of its trigger phrases."""
    present = set(query_tokens)
    matched, extra = [], {}
    for job in jobs:
        if any(set(tokens(t)) <= present for t in job['triggers'] if tokens(t)):
            matched.append(job['id'])
            for term in job['terms'] + job['triggers']:
                for t in tokens(term):
                    if t not in present:
                        extra[t] = EXPANSION_WEIGHT
    return matched, extra


BATCH_FORMAT = 'reel-batch-v1'
REEL_ID = re.compile(r'[A-Za-z0-9_-]{5,40}')
ACCESS = {'watched', 'caption_only', 'not_accessible'}


def batch_dirs(library=None):
    library = library or LIBRARY
    return sorted(p.parent for p in (library / 'imports').glob('*/batch.json'))


REEL_TEXT = ('url', 'saved_at', 'collection', 'creator', 'topic', 'summary', 'caption', 'call_to_action', 'notes')
TOOL_TEXT = ('kind', 'job', 'cost_mentioned')


def field_problems(item, texts, lists):
    """Optional fields may be missing or null; otherwise text must be text and lists must hold only text."""
    bad = [f'{key} must be text or null' for key in texts if not isinstance(item.get(key), (str, type(None)))]
    for key in lists:
        value = item.get(key)
        if value is not None and not (isinstance(value, list) and all(isinstance(v, str) for v in value)):
            bad.append(f'{key} must be a list of text')
    return bad


def check_batch(data, label):
    """Return (reels, problems, warnings) for one reel-batch-v1 file.

    Every field that search reads is type-checked here, because one bad saved batch would
    break every later search.
    """
    problems, warnings = [], []
    if not isinstance(data, dict) or data.get('format') != BATCH_FORMAT:
        return [], [f'{label}: format must be "{BATCH_FORMAT}"'], []
    reels = data.get('reels')
    if not isinstance(reels, list):
        return [], [f'{label}: "reels" must be a list'], []
    for i, reel in enumerate(reels):
        where = f'{label} reel {i + 1}'
        if (not isinstance(reel, dict) or not isinstance(reel.get('reel_id'), str)
                or not REEL_ID.fullmatch(reel['reel_id'])):
            problems.append(where + ': missing or invalid reel_id')
            continue
        bad = field_problems(reel, REEL_TEXT, ('workflow_steps',))
        if not isinstance(reel.get('access'), str) or reel['access'] not in ACCESS:
            bad.append('access must be watched, caption_only or not_accessible')
        tools = reel.get('tools')
        if tools is not None and not isinstance(tools, list):
            bad.append('tools must be a list')
            tools = None
        texts = [reel.get('summary'), reel.get('caption')]
        for n, tool in enumerate(tools or [], 1):
            if not isinstance(tool, dict) or not isinstance(tool.get('name'), str) or not tool['name'].strip():
                bad.append(f'tool {n}: needs a name')
                continue
            bad += [f'tool {n}: {p}' for p in field_problems(tool, TOOL_TEXT, ('links_shown', 'claims'))]
            texts.append(tool.get('job'))
            if not tool.get('job'):
                warnings.append(f'{where} tool {n}: no job, so it is harder to find by purpose')
        problems += [f'{where}: {p}' for p in bad]
        if any(isinstance(t, str) and t.rstrip().endswith(('...', '\u2026')) for t in texts):
            warnings.append(where + ': text looks cut off')
    return reels, problems, warnings


def known_reel_ids(library=None):
    """Reel codes already in the library: the November report plus every imported batch."""
    library = library or LIBRARY
    ids = set()
    ids |= {r['source_id'].removeprefix('reel_') for r in report_sources()}
    for folder in batch_dirs(library):
        ids |= {r['reel_id'] for r in read_json(folder / 'batch.json')['reels']}
    return ids


# The repository is public: other people's full captions and Bryan's save dates stay on this device.
LOCAL_ONLY = ('caption', 'call_to_action', 'saved_at')


def published(reel):
    """The version of a reel that goes in the repository: no private fields and no comment bait."""
    reel = {k: v for k, v in reel.items() if k not in LOCAL_ONLY}
    for field in ('summary', 'notes'):
        if reel.get(field):
            reel[field] = without_bait(reel[field]) or ('The reel names no tool.' if field == 'summary' else None)
    return reel


def import_batch(paths, name, library=None, dry_run=False, today=None):
    """Check Meta reel-batch-v1 files, drop reels already in the library and save the rest.

    LOCAL_ONLY fields go to the Git-ignored .local folder instead of the published batch.
    """
    library = library or LIBRARY
    if not re.fullmatch(r'[a-z0-9-]{1,40}', name):
        raise ValueError('--name must be lowercase letters, digits and hyphens')
    reels, problems, warnings, sources = [], [], [], []
    expanded = [Path(m) for p in paths for m in (sorted(glob.glob(str(p))) or [p])]
    for path in expanded:
        raw = path.read_bytes()
        try:
            data = json.loads(raw.decode('utf-8-sig'))
        except ValueError as error:
            problems.append(f'{path.name}: not valid UTF-8 JSON ({error})')
            continue
        found, bad, warn = check_batch(data, path.name)
        reels += found
        problems += bad
        warnings += warn
        sources.append({'original_name': path.name, 'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()})
    if problems:
        raise ValueError('Batch rejected; nothing saved:\n' + '\n'.join(problems))
    seen, unique, repeated = known_reel_ids(library), [], []
    for reel in reels:
        (repeated if reel['reel_id'] in seen else unique).append(reel)
        seen.add(reel['reel_id'])
    folder = library / 'imports' / f"{today or datetime.now().date().isoformat()}-{name}"
    if folder.exists():
        raise ValueError('Import folder already exists: ' + folder.name)
    report = {'folder': folder.name, 'reels_in_files': len(reels), 'new_reels': len(unique),
              'already_in_library': sorted(r['reel_id'] for r in repeated),
              'access': dict(Counter(r.get('access') for r in unique)),
              'topics': dict(Counter(r.get('topic') for r in unique)),
              'tools_named': sum(len(r.get('tools') or []) for r in unique), 'warnings': warnings,
              'saved': bool(unique) and not dry_run}
    if report['saved']:
        save_batch(library, folder, sources, [published(r) for r in unique])
        private = library / '.local' / (folder.name + '.json')
        private.parent.mkdir(exist_ok=True)
        private.write_text(json.dumps({'reels': unique}, indent=1, ensure_ascii=False) + '\n', encoding='utf-8')
        report['full_captions_kept_locally'] = str(private)
    return report


def save_batch(library, folder, sources, reels):
    """Write both files outside imports/, then rename into place so a batch appears whole or not at all."""
    batch = {'format': BATCH_FORMAT, 'imported_on': folder.name[:10], 'sources': sources, 'reels': reels}
    data = (json.dumps(batch, indent=2, ensure_ascii=False) + '\n').encode('utf-8')
    manifest = {'schema_version': 1, 'imported_on': batch['imported_on'], 'format': BATCH_FORMAT,
                'scope': 'supplied-artifacts-only; reels and upstream tools not independently verified',
                'files': [{'path': 'batch.json', 'bytes': len(data), 'sha256': hashlib.sha256(data).hexdigest()}]}
    folder.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='.import-staging-', dir=library) as staging:
        ready = Path(staging) / folder.name
        ready.mkdir()
        (ready / 'batch.json').write_bytes(data)
        (ready / 'manifest.json').write_bytes((json.dumps(manifest, indent=2) + '\n').encode('utf-8'))
        os.rename(ready, folder)


def batch_records(library=None):
    """Search records for imported reel batches: one per reel and one per tool it names."""
    library = library or LIBRARY
    records = []
    marks = triage()
    for folder in batch_dirs(library):
        details = (folder / 'batch.json').relative_to(library.parent.parent).as_posix()
        for reel in read_json(folder / 'batch.json')['reels']:
            rid = reel['reel_id']
            mark = marks.get(rid, {})
            if reel.get('topic') == 'off_topic' or mark.get('status') == 'skip':
                continue
            records.append({'id': f'reel-batch:{rid}', 'name': f"reel {rid} {reel.get('creator') or ''}".strip(),
                            'collection': 'reel-batch', 'evidence_status': 'unverified-reel-claim; access=' + str(reel.get('access')),
                            'triage': mark.get('status', 'lead'),
                            **({'followed_up_ref': mark['ref']} if mark.get('status') == 'followed-up' else {}),
                            'purpose': reel.get('summary') or '', 'source': reel.get('url'), 'details': details,
                            '_body': {k: reel.get(k) for k in ('caption', 'workflow_steps', 'notes')}})
            for n, tool in enumerate(reel.get('tools') or [], 1):
                links = tool.get('links_shown') or []
                records.append({'id': f'reel-batch:{rid}:{n}', 'name': tool['name'], 'collection': 'reel-batch',
                                'evidence_status': 'unverified-reel-claim; access=' + str(reel.get('access')),
                                'purpose': ' '.join(filter(None, [tool.get('job'), *(tool.get('claims') or [])])),
                                'source': next(iter(links), None) or reel.get('url'), 'details': details,
                                '_body': {'kind': tool.get('kind'), 'links': links},
                                '_tool_name': tool['name'], '_repos': [r for r in map(repo_of, links) if r]})
    return records


def catalogue_records():
    """One search record per catalogue entry, findable by the wording of any reel it merges."""
    reels = {r['reel_id']: r for folder in batch_dirs() for r in read_json(folder / 'batch.json')['reels']}
    old = {e['id']: e for e in entities()}
    records, entries = [], catalogue()
    # A list reel covers many tools, so its wording would match all of them: use it for at most three.
    repeats = repeat_reels(entries)
    wording = {e['id']: list(dict.fromkeys([old[o]['latest_insight'] for o in e['old_entries']] +
                                           [r['insight'] for r in repeats.get(e['id'], [])])) for e in entries}
    uses = Counter(s for e in entries for s in e['reels'] + wording[e['id']])
    for e in entries:
        captions = [[reels[r].get(k) for k in ('summary', 'caption', 'workflow_steps')] for r in e['reels']
                    if uses[r] <= 3 and len(reels[r].get('tools') or []) <= 3]
        # What a reel says about this one tool is safe to use even when the reel lists many.
        names = {' '.join(tokens(n)) for n in [e['name'], re.sub(r'\(.*?\)', '', e['name']), *e.get('aka', [])]} - {''}
        notes = [[t.get('job'), t.get('claims')] for r in e['reels'] for t in reels[r].get('tools') or []
                 if ' '.join(tokens(t['name'])) in names]
        insights = [i for i in wording[e['id']] if uses[i] <= 3]
        urls = [reels[r].get('url') for r in e['reels']] + sorted({old[o]['primary_url'] for o in e['old_entries']})
        urls += [r['url'] for r in repeats.get(e['id'], [])]
        best = reels[e['reels'][0]].get('url') if e['reels'] else old[e['old_entries'][0]]['primary_url']
        records.append({'id': 'reel-catalogue:' + e['id'], 'name': e['name'], 'collection': 'reel-catalogue',
                        'evidence_status': 'unverified-reel-claim', 'purpose': ' '.join(filter(None, [e['does'], e.get('catch')])),
                        'triage': 'followed-up' if e.get('saved') else 'lead', 'source': next(iter(e.get('links', [])), best),
                        'details': 'knowledge/reel-library/CATALOGUE.md', 'sources': e['reels'] + e['old_entries'],
                        '_saved': e.get('saved'), '_body': [e.get('aka', []), captions, notes, insights, urls]})
    return records


def search_records():
    records = catalogue_records()
    marks = triage()
    placed = {s for r in records for s in r['sources']}
    done = placed | {i for i, m in marks.items() if m['status'] == 'skip'}
    open_reports = {e['primary_source_id'] for e in entities() if e['id'] not in done and e['outcome'] != 'skipped'}
    for e in entities():
        status = triage_status(marks, e['id'])
        if e['outcome'] == 'skipped' or status == 'skip' or e['id'] in placed:
            continue
        records.append({'id': 'reel:' + e['id'], 'name': e['display_name'], 'collection': 'reels',
                        'evidence_status': 'unverified-reel-claim', 'triage': status,
                        **({'followed_up_ref': marks[e['id']]['ref']} if status == 'followed-up' else {}),
                        'purpose': e['latest_insight'],
                        'source': e['primary_url'], 'details': f'knowledge/reel-library/entities/{e["id"][0]}.md#{e["id"]}',
                        '_body': e})
    for e in read_json(ROOT / 'inventory.json')['components']:
        records.append({'id': 'inventory:' + e['name'], 'name': e['name'], 'collection': 'inventory',
                        'evidence_status': e.get('audit_status', 'unknown'), 'purpose': e.get('purpose', ''),
                        'source': e.get('github_url', e.get('source')), 'details': 'inventory.json',
                        'version': e.get('version'), 'restorable': e.get('restorable', False),
                        **({'install_status': e['status']} if e.get('status') else {}),
                        '_body': [e, saved_skill_description(e)]})
    for e in read_json(ROOT / 'github-repos/reviews.json')['repositories']:
        records.append({'id': 'review:' + e['repo'], 'name': e['repo'], 'collection': 'reviews',
                        'evidence_status': 'historical-source-review; refresh-before-recommending',
                        'purpose': e.get('purpose', ''), 'source': 'https://github.com/' + e['repo'],
                        'details': 'github-repos/reviews.json', 'version': e.get('sha'),
                        'prior_decision': e.get('catalog_decision') or e.get('decision'), '_body': e})
    records.extend(saved_github_records(ROOT / 'github-repos'))
    for e in report_sources():
        if e['outcome'] in {'skipped', 'blocked'} or (placed and e['source_id'] not in open_reports):
            continue
        records.append({'id': 'report:' + e['source_id'], 'name': e['source_id'], 'collection': 'report',
                        'evidence_status': 'unverified-reel-claim; truncated-report-insight',
                        'purpose': e['insight'], 'source': e['url'],
                        'details': 'knowledge/reel-library/imports/2026-11-01-meta/FULL_REPORT.md',
                        'report_line': e['report_line'], '_body': e})
    records.extend(decision_records(ROOT / 'knowledge/decisions'))
    records.extend(r for r in batch_records() if r['id'].split(':')[1] not in placed)
    assign_identities(records)
    return records


def assign_identities(records):
    """Give each record a canonical tool identity (component name or owner/repo) where one is known.

    An inventory component is its own identity, linked to its parent repository. A repository-level
    record (review, catalog) joins a component only when that repository has exactly one saved
    component and the component's name appears in the repository or record name; otherwise it
    stays the repository's identity. Reel leads, report rows and decisions have no identity.
    """
    components = [r for r in records if r['collection'] == 'inventory']
    by_repo = defaultdict(list)
    for r in components:
        r['tool'], r['repo'] = r['name'], repo_of(r.get('source'))
        if r['repo']:
            by_repo[r['repo']].append(r)
    anchors = {}
    for r in records:
        if r['collection'] in ('reviews', 'saved-github'):
            r['repo'] = r['id'].split(':', 1)[1].lower()
            r['tool'] = r['repo']
            children = by_repo.get(r['repo'], [])
            if len(children) == 1:
                child = children[0]['name']
                if set(tokens(child)) <= set(tokens(r['repo'] + ' ' + r['name'])):
                    r['tool'] = child
            for path, anchor in r.get('anchors', []):
                anchors[path + '#' + anchor] = r
    names = {r['id']: r for r in records if r.get('tool')}
    for r in records:
        ref = r.get('followed_up_ref', '')
        target = names.get(ref) or anchors.get(ref.removeprefix('catalog:'))
        if target is None and ref.startswith('review:'):
            target = names.get('review:' + ref[7:])
        if target is not None:
            r['tool'], r['repo'] = target['tool'], target.get('repo')
    known = {r['tool']: r for r in components} | {r['tool']: r for r in records if r['collection'] in ('reviews', 'saved-github')}
    for r in records:
        saved = r.pop('_saved', None)
        if saved:
            if saved not in known:
                raise ValueError(f"Catalogue entry {r['id']} is marked saved as an unknown tool: {saved}")
            r['tool'], r['repo'] = saved, known[saved].get('repo')
    # Tools named in imported reel batches join a known identity by GitHub link or exact name only.
    by_tool_repo = {}
    for r in records:
        if r.get('tool') and r['collection'] in ('inventory', 'reviews', 'saved-github') and r.get('repo'):
            current = by_tool_repo.get(r['repo'])
            if current is None or r['tool'] == r['repo']:
                by_tool_repo[r['repo']] = r
    by_name = {' '.join(tokens(r['name'])): r for r in components}
    for r in records:
        if r['collection'] != 'reel-batch' or not r.get('_tool_name'):
            continue
        repos, name = r.pop('_repos'), r.pop('_tool_name')
        target = next((by_tool_repo[repo] for repo in repos if repo in by_tool_repo), None)
        target = target or by_name.get(' '.join(tokens(name)))
        if target is not None:
            r['tool'], r['repo'] = target['tool'], target.get('repo')


_INDEX = None


def search_index():
    """Tokenized records plus document frequencies, built once per process."""
    global _INDEX
    if _INDEX is None:
        docs = []
        for r in search_records():
            body = r.pop('_body', None)
            text = r.pop('_text', '')
            fields = {'name': tokens(r['name']), 'purpose': tokens(r.get('purpose', '')),
                      'body': tokens(content_text(body) + ' ' + content_text(text))}
            docs.append((r, fields, {t for f in fields.values() for t in f}))
        df = Counter(t for _, _, vocab in docs for t in vocab)
        avg = sum(len(f['body']) + len(f['purpose']) for _, f, _ in docs) / max(len(docs), 1)
        _INDEX = (docs, df, avg)
    return _INDEX


def search(query, limit, expand=True):
    query_terms = list(dict.fromkeys(tokens(query)))
    if not query_terms:
        if not re.findall(r'\w+', query):
            raise ValueError('Provide a nonempty search query')
        query_terms = list(dict.fromkeys(re.findall(r'\w+', query.casefold())))
    docs, df, avg = search_index()
    n = len(docs)
    jobs, extra = expand_query(query_terms, capability_vocabulary()) if expand else ([], {})
    weights = {t: 1.0 for t in query_terms}
    weights.update(extra)
    idf = {t: math.log(1 + (n - df.get(t, 0) + 0.5) / (df.get(t, 0) + 0.5)) for t in weights}
    query_mass = sum(idf[t] for t in query_terms)
    exact = ' '.join(re.findall(r'\w+', query.casefold()))
    ranked = []
    for record, fields, vocab in docs:
        matched = [t for t in weights if t in vocab]
        if not matched:
            continue
        original = [t for t in matched if t in query_terms]
        coverage = sum(idf[t] for t in original) / query_mass if query_mass else 0
        expanded = [t for t in matched if t not in query_terms]
        if coverage < MIN_COVERAGE and len(expanded) < 2:
            continue
        length = len(fields['body']) + len(fields['purpose'])
        score = 0.0
        for t in matched:
            tf = sum(FIELD_WEIGHTS[f] * fields[f].count(t) for f in fields)
            score += weights[t] * idf[t] * tf * 2.2 / (tf + 1.2 * (0.25 + 0.75 * length / avg))
        if exact and exact == ' '.join(re.findall(r'\w+', record['name'].casefold())):
            score += 100
        item = dict(record, retrieval_score=round(score, 3), matched_terms=sorted(original),
                    **({'expanded_terms': sorted(expanded)} if expanded else {}))
        ranked.append(item)
    ranked.sort(key=lambda r: (-r['retrieval_score'], r['id']))
    tools, leads = {}, []
    for r in ranked:
        if r.get('tool'):
            entry = tools.setdefault(r['tool'], {'tool': r['tool'], 'repo': r.get('repo'), 'score': 0.0,
                                                 'names': [], 'evidence': [], 'records': []})
            entry['score'] = round(max(entry['score'], r['retrieval_score']) +
                                   (0.1 * r['retrieval_score'] if entry['records'] else 0), 3)
            if r['name'] not in entry['names']:
                entry['names'].append(r['name'])
            entry['records'].append(r['id'])
            note = {'reels': 'reel mention (unverified claim)', 'reviews': 'source review: ' + str(r.get('prior_decision')),
                    'saved-github': 'saved in github-repos catalog', 'decisions': 'decision note',
                    'reel-batch': 'reel batch mention (unverified claim)',
                    'reel-catalogue': 'reel mention (unverified claim)',
                    'inventory': 'inventory: ' + r['evidence_status'] + ('; ' + r['install_status'] if r.get('install_status') else '')}[r['collection']]
            if note not in entry['evidence']:
                entry['evidence'].append(note)
            entry.setdefault('purpose', r.get('purpose', '')[:300])
        elif r['collection'] in ('reels', 'report', 'reel-batch', 'reel-catalogue'):
            leads.append({k: r[k] for k in ('id', 'name', 'retrieval_score', 'purpose', 'details') if k in r})
    tool_list = sorted(tools.values(), key=lambda t: (-t['score'], t['tool']))
    return {'query': query,
            'notice': ('Word matching misses many tools that are described in other words: also read the whole '
                       '`tools` and `reels` lists and pick by meaning. This is not a suitability ranking. Read each tool\'s '
                       'records and verify upstream before recommending. Evidence lists where a tool is '
                       'recorded; it is not proof that it is installed or working on this device.'),
            **({'matched_jobs': jobs, 'expanded_terms': sorted(extra)} if jobs else {}),
            'total_matches': len(ranked), 'tools': tool_list[:limit], 'leads': leads[:limit],
            'results': ranked[:limit]}


BOOKKEEPING = re.compile(r'\b(revision|checked|verified|saved from|user-saved|status|observed|commit|'
                         r'not installed|no installation|catalog only|[0-9a-f]{12,})\b', re.I)


def tool_index():
    """One line per known tool identity, for reading in full when word search may miss a tool."""
    best = {}
    order = {'inventory': 0, 'reviews': 1, 'saved-github': 2}
    for record, _, _ in search_index()[0]:
        tool = record.get('tool')
        if not tool or record['collection'] not in order:
            continue
        entry = best.setdefault(tool, {'tool': tool, 'repo': record.get('repo'), 'evidence': set(), 'purpose': None, 'rank': 9})
        entry['evidence'].add({'inventory': 'inventory' + (':' + record['install_status'] if record.get('install_status') else ''),
                               'saved-github': 'catalog'}.get(record['collection'])
                              or 'reviewed:' + str(record.get('prior_decision') or 'unknown'))
        text = re.sub(r'\*\*[^*]+:\*\*\s*', '', record.get('purpose') or '')
        text = re.sub(r'[`*_#>]|\[([^\]]*)\]\([^)]*\)', lambda m: m[1] or '', text)
        text = ' '.join(text.split())
        kept = [t for t in re.split(r'(?<=[.;])\s+', text) if not BOOKKEEPING.search(t)]
        text = ' '.join(kept) or text
        if text and order[record['collection']] < entry['rank']:
            entry['purpose'], entry['rank'] = text[:220], order[record['collection']]
    lines = [f"{e['tool']} | {'+'.join(sorted(e['evidence']))} | {e['purpose'] or ''}"
             for e in sorted(best.values(), key=lambda e: e['tool'])]
    return {'notice': ('Every saved tool identity with one purpose line. Read it whole when a job may use '
                       'words the search does not know; then open the full records with search or show.'),
            'tools': len(lines), 'lines': lines}


def reel_list(group=None, everything=False):
    """Catalogue as one line per entry; entries already saved are in the tools list, so they are left out."""
    entries = [e for e in catalogue() if (everything or 'saved' not in e)
               and (not group or group.casefold() in e['group'].casefold())]
    if group and not entries:
        raise ValueError('No catalogue group matches. Groups: ' + '; '.join(dict.fromkeys(e['group'] for e in catalogue())))
    lines, current = [], None
    for e in entries:
        if e['group'] != current:
            current = e['group']
            lines.append('## ' + current)
        lines.append(' | '.join(filter(None, [e['name'], e['does'], e.get('catch') and 'Note: ' + e['catch'],
                                              e.get('saved') and 'saved: ' + e['saved']])))
    return {'notice': ('Ideas seen only in reels: unverified claims, nothing checked or installed. Read by meaning, '
                       'then use show reel-catalogue:ID for the sources. Already saved tools are in the tools list.'),
            'entries': len(entries), 'lines': lines}


def show_catalogue(entry_id):
    entry = next((e for e in catalogue() if e['id'] == entry_id), None)
    if entry is None:
        raise ValueError('Unknown catalogue ID: ' + entry_id)
    reels = {r['reel_id']: r for folder in batch_dirs() for r in read_json(folder / 'batch.json')['reels']}
    return {'entry': entry, 'upstream_verified': False, 'reels': [reels[r] for r in entry['reels']],
            'old_entries': [{k: e[k] for k in ('id', 'latest_insight', 'primary_url')}
                            for e in entities() if e['id'] in entry['old_entries']]}


def show(entity_id):
    if entity_id.startswith('reel-catalogue:'):
        return show_catalogue(entity_id.split(':', 1)[1])
    entity_id = entity_id.removeprefix('reel:')
    item = next((e for e in entities() if e['id'] == entity_id), None)
    if item is None:
        raise ValueError('Unknown entity ID: ' + entity_id)
    refs = {s['source_id'] for s in item['sources']} | {item['primary_source_id']}
    return {'entity': item, 'triage': triage().get(entity_id, {'status': 'lead'}),
            'source_list_incomplete': item['mention_count'] > len(item['sources']),
            'upstream_verified': False, 'categories': categories().get(entity_id, []),
            'report_rows': [r for r in report_sources() if r['source_id'] in refs or entity_id in r['entities'].split(',')],
            'notice': 'Report insights are truncated; primary_url points to a reel, not an official tool source.'}


def inspect(roots):
    skills, missing, errors, links = [], [], [], []
    seen = set()
    for value in roots:
        root = Path(value).expanduser().absolute()
        if not root.is_dir():
            missing.append(str(root))
            continue
        def walk_error(error):
            errors.append(str(error))
        for directory, dirs, files in os.walk(root, followlinks=False, onerror=walk_error):
            for name in list(dirs):
                p = Path(directory) / name
                if p.is_symlink():
                    links.append(str(p))
                    dirs.remove(name)
                elif name in {'.git', 'node_modules', '__pycache__', '.venv'}:
                    dirs.remove(name)
            if 'SKILL.md' not in files:
                continue
            path = Path(directory) / 'SKILL.md'
            if path.is_symlink():
                links.append(str(path))
                continue
            if path.resolve() in seen:
                continue
            seen.add(path.resolve())
            try:
                data = path.read_bytes()
                content = data.decode('utf-8')
                header = re.match(r'\A---\s*\n(.*?)\n---(?:\n|$)', content, re.S)
                name = re.search(r'^name:\s*(.+)$', header[1], re.M) if header else None
                skills.append({'path': str(path), 'name': name[1].strip('"\' ') if name else path.parent.name,
                               'instruction_sha256': hashlib.sha256(data).hexdigest(),
                               'metadata_text': header[1] if header else None,
                               'status': 'file-observed; activation/version/dependencies-unverified'})
            except (OSError, UnicodeError) as error:
                errors.append(f'{path}: {error}')
    identical, names = defaultdict(list), defaultdict(list)
    for s in skills:
        identical[s['instruction_sha256']].append(s['path'])
        names[s['name']].append(s['path'])
    return {'observed_at': datetime.now(timezone.utc).isoformat(), 'scope': 'this machine; explicit roots only',
            'skills': sorted(skills, key=lambda s: s['path']), 'unavailable_roots': missing,
            'errors': errors, 'unfollowed_symlinks': links,
            'identical_instruction_groups': [v for v in identical.values() if len(v) > 1],
            'same_name_groups': [v for v in names.values() if len(v) > 1],
            'notice': 'Instructions only. Same text does not prove identical dependencies or redundant capability. Read full skills and supporting files. Symlink targets require an explicit --root. Keep device paths local.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    find = commands.add_parser('search')
    find.add_argument('query')
    find.add_argument('--limit', type=int, default=10)
    detail = commands.add_parser('show')
    detail.add_argument('id')
    local = commands.add_parser('inspect')
    local.add_argument('--root', action='append', required=True)
    commands.add_parser('tools', help='List every saved tool identity with one purpose line')
    reels = commands.add_parser('reels', help='List every reel-only idea, one line per tool or lesson')
    reels.add_argument('--group', help='only groups whose name contains this text')
    reels.add_argument('--all', action='store_true', help='include entries that are already saved')
    batch = commands.add_parser('import-batch', help='Check and save Meta reel-batch-v1 files as a new dated import')
    batch.add_argument('files', nargs='+')
    batch.add_argument('--name', required=True, help='short folder name, e.g. meta-december')
    batch.add_argument('--dry-run', action='store_true', help='check and report without saving')
    commands.add_parser('verify')
    commands.add_parser('build', help='Regenerate readable views; preserves archived originals')
    args = parser.parse_args()
    try:
        if args.command == 'search':
            if args.limit < 1:
                raise ValueError('--limit must be positive')
            result = search(args.query, args.limit)
        elif args.command == 'show':
            result = show(args.id)
        elif args.command == 'inspect':
            result = inspect(args.root)
        elif args.command == 'tools':
            result = tool_index()
        elif args.command == 'reels':
            result = reel_list(args.group, args.all)
        elif args.command == 'import-batch':
            result = import_batch(args.files, args.name, dry_run=args.dry_run)
        elif args.command == 'verify':
            result = verify()
        else:
            # Check originals before writing derived views.
            for f in read_json(IMPORT / 'manifest.json')['files']:
                if hashlib.sha256((IMPORT / f['path']).read_bytes()).hexdigest() != f['sha256']:
                    raise ValueError('Archive hash mismatch: ' + f['path'])
            for path, content in generated().items():
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding='utf-8')
            result = verify()
        print(json.dumps(result, indent=2, ensure_ascii=False))
    except (ValueError, OSError, KeyError, TypeError) as error:
        parser.exit(1, f'Error: {error}\n')


if __name__ == '__main__':
    main()
