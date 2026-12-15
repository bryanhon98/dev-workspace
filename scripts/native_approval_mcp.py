#!/usr/bin/env python3
"""Local stdio MCP interface for native per-call skill installation approvals.

Only the host's permission interface authorizes install_reviewed. This server
never accepts an "approved": true flag, persistent approval record, or a CLI
bypass flag. install_safe activates only fully assessed LOW/SAFE payloads.

The host is responsible for enforcing prompts. Configuring Codex to auto
approve MCP tool calls destroys that guarantee; see docs/NATIVE-APPROVAL.md.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import host_profiles
import secure_operations as security
import install_advisor

ROOT = Path(__file__).resolve().parents[1]
PROTOCOL = '2025-06-18'
KNOWN_PROTOCOLS = {'2024-11-05', '2025-03-26', '2025-06-18', '2025-11-25'}

# These properties are enforced by scan_skill before its normal return. They
# are gate results, not a copy of unreturned scanner metadata or a safety claim.
LOW_GATE_RISK = {'severity': 'LOW', 'recommendation': 'SAFE', 'is_complete': True,
                 'coverage_percent': 100, 'coverage_gaps': [],
                 'evidence_source': 'validated scan_skill gate'}


def _digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                     ensure_ascii=True).encode('utf-8')).hexdigest()


def _issues(review, warnings):
    if review is None:
        return [{'id': str(x['finding']), 'severity': x['severity']}
                for x in warnings]
    return [
        {key: issue.get(key) for key in
         ('id', 'severity', 'finding', 'pattern', 'explanation', 'message', 'location')
         if issue.get(key) is not None}
        for issue in review.issues
    ]


def _scan_payload(name, files, scanner):
    if 'SKILL.md' not in files:
        raise ValueError('Missing SKILL.md')
    with tempfile.TemporaryDirectory(prefix='native-skill-review-') as tmp:
        staged = Path(tmp) / name
        staged.mkdir()
        for relative, data in files.items():
            destination = staged / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(data)
        if security.file_snapshot(staged) != files:
            raise ValueError('Staged skill changed before review')
        review = None
        try:
            warnings = security.scan_skill(staged, scanner, files)
        except security.MediumApprovalRequired as item:
            review = item
            warnings = item.warnings
        if security.file_snapshot(staged) != files:
            raise ValueError('Staged skill changed during review')
    evidence = {'files': security._digests(files),
                'issues': _issues(review, warnings),
                'risk': review.risk if review is not None else
                        dict(LOW_GATE_RISK)}
    return evidence, review


def _validated_request(arguments):
    if not isinstance(arguments, dict):
        raise ValueError('Expected tool arguments object')
    kind = arguments.get('target')
    host = arguments.get('host')
    if kind not in ('core', 'skill'):
        raise ValueError('target must be core or skill')
    host_profiles.resolve(host)
    if kind == 'core':
        if (arguments.get('source') or arguments.get('name') or arguments.get('update')
                or arguments.get('action') == 'update'):
            raise ValueError('Core selection is fixed; do not provide source/name/update')
        return kind, host, None, None, False
    source, name = arguments.get('source'), arguments.get('name')
    if not isinstance(source, str) or not source.strip():
        raise ValueError('Expected staged source directory')
    if not isinstance(name, str) or not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', name):
        raise ValueError('Invalid skill name')
    update = arguments.get('update', False)
    if type(update) is not bool:
        raise ValueError('update must be boolean')
    # 'action' is the readable form shown in the host prompt: install or update.
    action = arguments.get('action')
    if action is not None:
        if action not in ('install', 'update'):
            raise ValueError('action must be install or update')
        if 'update' in arguments and update != (action == 'update'):
            raise ValueError('action and update disagree')
        update = action == 'update'
    return kind, host, security.safe_path(source), name, update


def _feature_lines(name, review, trusted_core):
    issues = review.issues if review else []
    known = False
    if name == 'tool-advisor' and len(issues) == 1:
        first = issues[0]
        known = (str(first.get('id')) == 'LP3' and
                 'file_write' in str(first.get('finding') or first.get('pattern') or ''))
    elif name == 'find-skills' and issues:
        known = all(str(issue.get('id')) == 'RP1' and
                    'npx skills' in str(issue.get('finding') or
                                        issue.get('pattern') or '').lower()
                    for issue in issues)
    if trusted_core and known:
        return list(security._MEDIUM_FEATURES[name])
    return ['Run only the documented features, subject to existing host permissions.']


# "What it does": the description in the skill's own SKILL.md frontmatter.
# It is read from the reviewed bytes (already bound by review_id), never from
# the caller, so an agent cannot reword it. It is still the author's own claim,
# so it is labeled as such. Keep the label in step with register.tsx.
# The card gets the whole description (up to ABOUT_LIMIT) and can expand it;
# the review text, which Codex shows in its prompt, gets ABOUT_TEXT_LIMIT.
ABOUT_LABEL = 'What it does (from its SKILL.md): '
ABOUT_LIMIT = 1000
ABOUT_TEXT_LIMIT = 400
ABOUT_MISSING = 'Not stated: its SKILL.md has no description.'


def _about(files):
    raw = files.get('SKILL.md', b'') if isinstance(files, dict) else b''
    text = raw.decode('utf-8', 'replace') if isinstance(raw, bytes) else str(raw)
    lines = text.lstrip('﻿').replace('\r\n', '\n').replace('\r', '\n').split('\n')
    if not lines or lines[0].strip() != '---':
        return ABOUT_MISSING
    value = ''
    for index in range(1, len(lines)):
        if lines[index].strip() in ('---', '...'):
            break
        match = re.match(r'description\s*:(.*)$', lines[index])
        if not match:
            continue
        first = match.group(1).strip()
        parts = [] if re.fullmatch(r'[>|][+-]?\d*', first) else [first]
        for more in lines[index + 1:]:
            if more.strip() in ('---', '...') or (more and not more[0].isspace()):
                break
            parts.append(more.strip())
        value = ' '.join(p for p in parts if p)
        break
    if len(value) > 1 and value[0] in '"\'' and value[-1] == value[0]:
        quote, value = value[0], value[1:-1]
        value = value.replace("''", "'") if quote == "'" else value.replace('\\"', '"')
    value = re.sub(r'\x1b\[[0-9;?]*[ -/]*[@-~]', '', value)
    value = re.sub(r'\s+', ' ', security._single_line(value, 100000)).strip()
    return security._readable(value, ABOUT_LIMIT) or ABOUT_MISSING


# Plain-language meaning of each scanner finding. Keep in step with PLAIN in
# plugins/skill-approval-card/hooks/register.tsx, which draws the Claude card.
PLAIN = {
    'LP3': "Can change files but doesn't declare it up front",
    'EA2': 'Has wording like "don\'t ask the user" (usually: don\'t ask twice)',
    'RP1': 'Mentions a download command with no fixed version',
    'AS1': 'Reads Claude/Codex settings folders, which can hold keys and personal settings',
    'SCAN_REVIEW': "One part couldn't be fully checked (often a link outside the skill)",
    'TM1': 'Runs commands with risky options, such as rm -f or --force',
    'AE1': "A file it points to couldn't be fully checked",
    'AR2': 'Has wording about leaving out warnings',
    'EA1': 'Can use any tool, with no stated limits',
    'AS2': 'Reads MCP config files, which can hold login tokens',
}
RISK_WORD = {'LOW': 'Low', 'MEDIUM': 'Medium', 'HIGH': 'High', 'CRITICAL': 'Critical'}
VERDICT_RANK = {'go': 0, 'your-call': 1, 'no': 2}


def _verdict(component):
    """Same rules as the Claude card: never 'go' for high-risk or unchecked parts."""
    if 'error' in component:
        return 'no'
    risk = component['evidence']['risk']
    severity = str(risk.get('severity', '')).upper()
    highest = str(risk.get('max_issue_severity', '')).upper()
    recommendation = str(risk.get('recommendation', '')).upper()
    if (severity in ('HIGH', 'CRITICAL') or highest in ('HIGH', 'CRITICAL') or
            recommendation == 'DO_NOT_INSTALL' or risk.get('is_complete') is False):
        return 'no'
    fatal_gap = any(gap.get('fatal') for gap in risk.get('coverage_gaps', []))
    if (severity == 'LOW' and recommendation == 'SAFE' and highest in ('', 'LOW', 'MEDIUM') and
            risk.get('coverage_percent', 100) == 100 and not fatal_gap):
        return 'go'
    return 'your-call'


def _point(group):
    """One finding as the card shows it: risk level, plain meaning, how often."""
    severity = RISK_WORD.get(str(group.get('severity', '')).upper())
    text = PLAIN.get(group['id']) or group.get('reason') or group['id']
    count = int(group.get('count', 1))
    return ((severity + ' · ') if severity else '') + text + (' (' + str(count) + ' places)' if count > 1 else '')


def _review_text(kind, host, components):
    """Plain-language review: the text the person reads in the host's approval prompt.

    Codex shows it in its own per-tool prompt; Claude shows it in the permission
    dialog and the skill-approval-card mod draws the same content as a card.
    """
    names = [c['name'] for c in components]
    verdict, flagged, rows, notes = 'go', 0, [], []
    for component in components:
        name = component['name']
        rank = _verdict(component)
        if VERDICT_RANK[rank] > VERDICT_RANK[verdict]:
            verdict = rank
        about = component.get('about')
        if 'error' in component:
            rows.append((name, 'Unknown', '-', ['Could not be checked, so it cannot be installed'], about))
            notes.append('Could not check ' + name + ': ' +
                         security._single_line(component['error'], 1500))
            continue
        risk = component['evidence']['risk']
        groups = component['groups']
        count = sum(int(g.get('count', 1)) for g in groups)
        if not component['medium']:
            count = len(component['evidence']['issues'])
        flagged += count
        highest = str(risk.get('max_issue_severity') or risk.get('severity') or 'LOW').upper()
        meanings = ([_point(g) for g in groups]
                    if groups else (['Minor notes only'] if count else ['No findings']))
        rows.append((name, RISK_WORD.get(highest, highest.title()),
                     str(count) if count else 'Nothing', meanings, about))
        if rank != 'go':
            notes.append('Scanner result for ' + name + ': ' + str(risk.get('severity', 'UNKNOWN')) +
                         ' / ' + str(risk.get('recommendation', 'UNKNOWN')))
        gaps = {}
        for gap in risk.get('coverage_gaps', []):
            where = ': ' + str(gap['path']) if gap.get('path') else ''
            key = 'Not fully checked in ' + name + where + ' (' + str(gap.get('reason_code', 'unknown')) + ')'
            gaps[key] = gaps.get(key, 0) + 1
        notes.extend(key + (' (' + str(n) + ' places)' if n > 1 else '') for key, n in gaps.items())
        if risk.get('is_complete') is False or risk.get('coverage_percent', 100) != 100:
            notes.append('Scan of ' + name + ' covered ' + str(risk.get('coverage_percent')) + '%')
    if verdict == 'go':
        headline = ('✅ Go: low risk. ' + str(flagged) + ' thing' + ('' if flagged == 1 else 's') +
                    ' flagged, none high-risk.')
        advice = ('Recommendation: install. Nothing high-risk was found; '
                  'the flagged items are cautions to be aware of.')
    elif verdict == 'no':
        headline = "⛔ Don't install: the scanner found high-risk or unchecked parts."
        advice = "Recommendation: don't install unless you have checked the high-risk parts yourself."
    else:
        headline = '⚠️ Your call: something here needs a look before you decide.'
        advice = 'Recommendation: read the flagged items first, and install only if you trust the source.'

    # Same layout as the Claude card: one block per skill, one point per finding.
    lines = ['Install ' + ', '.join(names) + '? (' + host + ', ' + kind + ')', headline]
    for name, risk_word, count, meanings, about in rows:
        flagged_text = {'Nothing': 'nothing flagged', '-': 'not checked'}.get(count, count + ' flagged')
        lines += ['', '■ ' + name + '   ' + risk_word + ' · ' + flagged_text]
        if about:
            lines.append('  ' + ABOUT_LABEL + security._readable(about, ABOUT_TEXT_LIMIT))
        lines += ['  • ' + meaning for meaning in meanings]
    if notes:
        lines.append('')
        lines.extend('• ' + note for note in notes)
    features = [(c['name'], c['features']) for c in components if c.get('features')]
    if features:
        lines.append('')
        lines.append('After install:')
        for name, items in features:
            lines.append('  ' + name + ': ' + ' '.join(items))
    scope = ('Allowing installs this skill.' if len(names) == 1 else
             'Allowing installs all ' + str(len(names)) + ' skills together, or none if anything fails.')
    lines += ['', advice,
              scope + ' It grants no new permissions and does not certify safety.']
    return '\n'.join(lines)


def inspect(arguments):
    """Return ephemeral snapshot identity and plain-language security review."""
    kind, host, source, name, update = _validated_request(arguments)
    scanner_error = None
    try:
        scanner = security.scanner_executable(None)
    except (ValueError, OSError, security.subprocess.TimeoutExpired) as exc:
        scanner = None
        scanner_error = str(exc)
    selected = []
    if kind == 'core':
        core = install_advisor.require_baseline(ROOT)['required_skills']
        _, bundle, _ = install_advisor._bundle(ROOT, core)
        for item in bundle:
            selected.append((item['name'], item['installed_files'], True))
        if [c[0] for c in selected] != core:
            raise ValueError('Missing required core skill')
    else:
        selected.append((name, security.file_snapshot(source), False))
    before = {name: dict(files) for name, files, _ in selected}
    components = []
    for skill, files, trusted in selected:
        try:
            if scanner_error is not None:
                raise ValueError(scanner_error)
            evidence, review = _scan_payload(skill, files, scanner)
        except (ValueError, OSError) as exc:
            # Finish independent inspections. An unassessed payload is never
            # represented as LOW and cannot be activated by either tool.
            components.append({'name': skill, 'error': str(exc), 'about': _about(files),
                               'medium': True, 'groups': [], 'features': [],
                               'evidence': {'files': security._digests(files),
                                            'issues': [], 'risk': {'severity': 'UNKNOWN',
                                                                  'recommendation': 'UNASSESSED'}}})
            continue
        components.append({
            'name': skill, 'about': _about(files), 'evidence': evidence,
            'medium': review is not None,
            'groups': security._review_groups(review.issues) if review else [],
            'features': _feature_lines(skill, review, trusted),
        })
    # Verify source still matches the inspected payloads.
    if kind == 'core':
        _, refreshed, _ = install_advisor._bundle(ROOT, [x[0] for x in selected])
        for item in refreshed:
            if item['installed_files'] != before[item['name']]:
                raise ValueError('Core source changed during security review')
    elif security.file_snapshot(source) != before[name]:
        raise ValueError('Skill source changed during security review')
    identity = {'target': kind, 'host': host,
                'source': str(source) if source else None, 'name': name,
                'update': update, 'components':
                    [{'name': c['name'], 'evidence': c['evidence']} for c in components]}
    return {
        'review_id': _digest(identity), 'summary': _review_text(kind, host, components),
        'requires_approval': any(c['medium'] for c in components),
        'install_eligible': not any('error' in c for c in components),
        'components': components, 'snapshot': identity,
        'note': 'No stored approval. The installer will scan and verify again at activation.'
    }



def _hook_candidate(original, args):
    """One unambiguous, bounded UTF-8 replacement against an exact base."""
    if (not isinstance(args, dict) or set(args) != {'base_sha256', 'before', 'after'}
            or not all(isinstance(v, str) for v in args.values())):
        raise ValueError('Expected base_sha256, before and after only')
    if hashlib.sha256(original).hexdigest() != args['base_sha256']:
        raise ValueError('Hook changed. Read it again and review a fresh proposal.')
    old, new = args['before'], args['after']
    if not old or old == new or len(old) + len(new) > 12000:
        raise ValueError('Provide a small, nonempty change')
    if any(not (c.isprintable() or c in "\n\t") or not c.isascii() for c in old + new):
        raise ValueError('Use printable ASCII, tabs and LF only')
    source = original.decode('utf-8')
    if source.count(old) != 1:
        raise ValueError('The original text must match exactly once')
    revised = source.replace(old, new, 1)
    if not revised.strip():
        raise ValueError('Empty hook refused')
    try:
        compile(revised, '<proposed-hook>', 'exec')
    except (SyntaxError, OverflowError, RecursionError) as exc:
        raise ValueError('Invalid Python in proposed hook') from exc
    return revised.encode('utf-8')


def _owner_review(path, original, candidate):
    """A separate local decision is mandatory even if a host skips its prompt."""
    import difflib
    import tkinter as tk
    from tkinter.scrolledtext import ScrolledText
    def visible(data):
        return [ascii(line) + '\n' for line in data.decode('utf-8').splitlines(True)]
    diff = ''.join(difflib.unified_diff(visible(original), visible(candidate),
                                        fromfile='Current', tofile='Proposed', n=4))
    if not diff or len(diff) > 40000:
        raise ValueError('Change too large for one review')
    window = tk.Tk()
    accepted = False
    try:
        window.title('Owner approval | Shared security hook')
        tk.Label(window, text='Changes executable security code for BOTH Claude and Codex.\n'
                 'Deny if either the host prompt or your expected change is missing.\n'
                 + str(path) + '\nNew SHA-256  ' + hashlib.sha256(candidate).hexdigest(),
                 justify='left', anchor='w').pack(fill='x', padx=12, pady=10)
        buttons = tk.Frame(window)
        buttons.pack(side='bottom', fill='x', pady=10)
        box = ScrolledText(window, width=106, height=24, wrap='char', font='TkFixedFont')
        box.pack(expand=True, fill='both', padx=10)
        box.tag_configure('added', foreground='#146a32', background='#e5faed')
        box.tag_configure('removed', foreground='#972121', background='#ffeded')
        for line in diff.splitlines(True):
            box.insert('end', line, {'+':'added','-':'removed'}.get(line[0], 'context'))
        box.configure(state='disabled')
        def allow_once():
            nonlocal accepted
            accepted = True
            window.quit()
        deny = tk.Button(buttons, text='Deny', command=window.quit)
        deny.pack(side='left', padx=14)
        deny.focus_set()
        tk.Button(buttons, text='Apply this change once', command=allow_once).pack(side='right', padx=14)
        window.protocol('WM_DELETE_WINDOW', window.quit)
        window.bind('<Escape>', lambda event: window.quit())
        window.after(90000, window.quit)
        window.mainloop()
        return accepted
    finally:
        window.destroy()


def _edit_shared_hook(args):
    import os
    import stat
    import time
    path = ROOT / 'scripts' / 'skill_security_hook.py'
    def read_hook():
        info = path.lstat()
        if (path.resolve(strict=True) != path or not stat.S_ISREG(info.st_mode)
                or info.st_nlink != 1 or info.st_size > 262144):
            raise ValueError('Expected the original regular hook file')
        return path.read_bytes()
    original = read_hook()
    candidate = _hook_candidate(original, args)
    start = time.monotonic()
    try:
        permission = _owner_review(path, original, candidate)
    except Exception as exc:
        raise ValueError('Local owner review unavailable. Nothing applied.') from exc
    if permission is not True or time.monotonic() - start >= 90:
        raise ValueError('Denied or expired. Nothing applied.')
    # Serialize cooperating host processes, including simultaneous Claude and Codex calls.
    lock = path.with_suffix('.owner-lock')
    with lock.open('xb') as guard:
        try:
            if read_hook() != original:
                raise ValueError('File changed during review. Nothing applied.')
            with tempfile.TemporaryDirectory(dir=path.parent, prefix='.hook-edit-') as d:
                staged = Path(d) / 'candidate'
                with staged.open('xb') as out:
                    out.write(candidate)
                    out.flush()
                    os.fsync(out.fileno())
                staged.chmod(stat.S_IMODE(path.stat().st_mode))
                if staged.read_bytes() != candidate or read_hook() != original:
                    raise ValueError('Content changed. Nothing applied.')
                os.replace(staged, path)
        finally:
            guard.close()
            lock.unlink()
    if read_hook() != candidate:
        raise ValueError('File changed after replacement. Inspect it before continuing.')
    return {'changed': True, 'sha256': hashlib.sha256(candidate).hexdigest(),
            'next': 'Review the Git diff and run the hook tests. Recheck host trust.'}

def _review_validator(expected):
    by_name = {c['name']: c['evidence'] for c in expected['components']}
    def check(name, files, review, warnings):
        if name not in by_name:
            raise ValueError('Unexpected skill in activation: ' + name)
        actual = {'files': security._digests(files),
                  'issues': _issues(review, warnings),
                  'risk': review.risk if review else
                          dict(LOW_GATE_RISK)}
        if actual != by_name[name]:
            raise ValueError('Scan findings or file contents changed since review: ' + name)
    return check


def _activate_skill(kind, host, source, name, update, proposed, summary, approved_tool):
    """Install one skill with a single scan: the install-time scan itself must
    reproduce the approved review_id exactly (and the summary, when one is
    passed), or nothing installs. The review_id is a digest of the files,
    findings and risk, so it alone binds the approval to the reviewed bytes.

    This replaces a separate re-inspection scan. The guarantee is unchanged:
    the bytes that activate are the bytes whose findings were approved.
    """
    reached = {'validated': False}

    def validator(skill, files, review, warnings):
        reached['validated'] = True  # errors from here on are review mismatches
        if skill != name:
            raise ValueError('Unexpected skill in activation: ' + skill)
        evidence = {'files': security._digests(files),
                    'issues': _issues(review, warnings),
                    'risk': review.risk if review is not None else dict(LOW_GATE_RISK)}
        component = {'name': skill, 'about': _about(files), 'evidence': evidence,
                     'medium': review is not None,
                     'groups': security._review_groups(review.issues) if review else [],
                     'features': _feature_lines(skill, review, False)}
        identity = {'target': kind, 'host': host, 'source': str(source), 'name': name,
                    'update': update,
                    'components': [{'name': skill, 'evidence': evidence}]}
        if (_digest(identity) != proposed or
                (summary is not None and _review_text(kind, host, [component]) != summary)):
            raise ValueError('Security review changed. Re-run review_skill and approve the new findings.')
        if (review is not None) != approved_tool:
            if review is not None:
                raise ValueError('Installation requires host-native install_reviewed permission prompt')
            raise ValueError('LOW/SAFE should use install_safe; no manual approval needed')

    def handle_medium(review):
        if not approved_tool:
            raise ValueError('MEDIUM cannot be installed through install_safe')
        return review.warnings

    import setup as workspace
    home = host_profiles.home_dir(host)
    try:
        outcome = security.install_skill(
            source, host_profiles.default_skills_root(host), name, update=update,
            approval_handler=handle_medium, scan_validator=validator)
    except (ValueError, OSError) as exc:
        if reached['validated']:
            raise
        raise ValueError('Install refused: the payload could not be assessed or verified: ' +
                         str(exc)) from exc
    try:
        changed = workspace.install_rules_or_restore(home, host)
        outcome['rules'] = 'updated' if changed else 'current'
    except (OSError, ValueError) as exc:
        outcome['rules'] = 'not updated: ' + str(exc)
    return {'installed': True, 'result': outcome,
            'host_permission': ('required by host for install_reviewed'
                                if approved_tool else 'not required; LOW/SAFE'),
            'note': 'Restart the host session to load new or updated global skills.'}


# What each review_skill call was asked to scan, keyed by its review_id, so an
# install can name only the review_id and the host prompt stays one line. Kept
# in this server process only: after a restart, run review_skill again.
REQUEST_FIELDS = ('target', 'host', 'source', 'name', 'update', 'action')
REVIEWED = {}
REVIEWED_LIMIT = 50


def _remember(arguments, review_id):
    REVIEWED.pop(review_id, None)
    REVIEWED[review_id] = {k: arguments[k] for k in REQUEST_FIELDS if k in arguments}
    while len(REVIEWED) > REVIEWED_LIMIT:
        REVIEWED.pop(next(iter(REVIEWED)))


def _resolve_request(arguments):
    """Fill target/host/source/name/update from the remembered review when the
    caller passes only review_id (and optionally summary). The review_id is
    still re-checked against a fresh scan, so this adds no trust."""
    if not isinstance(arguments, dict):
        raise ValueError('Expected tool arguments object')
    if any(k in arguments for k in REQUEST_FIELDS):
        return arguments, False
    remembered = REVIEWED.get(arguments.get('review_id'))
    if remembered is None:
        raise ValueError('Unknown review_id. Run review_skill again '
                         '(reviews are forgotten when this server restarts).')
    return {**remembered, **arguments}, True


def activate(arguments, approved_tool):
    """Host-gated tool calls only; no caller-supplied 'approved' bool."""
    arguments, from_memory = _resolve_request(arguments)
    done = _activate(arguments, approved_tool)
    if from_memory:
        REVIEWED.pop(arguments['review_id'], None)  # one install per review
    return done


def _activate(arguments, approved_tool):
    kind, host, source, name, update = _validated_request(arguments)
    proposed = arguments.get('review_id')
    summary = arguments.get('summary')
    if not isinstance(proposed, str) or not re.fullmatch('[0-9a-f]{64}', proposed):
        raise ValueError('Missing review_id from review_skill')
    # The summary is optional: the review_id already binds files, findings
    # and risk. When given, it must still be the exact review text.
    if summary is not None and not isinstance(summary, str):
        raise ValueError('summary must be the exact text from review_skill, or left out')
    if kind == 'skill':
        return _activate_skill(kind, host, source, name, update, proposed, summary, approved_tool)
    current = inspect(arguments)
    if not current['install_eligible']:
        raise ValueError('One or more payloads could not be assessed; installation is unavailable. Review all component errors.')
    if proposed != current['review_id'] or (summary is not None and summary != current['summary']):
        raise ValueError('Security review changed. Re-run review_skill and approve the new findings.')
    if current['requires_approval'] != approved_tool:
        if current['requires_approval']:
            raise ValueError('Installation requires host-native install_reviewed permission prompt')
        raise ValueError('LOW/SAFE should use install_safe; no manual approval needed')

    def handle_medium(review):
        if not approved_tool:
            raise ValueError('MEDIUM cannot be installed through install_safe')
        # The host gated the install_reviewed MCP call. Revalidation ensures
        # the approved summary matches exactly what the scanner returned.
        return review.warnings

    validator = _review_validator(current['snapshot'])
    import setup as workspace
    home = host_profiles.home_dir(host)
    if kind == 'skill':
        outcome = security.install_skill(
            source, host_profiles.default_skills_root(host), name, update=update,
            approval_handler=handle_medium, scan_validator=validator)
        # Every install or update from this repo also brings the global
        # instructions up to date. The skill is already verified and active,
        # so a rules problem is reported instead of undoing it.
        try:
            changed = workspace.install_rules_or_restore(home, host)
            outcome['rules'] = 'updated' if changed else 'current'
        except (OSError, ValueError) as exc:
            outcome['rules'] = 'not updated: ' + str(exc)
    else:
        hook = workspace.configure_security_hook(home, host, ROOT, install=False)
        if not hook.get('ready'):
            raise ValueError('Security hook not ready. Complete --setup-workspace and host hook approval first.')
        workspace.verify_security_hook(ROOT)
        core = install_advisor.require_baseline(ROOT)['required_skills']
        outcome = install_advisor.install_bundle(
            ROOT, host_profiles.default_skills_root(host), home,
            selected_names=core, host=host, approval_handler=handle_medium,
            scan_validator=validator,
            finalize=lambda: workspace.install_rules_or_restore(home, host))
    return {'installed': True, 'result': outcome,
            'host_permission': ('required by host for install_reviewed'
                                if approved_tool else 'not required; LOW/SAFE'),
            'note': 'Restart the host session to load new or updated global skills.'}


COMMON_FIELDS = {
    'target': {'type': 'string', 'enum': ['skill', 'core'],
               'description': 'core installs only the three required advisor skills'},
    'host': {'type': 'string', 'enum': ['codex', 'claude']},
    'source': {'type': 'string', 'description': 'Absolute staged directory (only for skill)'},
    'name': {'type': 'string', 'description': 'Skill name (only for skill)'},
    'update': {'type': 'boolean', 'description': 'Update a controlled installation (only for skill)'},
    'action': {'type': 'string', 'enum': ['install', 'update'],
               'description': 'install a new skill or update an installed one (only for skill); readable form of update'},
}
INSTALL_FIELDS = {**{k: dict(v, description=v.get('description', k) +
                              '. Optional: taken from the review when left out.')
                     for k, v in COMMON_FIELDS.items()},
                  'review_id': {'type': 'string', 'description': 'Exact ID returned by review_skill. On its own it is enough.'},
                  'summary': {'type': 'string', 'description': 'Optional. Leave out to keep the host prompt short (the review_id binds the reviewed files and findings). If given, it must be the exact review text from review_skill.'}}


def tool_list():
    return [
        {'name': 'edit_shared_hook_once',
         'title': 'Change executable security hook for both hosts once',
         'description': 'Show the exact edit and effects first. Require human permission for each change. Only the shared skill_security_hook.py may change. Never interact with the owner dialog.',
         'inputSchema': {'type': 'object', 'additionalProperties': False,
                         'properties': {'base_sha256': {'type':'string', 'pattern':'^[0-9a-f]{64}$'},
                                        'before': {'type':'string', 'minLength':1},
                                        'after': {'type':'string'}},
                         'required': ['base_sha256', 'before', 'after']},
         'annotations': {'readOnlyHint': False, 'destructiveHint': True},
         '_meta': {'anthropic/requiresUserInteraction': True}},
        {'name': 'review_skill',
         'title': 'Review skill security',
         'description': 'Scan and group findings; show the risk, enabled features, and ephemeral review ID without installing anything.',
         'inputSchema': {'type': 'object', 'properties': COMMON_FIELDS, 'required': ['target', 'host']},
         'annotations': {'readOnlyHint': True}},
        {'name': 'install_safe',
         'title': 'Install reviewed LOW/SAFE skill',
         'description': 'Install only exact reviewed LOW/SAFE files with complete coverage and no unresolved gaps under standing user authorization. Never downgrade findings to use this tool.',
         'inputSchema': {'type': 'object', 'properties': INSTALL_FIELDS,
                         'required': ['review_id']},
         'annotations': {'readOnlyHint': False}},
        {'name': 'install_reviewed',
         'title': 'Install reviewed skill after human approval',
         'description': 'Always request a real host-native human approval. Show the full review in chat (and on the approval card, where installed) before calling. A matching fresh scan is mandatory.',
         'inputSchema': {'type': 'object', 'properties': INSTALL_FIELDS,
                         'required': ['review_id']},
         'annotations': {'readOnlyHint': False},
         '_meta': {'anthropic/requiresUserInteraction': True}},
    ]


def _tool_call(params):
    if not isinstance(params, dict):
        raise ValueError('Malformed MCP tool call')
    tool = params.get('name')
    args = params.get('arguments') or {}
    if tool == 'edit_shared_hook_once':
        return _edit_shared_hook(args)
    if tool == 'review_skill':
        payload = inspect(args)
        _remember(args, payload['review_id'])
        return _compact_review(payload)
    if tool == 'install_safe':
        return activate(args, approved_tool=False)
    if tool == 'install_reviewed':
        return activate(args, approved_tool=True)
    raise ValueError('Unknown tool: ' + str(tool))


def _compact_review(payload):
    """Shrink a review for the wire only; the verdict text and ID are unchanged.

    The full evidence and snapshot are recomputed from the staged source by
    activate(), so clients never need them. Large reports (many findings or
    coverage gaps) otherwise exceed client output limits and never reach the
    approval card.
    """
    if not isinstance(payload, dict) or 'review_id' not in payload or 'snapshot' not in payload:
        return payload
    compact = {k: v for k, v in payload.items() if k not in ('components', 'snapshot')}
    def risk(c):
        full = c['evidence']['risk']
        kept = {k: full[k] for k in ('score', 'severity', 'recommendation',
                                     'max_issue_severity', 'coverage_percent',
                                     'is_complete') if k in full}
        # The card only reads whether any coverage gap is fatal, not the list.
        gaps = full.get('coverage_gaps') or []
        kept['coverage_gaps'] = [{'fatal': True}] if any(
            isinstance(g, dict) and g.get('fatal') for g in gaps) else []
        return kept
    order = ('CRITICAL', 'HIGH', 'MEDIUM', 'LOW')

    def top_findings(c, limit=10):
        # Where the most serious findings are, so a reviewer can judge them.
        ranked = sorted((i for i in c['evidence']['issues'] if i.get('id') != 'SCAN_REVIEW'),
                        key=lambda i: order.index(i['severity']) if i.get('severity') in order else 4)
        out = []
        for issue in ranked[:limit]:
            location = issue.get('location') if isinstance(issue.get('location'), dict) else {}
            out.append({'id': issue.get('id'), 'severity': issue.get('severity'),
                        'at': security._single_line(location.get('file', '?'), 120) + ':' +
                              security._single_line(location.get('start_line', '?'), 12),
                        'match': security._readable(issue.get('finding') or
                                                    issue.get('pattern') or '', 100)})
        return out
    compact['components'] = [
        {**{k: v for k, v in c.items() if k != 'evidence'},
         'evidence': {'risk': risk(c)},
         'top_findings': top_findings(c),
         'issue_count': len(c['evidence']['issues']),
         'file_count': len(c['evidence']['files'])}
        for c in payload['components']]
    compact['note'] = payload['note'] + ' Detailed evidence is recomputed at activation.'
    return compact


def dispatch(message):
    """Pure MCP JSON-RPC dispatcher. Never print non-protocol text to stdout."""
    method = message.get('method')
    if method == 'initialize':
        params = message.get('params') or {}
        requested = params.get('protocolVersion', PROTOCOL)
        negotiated = requested if requested in KNOWN_PROTOCOLS else PROTOCOL
        return {'protocolVersion': negotiated, 'capabilities': {'tools': {}},
                'serverInfo': {'name': 'dev-workspace-skill-security', 'version': '1.0.0'}}
    if method == 'ping':
        return {}
    if method == 'tools/list':
        return {'tools': tool_list()}
    if method == 'tools/call':
        try:
            payload = _tool_call(message.get('params'))
            return {'content': [{'type': 'text', 'text': json.dumps(payload)}],
                    'isError': False}
        except (OSError, ValueError, KeyError, TypeError) as exc:
            return {'content': [{'type': 'text', 'text': str(exc)}],
                    'isError': True}
    raise ValueError('Unsupported MCP method: ' + str(method))


def serve():
    for raw in sys.stdin.buffer:
        if len(raw) > 1024 * 1024:
            return 1
        try:
            message = json.loads(raw)
            if not isinstance(message, dict):
                raise ValueError('MCP message must be a JSON object')
            if 'id' not in message:  # notifications don't receive responses
                continue
            reply = {'jsonrpc': '2.0', 'id': message['id']}
            try:
                reply['result'] = dispatch(message)
            except (ValueError, TypeError, KeyError) as exc:
                reply['error'] = {'code': -32601, 'message': str(exc)}
        except (ValueError, TypeError, KeyError):
            reply = {'jsonrpc': '2.0', 'id': None,
                     'error': {'code': -32700, 'message': 'Invalid JSON-RPC request'}}
        sys.stdout.write(json.dumps(reply, separators=(',', ':')) + '\n')
        sys.stdout.flush()
    return 0


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stdio', action='store_true', help='Serve MCP over stdio (default)')
    parser.parse_args()
    raise SystemExit(serve())
