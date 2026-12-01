"""Codex/Claude Code PreToolUse interception for SkillSpector-controlled operations.

For a simple HTTPS GitHub clone, rewrite the command to the staged scanner workflow.
Direct installation managers and unmanaged writes are blocked, not secretly allowed.
Host hooks are best-effort: they cannot enforce operating-system permissions.
"""
import hashlib
import json
import os
import posixpath
from pathlib import Path
import re
import shlex
import subprocess
import sys

INSTALL = [
    re.compile(r'\bclaude\s+plugin\s+install\b', re.I),
    re.compile(r'\bcodex\s+plugin\s+(?:add|install)\b', re.I),
    re.compile(r'\b(?:npx(?:\s+-y)?|bunx|pnpm(?:\s+dlx)?|yarn\s+dlx)\s+'
               r'(?:@[^\s]+/)?skills?\s+(?:add|install|update)\b', re.I),
]
ACTIVE = re.compile(
    r'(?:^|[/\s"\x27])(?:[^\s"\x27]*?/)?'
    r'(?:\.claude/skills|\.claude/plugins|\.agents/skills|\.codex/plugins)'
    r'(?:/|[/\s"\x27]|$)', re.I,
)
MUTATE = re.compile(
    r'\b(?:git\s+(?:clone|pull|checkout|reset)|'
    r'copy-item|move-item|new-item|set-content|add-content|'
    r'cp|mv|install|robocopy|xcopy|mkdir|ln\s+-s)\b', re.I)
CLONE = re.compile(
    r'^git\s+clone\s+(?:--\s+)?'
    r'(https://github[.]com/[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+(?:[.]git)?/?)'
    r'(?:\s+([A-Za-z0-9_.\\/-]+))?\s*$', re.I)


def _bounded_file_read(command):
    """Recognize one literal file read, never a general shell expression.

    A path may contain words such as 'install' without being an executable.
    Keep this intentionally narrow: no expansion, wildcard, redirection,
    pipeline, command separator, call operator, or extra arguments.
    """
    path = r'(?:[A-Za-z0-9_./:-]+|\'[A-Za-z0-9_./: -]+\'|"[A-Za-z0-9_./: -]+")'
    return bool(re.fullmatch(
        r'(?:Get-Content(?: +-LiteralPath)?|cat|type) +' + path +
        r'(?: +-TotalCount +[0-9]+)?', command.strip(), re.I))


# Reviewed Sites 1.1.7 local dependency entrypoint and its complete local module
# import closure. This is not an allowance for arbitrary plugin scripts or a
# sandbox for package-manager lifecycle code. Project execution authorization
# and host-native permissions remain separate requirements.
SITES_INSTALL_HASHES = {
    'install-dependencies.mjs': '7c2634d14a6db9fabd63ef79885722e9567b88e805589860ad29704c39a04765',
    'package-manager.mjs': '7002c22cd4274e820e86f378fbe7411ca843f40f650a71a5bc268c59e7f3d86d',
    'install-report.mjs': '237093a759fc0860253492f6c1d962b78bb54735e5f3ca9187a236e06c71a304',
    'pnpm-bootstrap.mjs': 'efe947171526942444ae15979b223dee562847d5576a8e1d2b430999ba553236',
    'configure-execution-profile.mjs': 'c4cb280899b966a7df0ad64b050d2b5f24c1ca4b2f39fd9606a984d7f96ec5bb',
    'workflow-metrics.mjs': '33ddaf60a96ab73c9c9673b5acf7015b2e84025454544d5869554b2b3e94ee17',
}


def _real_path(path):
    """Reject every linked ancestor, including Windows directory junctions."""
    if not path.is_absolute():
        return False
    for part in [path, *path.parents]:
        if part.is_symlink() or (hasattr(part, 'is_junction') and part.is_junction()):
            return False
    return path.exists() and path.resolve(strict=True) == path


