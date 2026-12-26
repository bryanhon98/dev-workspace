#!/usr/bin/env python3
"""Read-only check: which installed skills have a newer upstream version?

For each skill installed on the host, it finds the skill's record in
inventory.json and compares the recorded version with its source:

- GitHub source pinned to a commit (".../tree/<sha>/<path>"): changed when
  any file under <path> changed between that commit and the default branch.
- GitHub source with only a commit in "version": changed when the repository
  moved on (the skill's folder is unknown, so this may be a false alarm).
- npm source ("npm:<package>@<version>/..."): changed when npm's latest
  version differs.
- Bryan's own skills in this repo: changed when the installed files differ
  from the repo copy.

Core advisor skills are pinned to their saved copy, so they are compared by the
pinned revision and marked as pinned.

On Claude it also compares the installed plugins with inventory.json, because a
plugin that is not recorded there cannot be restored on another device.

It never downloads, scans or installs anything. Updates still go through the
skill-install-review workflow (scan, then Bryan's Allow).
"""
import argparse
import http.client
import json
from pathlib import Path
import re
import sys
import urllib.error
import urllib.request

sys.path.insert(0, str(Path(__file__).resolve().parent))
import host_profiles

ROOT = Path(__file__).resolve().parents[1]
OWN_REPO = 'bryanhon98/dev-workspace'
USER_AGENT = 'dev-workspace-update-check'
SHA = re.compile(r'[0-9a-f]{40}')
GITHUB = re.compile(r'https://github\.com/([\w.-]+)/([\w.-]+?)(?:\.git)?'
                    r'(?:/tree/([^/]+)(?:/(.+?))?)?/?$')
NPM = re.compile(r'npm:((?:@[\w.-]+/)?[\w.-]+)@([\w.+-]+)')


def fetch_json(url):
    request = urllib.request.Request(url, headers={'User-Agent': USER_AGENT,
                                                   'Accept': 'application/json'})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def installed_skills(skills_root):
    root = Path(skills_root)
    if not root.is_dir():
        return []
    return sorted(p.name for p in root.iterdir() if (p / 'SKILL.md').is_file())


def _files(folder):
    folder = Path(folder)
    return {str(p.relative_to(folder)).replace('\\', '/'): p.read_bytes()
            for p in folder.rglob('*') if p.is_file() and '__pycache__' not in p.parts}


def source_of(entry):
    """Where a skill comes from, as one of: own, github, npm, unknown."""
    source = str(entry.get('source') or '')
    version = str(entry.get('version') or '')
    npm = NPM.match(source)
    if npm:
        return {'kind': 'npm', 'package': npm.group(1), 'version': npm.group(2)}
    match = GITHUB.match(source)
    if not match:
        return {'kind': 'unknown', 'reason': 'source is not a GitHub or npm link'}
    owner, repo, ref, path = match.groups()
    if (owner + '/' + repo).lower() == OWN_REPO:
        return {'kind': 'own', 'path': path or ''}
    if ref and SHA.fullmatch(ref):
        return {'kind': 'github', 'repo': owner + '/' + repo, 'sha': ref, 'path': path or ''}
    if SHA.fullmatch(version):
        return {'kind': 'github', 'repo': owner + '/' + repo, 'sha': version, 'path': ''}
    return {'kind': 'unknown', 'reason': 'no pinned commit recorded'}


