"""Codex/Claude Code PreToolUse guard for SkillSpector-controlled installs.

Skills and plugins must arrive through the reviewed install workflow. Direct
installation managers and writes into active skill/plugin folders are blocked.
Host hooks are best-effort: they cannot enforce operating-system permissions.
"""
import json
import posixpath
import re
import sys

INSTALL = [
    re.compile(r'\bclaude\s+plugin\s+install\b(?!\s+[a-z0-9][a-z0-9-]*@dev-workspace\s*$)', re.I),
    re.compile(r'\bcodex\s+plugin\s+(?:add|install)\b', re.I),
    re.compile(r'\b(?:npx(?:\s+-y)?|bunx|pnpm(?:\s+dlx)?|yarn\s+dlx)\s+'
               r'(?:@[^\s]+/)?skills?\s+(?:add|install|update)\b', re.I),
]
ACTIVE = re.compile(
    r'(?:^|[/\s"\x27])(?:[^\s"\x27]*?/)?'
    r'(?:\.claude/skills|\.claude/plugins|\.agents/skills|\.codex/plugins)'
    r'(?:/|[/\s"\x27]|$)', re.I,
)
# Updates are allowed only for Bryan's own marketplace; first installs stay manual.
PLUGIN_UPDATE = re.compile(r'\bclaude\s+plugins?\s+(?:update|upgrade)\b([^;&|\r\n]*)', re.I)
OWN_PLUGIN = re.compile(r'[a-z0-9][a-z0-9-]*@dev-workspace', re.I)


def _foreign_plugin_update(command):
    """True when a plugin update names anything other than name@dev-workspace."""
    for match in PLUGIN_UPDATE.finditer(command):
        tokens = match.group(1).split()
        names, skip = [], False
        for token in tokens:
            if skip:
                skip = False
            elif token in ('--scope', '-s'):
                skip = True
            elif re.fullmatch(r'\d*(?:>>?|<)', token):  # "> file", "2> nul": target follows
                skip = True
            elif re.match(r'\d*(?:>>?|<)', token):  # 2>&1, >file, 2>nul
                pass
            elif not token.startswith('-'):
                names.append(token.strip('"\''))
        if not names or not all(OWN_PLUGIN.fullmatch(n) for n in names):
            return True
    return False


MUTATE = re.compile(
    r'\b(?:git\s+(?:clone|pull|checkout|reset)|'
    r'copy-item|move-item|new-item|set-content|add-content|'
    r'cp|mv|install|robocopy|xcopy|mkdir|ln\s+-s)\b', re.I)

# The files that make the install gate. An agent must not rewrite the code
# that decides whether it may install something. Bryan edits them himself.
GATE_FILE = re.compile(
    r'(?:^|[/\s"\x27])(?:skill_security_hook|native_approval_mcp|secure_operations)\.py\b'
    r'|(?:^|[/\s"\x27])skill-approval-card/hooks/', re.I)
# Shell forms that change, replace or delete a file (in addition to MUTATE).
SHELL_WRITE = re.compile(
    r'\b(?:out-file|remove-item|rename-item|clear-content|rm|del|erase|ren|'
    r'git\s+(?:restore|apply|rm|mv|stash)|sed\s+(?:-[a-z]*i|--in-place)|'
    r'perl\s+-[a-z]*i|truncate|tee|dd)\b|>|\.(?:write_text|write_bytes|writelines|write)\s*\(|'
    r'\bopen\s*\([^)]*[\x27"][wax+]', re.I)
    
GATE_REASON = ('Changes to the install-gate files (security hook, security MCP, '
          'secure_operations.py, approval card) are blocked for agents; '
          'ask Bryan to make this edit himself')

def _gate_write(tool, args, command):
    """True when an edit or shell command would change an install-gate file."""
    if tool in ('Write', 'Edit', 'MultiEdit', 'NotebookEdit'):
        path = str(args.get('file_path') or args.get('notebook_path') or args.get('path') or '')
        return bool(GATE_FILE.search(path.replace('\\', '/')))
    if tool in ('Bash', 'PowerShell') and command:
        normalized = command.replace('\\', '/')
        return bool(GATE_FILE.search(normalized) and
                    (MUTATE.search(normalized) or SHELL_WRITE.search(normalized)))
    return False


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
    if any(GATE_FILE.search(path) for path in targets):
        return GATE_REASON, None
    return None, None


def decide(payload):
    """Return (block_reason, None); the second value is kept for compatibility."""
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
    raw_command = args.get('command') or args.get('shell_command') or args.get('cmd') or ''
    if isinstance(raw_command, list):
        raw_command = ' '.join(map(str, raw_command))
    if _gate_write(tool, args, raw_command if isinstance(raw_command, str) else ''):
        return GATE_REASON, None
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
        if _foreign_plugin_update(normalized):
            return ('Plugin updates are allowed only as claude plugin update '
                    '<name>@dev-workspace; ask Bryan to update other plugins himself'), None
        if ACTIVE.search(normalized) and MUTATE.search(normalized) and not bounded_read:
            return 'Direct activation in agent skill/plugin directories is blocked', None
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
        reason, _ = decide(payload)
    except (ValueError, TypeError):
        reason = 'Malformed security-hook JSON input'
    if reason:
        print(reason, file=sys.stderr)
        return 2
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