def _sites_dependency_helper(command, cwd, args):
    """Narrow filename false-positive exception for the reviewed local helper.

    Ordinary project install scripts are intentionally retained by Sites. A
    valid manifest identifies a Site; it is NOT a claim that its code is safe.
    No helper is executed here. Unknown versions or changed imports fail closed.
    """
    literal = r'(?:[A-Za-z0-9_./:-]+|\'[A-Za-z0-9_./: -]+\'|"[A-Za-z0-9_./: -]+")'
    match = re.fullmatch(r'node +(' + literal + r')', command.strip())
    if not match or not isinstance(cwd, str) or args.get('env'):
        return False
    # Do not extend the exception to preloads, managed bootstrap, or redirected
    # package/runtime executables. PATH remains normal host execution context.
    if any(os.environ.get(key) for key in (
            'NODE_OPTIONS', 'NODE_PATH', 'SITES_PNPM_BIN', 'SITES_RUNTIME_ROOT',
            'SITES_PROJECT_ROOT', 'SITES_MANAGED_LINUX_CONTAINER')):
        return False
    raw = match.group(1)
    if raw[0] in ('\'', '"'):
        raw = raw[1:-1]
    try:
        helper = Path(raw)
        expected = Path.home() / '.codex/plugins/cache/openai-curated-remote/sites/1.1.7/scripts/install-dependencies.mjs'
        project = Path(cwd)
        if helper != expected or not _real_path(helper) or not _real_path(project) or not project.is_dir():
            return False
        if ACTIVE.search(project.as_posix()) or '.codex/skills' in project.as_posix().lower():
            return False
        for name, expected_hash in SITES_INSTALL_HASHES.items():
            file = helper.parent / name
            if not _real_path(file) or not file.is_file() or file.stat().st_size > 262144:
                return False
            if hashlib.sha256(file.read_bytes()).hexdigest() != expected_hash:
                return False
        for relative in ('package.json', '.openai/hosting.json'):
            file = project / relative
            if not _real_path(file) or not file.is_file() or file.stat().st_size > 262144:
                return False
            value = json.loads(file.read_text(encoding='utf-8'))
            if not isinstance(value, dict):
                return False
            if relative.endswith('hosting.json') and not re.fullmatch(r'appgprj_[A-Za-z0-9]+', str(value.get('project_id', ''))):
                return False
        runtime = project / '.sites-runtime'
        if (runtime.exists() or runtime.is_symlink()) and (not _real_path(runtime) or not runtime.is_dir()):
            return False
        if (runtime / 'pnpm-bootstrap-pending').exists():
            return False
        return True
    except (OSError, ValueError, RuntimeError):
        return False

def _clone_command(url, destination, cwd=None):
    script = str(Path(__file__).resolve().with_name('secure_operations.py'))
    parts = [sys.executable, script, 'clone', '--url', url]
    if destination:
        parts.extend(['--destination', destination])
    if cwd:
        parts.extend(['--cwd', str(cwd)])
    return subprocess.list2cmdline(parts) if os.name == 'nt' else shlex.join(parts)

def _patch_decision(args):
    """Inspect patch destinations only; patch prose is never a shell command.

    Accept the documented patch envelope and file operations. Unknown or
    ambiguous syntax is blocked rather than falling through to a text search.
    Shell tools still use their existing independent command guards.
    """
    values = [args[key] for key in ('patch', 'command', 'input', 'shell_command', 'cmd')
              if key in args and args[key] not in (None, '')]
    if len(values) != 1 or not isinstance(values[0], str):
        return 'Missing or ambiguous patch input', None
    lines = values[0].strip().splitlines()
    if (len(lines) < 3 or lines[0] != '*** Begin Patch' or
            lines[-1] != '*** End Patch'):
        return 'Malformed patch envelope', None
    targets = []
    action = None
    can_move = False
    for line in lines[1:-1]:
        header = re.fullmatch(r'\*\*\* (Add File|Update File|Delete File|Move to): (.+)', line)
        if header:
            operation, path = header.groups()
            if operation == 'Move to':
                if not can_move:
                    return 'Malformed patch move', None
                can_move = False
            else:
                action = operation
                can_move = operation == 'Update File'
            if path != path.strip() or re.search(r'[\x00-\x1f\x7f]', path):
                return 'Malformed patch destination', None
            targets.append(posixpath.normpath(path.replace('\\', '/')))
            continue
        can_move = False
        if action == 'Add File' and line.startswith('+'):
            continue
        if action == 'Update File' and (
                line == '' or line.startswith((' ', '+', '-')) or
                line == '@@' or line.startswith('@@ ') or line == '*** End of File'):
            continue
        return 'Malformed or unsupported patch content', None
    if not targets:
        return 'Missing patch destination', None
    if any(ACTIVE.search(path) for path in targets):
        return 'Direct patching of active skill/plugin directories is blocked', None
    return None, None