def check_one(name, entry, skills_root, fetch=fetch_json, cache=None):
    cache = {} if cache is None else cache
    if entry is None:
        return {'name': name, 'status': 'unknown', 'note': 'not in inventory.json'}
    where = source_of(entry)
    result = {'name': name, 'installed': entry.get('version'),
              'source': entry.get('source')}
    try:
        if where['kind'] == 'own':
            repo_copy = ROOT / where['path']
            if not (repo_copy / 'SKILL.md').is_file():
                return {**result, 'status': 'unknown', 'note': 'repo copy not found'}
            same = _files(repo_copy) == _files(Path(skills_root) / name)
            return {**result, 'status': 'current' if same else 'update',
                    'note': 'your own skill; ' + ('matches the repo' if same else
                                                'the repo copy is different')}
        if where['kind'] == 'npm':
            key = 'npm:' + where['package']
            if key not in cache:
                cache[key] = fetch('https://registry.npmjs.org/' + where['package'] + '/latest')
            latest = str(cache[key].get('version'))
            return {**result, 'latest': latest,
                    'status': 'current' if latest == where['version'] else 'update'}
        if where['kind'] == 'github':
            api = 'https://api.github.com/repos/' + where['repo']
            key = 'compare:' + where['repo'] + '@' + where['sha']
            if key not in cache:
                cache[key] = fetch(api + '/compare/' + where['sha'] + '...HEAD')
            compare = cache[key]
            commits = compare.get('commits') or []
            latest = commits[-1]['sha'] if commits else where['sha']
            result['latest'] = latest
            if not compare.get('ahead_by'):
                return {**result, 'status': 'current'}
            if not where['path']:
                return {**result, 'status': 'maybe',
                        'note': 'the repository changed; the skill folder is not recorded'}
            prefix = where['path'].rstrip('/') + '/'
            changed = [f['filename'] for f in compare.get('files') or []
                       if f.get('filename', '').startswith(prefix)]
            if changed:
                return {**result, 'status': 'update', 'changed_files': len(changed)}
            if len(compare.get('files') or []) >= 300:
                return {**result, 'status': 'maybe', 'note': 'too many changes to list'}
            return {**result, 'status': 'current',
                    'note': 'the repository changed, but not this skill'}
        return {**result, 'status': 'unknown', 'note': where['reason']}
    except (urllib.error.URLError, http.client.HTTPException, OSError, ValueError, KeyError, TypeError) as exc:
        return {**result, 'status': 'error', 'note': str(exc)[:200]}


def _device_json(path):
    return json.loads(path.read_text(encoding='utf-8')) if path.is_file() else {}


def check_plugins(components, claude_home):
    """Claude plugins on this device that inventory.json does not describe correctly. Local files only."""
    installed = _device_json(Path(claude_home) / 'plugins/installed_plugins.json').get('plugins') or {}
    enabled = _device_json(Path(claude_home) / 'settings.json').get('enabledPlugins') or {}
    by_id, by_name = {}, {}
    for item in components:
        if item.get('kind') == 'plugin' and 'claude' in item.get('hosts', ['claude']):
            # A plugin_id names the exact marketplace; a namesake from elsewhere is a different plugin.
            if item.get('plugin_id'):
                by_id[item['plugin_id']] = item
            else:
                by_name[item['name']] = item
    problems = []
    for key, copies in sorted(installed.items()):
        record = by_id.get(key) or by_name.get(key.split('@')[0])
        versions = sorted({str(copy.get('version')) for copy in copies})
        if record is None:
            problems.append({'plugin': key, 'problem': 'installed but not in inventory.json'})
        elif record.get('audit_status') in ('blocked', 'deferred') or record.get('status') == 'retired':
            state = 'retired' if record.get('status') == 'retired' else record['audit_status']
            problems.append({'plugin': key, 'problem': 'installed but recorded as ' + state})
        elif versions != [str(record.get('version'))]:
            problems.append({'plugin': key, 'problem': 'installed version ' + ', '.join(versions) +
                             ', but inventory.json says ' + str(record.get('version'))})
    # Mods built into Claude Code (name@builtin) are never in the installed list.
    problems += [{'plugin': key, 'problem': 'turned on in settings but not installed'}
                 for key, on in sorted(enabled.items())
                 if on and key not in installed and not key.endswith('@builtin')]
    return {'checked': len(installed), 'problems': problems}


def compare_usual(host, components, skills, enabled=None):
    """Differences between this device and the `usual_setup` marks. enabled=None skips plugins."""
    usual = [c for c in components if host in c.get('usual_setup', [])]
    marked = {c['name'] for c in usual if c['kind'] == 'skill'}
    here = set(skills)
    problems = [(n, 'on this device, not marked usual') for n in sorted(here - marked)]
    problems += [(n, 'marked usual, not on this device') for n in sorted(marked - here)]
    if enabled is not None:
        marked = {c['plugin_id'] for c in usual if c['kind'] == 'plugin' and c.get('plugin_id')}
        here = {k for k, on in enabled.items() if on}
        problems += [(n, 'turned on here, not marked usual') for n in sorted(here - marked)]
        problems += [(n, 'marked usual, not turned on here') for n in sorted(marked - here)]
    return [{'name': n, 'problem': p} for n, p in problems]


