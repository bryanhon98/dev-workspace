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
    r'(?:\.claude/skills|\.claude/plugins|\.agents/skills|\.codex/skills|\.codex/plugins)'
    r'(?:/|[/\s"\x27]|$)', re.I,
)
# Updates are allowed only for Bryan's own marketplace; first installs stay manual.
PLUGIN_UPDATE = re.compile(r'\bclaude\s+plugins?\s+(?:update|upgrade)\b([^;&|\r\n]*)', re.I)
OWN_PLUGIN = re.compile(r'[a-z0-9][a-z0-9-]*@dev-workspace', re.I)

# Quoted text that is only data: a value after '=' or the argument of an
# echo-style command. Double-quoted text counts only without $ or backtick,
# because those expand or run code inside double quotes.
DATA_LITERAL = re.compile(
    r'(?:=|\b(?:write-output|write-host|echo)\s+)\s*'
    r'(\x27(?:[^\x27]|\x27\x27)*\x27|"[^"`$]*")', re.I)


# Recognizing messages and data values costs more on huge commands. Above this
# size nothing is treated as text, so the guard only gets stricter.
TEXT_LIMIT = 20000


def _data_spans(command):
    if len(command) > TEXT_LIMIT:
        return []
    return [m.span(1) for m in DATA_LITERAL.finditer(command)]


def _foreign_plugin_update(command):
    """True when a plugin update names anything other than name@dev-workspace.

    Text such as "claude plugin update reported 0.2.7 to 0.3.0" inside a log
    value is not a command: it is skipped when it sits in a data literal, has
    two or more words after "update" and names no plugin@marketplace.
    """
    spans = _data_spans(command)
    for match in PLUGIN_UPDATE.finditer(command):
        span = next((s for s in spans if s[0] < match.start() < s[1]), None)
        if span:
            words = command[match.end(0) - len(match.group(1)):span[1] - 1].split()
            if '@' not in ''.join(words) and len(words) >= 2:
                continue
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


# Command words that copy, move or create files. A word that follows a hyphen
# (the "install" in skill-install-review) is part of a name, not a command.
# A name that starts with one (install-dependencies.mjs) still counts.
MUTATE = re.compile(
    r'(?<![\w-])(?:git\s+(?:clone|pull|checkout|reset)|'
    r'copy-item|move-item|new-item|set-content|add-content|'
    r'cp|mv|install|robocopy|xcopy|mkdir|ln\s+-s)\b', re.I)

# The files that make the install gate. An agent must not rewrite the code
# that decides whether it may install something. Bryan edits them himself.
GATE_NAMES = r'(?:skill_security_hook|native_approval_mcp|secure_operations)\.py\b|skill-approval-card/hooks/'
GATE_FILE = re.compile(
    r'(?:^|[/\s"\x27])(?:skill_security_hook|native_approval_mcp|secure_operations)\.py\b'
    r'|(?:^|[/\s"\x27])skill-approval-card/hooks/', re.I)
# Shell and script forms that change, replace or delete a file (in addition
# to MUTATE). Output redirection is judged by _redirect_writes.
SHELL_WRITE = re.compile(
    r'\b(?:out-file|remove-item|rename-item|clear-content|rm|del|erase|ren|'
    r'git\s+(?:restore|apply|rm|mv|stash)|sed\s+(?:-[a-z]*i|--in-place)|'
    r'perl\s+-[a-z]*i|truncate|tee|dd)\b|\.(?:write_text|write_bytes|writelines|write)\s*\(|'
    r'\bopen\s*\([^)]*[\x27"][wax+]|'
    r'\bshutil\.(?:copy\w*|move)\s*\(|\bos\.(?:remove|unlink|rename|replace)\s*\(|'
    r'::(?:WriteAll\w*|AppendAll\w*|Copy|Move|Delete|Replace)\s*\(', re.I)
REDIRECT = re.compile(
    r'>>?[ \t]*(?:(?P<skip>&|\$null)|(?P<target>[\x27"]?[A-Za-z0-9_./:~-]+[\x27"]?)(?P<end>[\s;|&)]|$))?',
    re.I)

# A git commit message is text for git, never run by the shell: PowerShell
# here-strings, single-quoted text, or double-quoted text without $ or backtick.
COMMIT_MESSAGE = re.compile(
    r'(\bgit\s+commit\b[^\n;|&]*?\s(?:-[a-z]*m|--message)(?:\s+|=))'
    r'(@\x27\r?\n.*?\r?\n\x27@|\x27(?:[^\x27]|\x27\x27)*\x27|"[^"`$]*")', re.I | re.S)