def decide(payload):
    """Return (block_reason, replacement_command); never return both."""
    if not isinstance(payload, dict):
        return 'Invalid hook input', None
    if payload.get('hook_event_name') != 'PreToolUse':
        return None, None
    tool = str(payload.get('tool_name') or '')
    args = payload.get('tool_input')
    guarded = ('Bash', 'PowerShell', 'Write', 'Edit', 'MultiEdit',
               'NotebookEdit', 'apply_patch')
    if tool in guarded and not isinstance(args, dict):
        return 'Missing tool arguments', None
    if not isinstance(args, dict):
        return None, None
    if tool == 'apply_patch':
        return _patch_decision(args)
    if tool in ('Write', 'Edit', 'MultiEdit', 'NotebookEdit', 'apply_patch'):
        path = str(args.get('file_path') or args.get('path') or '')
        if ACTIVE.search(path.replace('\\', '/')):
            return 'Direct edits to active skill/plugin directories are blocked', None
    command = args.get('command') or args.get('shell_command') or args.get('cmd') or ''
    if isinstance(command, list):
        command = ' '.join(map(str, command))
    if tool in ('Bash', 'PowerShell') and not command:
        return 'Missing shell command', None
    if isinstance(command, str) and command:
        normalized = command.replace('\\', '/')
        if tool == 'apply_patch' and ACTIVE.search(normalized):
            return 'Direct patching of active skill/plugin directories is blocked', None
        # The MCP server is an installation entrypoint, not a shell command.
        # Host-native permission checks happen only on an MCP tool call.
        # MCP registration itself remains allowed.
        bounded_read = _bounded_file_read(normalized)
        inspection = bounded_read or bool(re.fullmatch(
            r'(?:Get-Content|cat|type)\s+[A-Za-z0-9_./-]+(?:\s+-TotalCount\s+\d+)?'
            r'|git\s+show\s+[A-Za-z0-9_:./-]+'
            r'|python\s+-m\s+unittest\s+discover\s+-s\s+tests'
            r'(?:\s+-p\s+test_[A-Za-z0-9_]+\.py)?(?:\s+-[qv])?',
            normalized.strip(), re.I))
        if (tool in ('Bash', 'PowerShell') and not inspection and
                'native_approval_mcp' in normalized.lower() and
                not re.search(r'\b(?:codex|claude)\s+mcp\s+add\b', normalized, re.I)):
            return ('The security MCP server must be invoked as an MCP tool, '
                    'not directly from an agent shell command'), None
        if any(p.search(normalized) for p in INSTALL):
            return ('Direct skill/plugin manager install or update blocked; use '
                    'secure_operations.py install --source <staged-dir> --name <skill-name> '
                    '(add --update for an existing controlled skill)'), None
        # Bash consumes unquoted backslashes; never authenticate a normalized
        # Windows spelling that could execute a different shell token.
        sites_helper = (tool in ('Bash', 'PowerShell') and
                        not (tool == 'Bash' and '\\' in command) and _sites_dependency_helper(
            normalized, args.get('workdir') or args.get('cwd') or payload.get('cwd'), args))
        if ACTIVE.search(normalized) and MUTATE.search(normalized) and not bounded_read and not sites_helper:
            return 'Direct activation in agent skill/plugin directories is blocked', None
        if tool in ('Bash', 'PowerShell') and re.search(r'\bgit\s+clone\b', normalized, re.I):
            match = CLONE.fullmatch(command.strip())
            if match:
                return None, _clone_command(match.group(1), match.group(2), payload.get('cwd'))
            return ('Unsupported or compound git clone command blocked; '
                    'use secure_operations.py clone --url <https-github-url> '
                    '--destination <dir>'), None
        if tool in ('Bash', 'PowerShell') and re.search(r'\bgit\b.*\bclone\b', normalized, re.I):
            return 'Unsupported Git clone syntax blocked; use controlled clone', None
    patch = str(args.get('patch') or '')
    if tool in ('Write', 'Edit', 'MultiEdit', 'apply_patch') and ACTIVE.search(patch.replace('\\', '/')):
        return 'Patching an active skill/plugin directory is blocked', None
    return None, None

def classify(payload):
    """Compatibility helper for tests: return blocking reason or None."""
    return decide(payload)[0]

def main():
    try:
        raw = sys.stdin.read(1048577)
        if len(raw) > 1048576:
            raise ValueError('Oversized security hook input')
        payload = json.loads(raw)
        reason, replacement = decide(payload)
    except (ValueError, TypeError):
        reason, replacement = 'Malformed security-hook JSON input', None
    if reason:
        print(reason, file=sys.stderr)
        return 2
    if replacement:
        original = payload['tool_input']
        edited = {**original, 'command': replacement}
        print(json.dumps({'hookSpecificOutput': {
            'hookEventName': 'PreToolUse',
            'permissionDecision': 'allow',
            'updatedInput': edited,
            'additionalContext': 'Git clone routed through staged SkillSpector inspection'}}))
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