def check(host, skills_root=None, fetch=fetch_json, claude_home=None):
    skills_root = Path(skills_root or host_profiles.default_skills_root(host))
    inventory = json.loads((ROOT / 'inventory.json').read_text(encoding='utf-8'))
    entries = {}
    for item in inventory['components']:
        if item.get('kind') == 'skill':
            # A Codex update must not overwrite Claude's recorded revision.
            # Only source/version change per host; keep the canonical identity.
            override = item.get('host_overrides', {}).get(host, {})
            selected = dict(item)
            for key in ('version', 'source'):
                if key in override:
                    selected[key] = override[key]
            entries.setdefault(item['name'], selected)
    advisor = inventory.get('advisor') or {}
    pinned = {p['name']: p for p in advisor.get('payloads', [])
              if p['name'] in advisor.get('required_skills', [])}
    for name, payload in pinned.items():
        entries[name] = {**entries.get(name, {}), 'name': name,
                         'version': payload['version'], 'source': payload['source']}
    cache = {}
    results = [check_one(name, entries.get(name), skills_root, fetch, cache)
               for name in installed_skills(skills_root)]
    for r in results:
        if r['name'] in pinned and r['status'] == 'update' and source_of(entries[r['name']])['kind'] != 'own':
            r['note'] = 'core skill, pinned: save and review the new version in the repo first'
    report = {'host': host, 'checked': len(results),
              'updates': [r['name'] for r in results if r['status'] == 'update'],
              'results': results}
    if host == 'claude' and claude_home is not None:
        report['plugins'] = check_plugins(inventory['components'], claude_home)
        enabled = _device_json(Path(claude_home) / 'settings.json').get('enabledPlugins') or {}
        report['usual_setup'] = compare_usual(host, inventory['components'], installed_skills(skills_root), enabled)
    return report


WORDS = {'current': 'up to date', 'update': 'UPDATE AVAILABLE',
         'maybe': 'maybe changed', 'unknown': 'cannot check', 'error': 'check failed'}


def text_report(report):
    lines = ['Skill updates on ' + report['host'] + ': ' +
             (str(len(report['updates'])) + ' available' if report['updates'] else 'none') +
             ' (' + str(report['checked']) + ' skills checked)']
    order = ['update', 'maybe', 'error', 'unknown', 'current']
    for r in sorted(report['results'], key=lambda r: (order.index(r['status']), r['name'])):
        line = '- ' + r['name'] + ': ' + WORDS[r['status']]
        if r.get('note'):
            line += ' (' + r['note'] + ')'
        lines.append(line)
    plugins = report.get('plugins')
    if plugins:
        lines.append('Plugins compared with inventory.json: ' +
                     (str(len(plugins['problems'])) + ' to fix' if plugins['problems'] else 'all match') +
                     ' (' + str(plugins['checked']) + ' plugins checked)')
        lines += ['- ' + p['plugin'] + ': PLUGIN RECORD PROBLEM (' + p['problem'] + ')'
                  for p in plugins['problems']]
    if 'usual_setup' in report:
        lines.append('Your usual setup in inventory.json: ' + ('matches this device' if not report['usual_setup']
                     else str(len(report['usual_setup'])) + ' to fix (edit usual_setup)'))
        lines += ['- ' + p['name'] + ': ' + p['problem'] for p in report['usual_setup']]
    lines.append('Nothing was installed. Updates go through the security review and your Allow.')
    return '\n'.join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('--host', choices=['claude', 'codex'], default='claude')
    parser.add_argument('--json', action='store_true', help='print JSON instead of text')
    args = parser.parse_args(argv)
    report = check(args.host, claude_home=host_profiles.default_home('claude') if args.host == 'claude' else None)
    print(json.dumps(report, indent=2) if args.json else text_report(report))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