PROSE_GATE = re.compile(r'(?:' + GATE_NAMES + r')[^\s\x27"]*\s+\S', re.I)


def _redirect_writes(command):
    """True when a '>' may write somewhere other than a plain, non-gate path.

    '2>&1', '>$null' and '> C:/Temp/copy.py' are harmless here. A gate file,
    a variable or any other unclear target counts as a write.
    """
    for match in REDIRECT.finditer(command):
        if match.group('skip'):
            continue
        target = match.group('target')
        if target and not re.search(GATE_NAMES, target, re.I):
            continue
        return True
    return False


def _without_text(command):
    """Drop commit messages and prose values that only mention gate files.

    A data value keeps its place when the gate name stands alone (a path
    held in a variable) or when the value itself holds a write command.
    """
    if len(command) > TEXT_LIMIT:
        return command
    command = COMMIT_MESSAGE.sub(lambda m: m.group(1) + 'MSG', command)
    pieces, last = [], 0
    for start, end in _data_spans(command):
        value = command[start:end]
        if (PROSE_GATE.search(value) and not MUTATE.search(value) and
                not SHELL_WRITE.search(value) and '>' not in value):
            pieces.append(command[last:start] + "'TEXT'")
            last = end
    pieces.append(command[last:])
    return ''.join(pieces)


GATE_REASON = ('Changes to the install-gate files (security hook, security MCP, '
               'secure_operations.py, approval card) are blocked for agents; '
               'ask Bryan to make this edit himself')


def _gate_write(tool, args, command):
    """True when an edit or shell command would change an install-gate file."""
    if tool in ('Write', 'Edit', 'MultiEdit', 'NotebookEdit'):
        path = str(args.get('file_path') or args.get('notebook_path') or args.get('path') or '')
        return bool(GATE_FILE.search(path.replace('\\', '/')))
    if tool in ('Bash', 'PowerShell') and command:
        normalized = _without_text(command.replace('\\', '/'))
        return bool(GATE_FILE.search(normalized) and
                    (MUTATE.search(normalized) or SHELL_WRITE.search(normalized) or
                     _redirect_writes(normalized)))
    return False


# Pieces of a shell command. Split everywhere, inside quotes too, so that
# 'git add x; python server.py' cannot hide the second command.
SEGMENT = re.compile(r'\$\(|`|\(|\)|\||&|;|\r|\n')
LAUNCHER = re.compile(
    r'(?<![\w.-])(?:python[\d.]*w?|py|uv|uvx|pipx|node|bash|sh|zsh|cmd|powershell|pwsh|'
    r'start-process|invoke-expression|iex|exec|eval|source|import|runpy)(?![\w-])'
    r'|(?:^|\s)-m\s|(?:^|\s)\.\s', re.I)


def _runs_security_server(command):
    """True when a piece of the command could start the security MCP server.

    Staging, diffing, reading or searching the file is allowed. A piece that
    names the server and starts with it or holds an interpreter is blocked.
    """
    for segment in SEGMENT.split(command):
        if 'native_approval_mcp' not in segment.lower():
            continue
        words = segment.split()
        if 'native_approval_mcp' in words[0].lower() or LAUNCHER.search(segment):
            return True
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

# Codex plugin's own runner. Allowed only as one node call to the
# installed companion script, with no chaining, substitution or redirect.
CODEX_COMPANION = re.compile(
    r'\A\s*node\s+(?P<q>"?)[^"\n]*/\.claude/plugins/cache/openai-codex/codex/'
    r'[0-9][0-9.]*/scripts/codex-companion\.mjs(?P=q)\s+'
    r'(?:task|task-resume-candidate|status|result|cancel)(?=\s|\Z)', re.I)
QUOTED_TEXT = re.compile(r'"(?:[^"\\]|\\.)*"|\'[^\']*\'')


def _codex_companion_call(normalized):
    """True only for a single, plain codex-companion.mjs call."""
    if not CODEX_COMPANION.match(normalized):
        return False
    if '$(' in normalized or '`' in normalized:
        return False
    outside_quotes = QUOTED_TEXT.sub('', normalized)
    return not re.search(r'[;&|<>\n]', outside_quotes)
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
                _runs_security_server(_without_text(normalized)) and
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
        if (ACTIVE.search(normalized) and MUTATE.search(normalized) and not bounded_read
                and not _codex_companion_call(normalized)):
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
    except Exception as error:  # an unexpected error must block, never allow
        reason = f'Security hook error ({type(error).__name__}); blocked to stay safe'
    if reason:
        print(reason, file=sys.stderr)
        return 2
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
