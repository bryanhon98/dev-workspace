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
            targets.append((operation, posixpath.normpath(path.replace('\\', '/'))))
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
    for op, path in targets:
        if OWNER_CODE.search(path):
            return GATE_REASON, None
        if op != 'Delete File' and _manifest(path):
            return INSTALL_REASON, None
    return None, None


# The hook and the code that approves changes to it must stay owner-controlled.
OWNER_CODE = re.compile(r'(?<![\w.-])(?:skill_security_hook|native_approval_mcp)\.py\b', re.I)
GATE_REASON = 'Use edit_shared_hook_once for the shared hook. Its approval server is owner-only.'
INSTALL_REASON = 'Direct skill/plugin install or update blocked. Use skill-install-review.'
MANIFEST = re.compile(r'/(?:SKILL\.md|plugin\.json)(?=$|[\s"\x27;|&)])', re.I)
MANAGER = re.compile(
    r'\b(?:codex\s+plugins?\s+(?:add|install|update|upgrade)|'
    r'claude\s+plugins?\s+(?:add|install)(?!\s+[\w-]+@dev-workspace\s*$)|'
    r'(?:npx(?:\s+-y)?|bunx|pnpm(?:\s+dlx)?|yarn\s+dlx)\s+'
    r'(?:@\S+/)?skills?(?:@\S+)?\s+(?:add|install|update|upgrade)|(?<![\w/.-])skills?\s+(?:add|install|update|upgrade))\b', re.I)
TRANSFER = re.compile(
    r'(?<![\w./-])(?:git\s+(?:clone|pull)|copy-item|move-item|copy|cp|mv|'
    r'install|robocopy|xcopy|rsync|ln\s+-s)(?=\s)', re.I)
WRITE = re.compile(r'\b(?:set-content|add-content|out-file|new-item|tee)\b|'
                   r'>>?|\.(?:write_text|write_bytes|write)\s*\(|::WriteAll\w*', re.I)


def _manifest(path):
    return ACTIVE.search(path) and MANIFEST.search(path)


# Remove only write verbs with a known, unrelated literal destination.
# Preserve the rest of the command so another write still triggers review.
_LITERAL = r"""(?:'[\w ./:-]+'|"[\w ./:-]+"|[\w./:][\w./:-]*)"""
_SHELL_DEST = re.compile(
    rf'(?im)(?:^|[;|&\n])\s*(?P<verb>'
    rf'(?:set-content|add-content|out-file)\s+(?:-(?:literalpath|path|filepath)\s+)?'
    rf'|(?:copy-item|cp)\s+(?:-literalpath\s+|-path\s+)?{_LITERAL}\s+(?:-destination\s+)?)'
    rf'(?P<dest>{_LITERAL})(?=[ \t]*(?:[;|&\n]|$)|[ \t]+(?:-value\s+)?{_LITERAL}[ \t]*(?:[;|&\n]|$))')
_DOTNET_DEST = re.compile(
    rf'(?i)(?P<verb>::(?:WriteAll\w*|AppendAll\w*)\s*\(\s*)(?P<dest>{_LITERAL})\s*,')
_PY_DEST = re.compile(
    r"""(?P<obj>\bPath\(\s*['"][\w ./:-]+['"]\s*\)|\b\w+)(?P<verb>\.write_(?:text|bytes)\s*\()""")
_PY_LOG = re.compile(
    r"""(?m)^[ \t]*with open\((?P<dest>['"][\w ./:-]+['"])\s*,\s*['"][aw]['"]"""
    r"""(?:,\s*(?:encoding|newline)\s*=\s*['"][\w/-]*['"])*\) as (\w+):\s*\2\.write\(""")


def _owner_write(command):
    if len(command) > TEXT_LIMIT:
        return _gate_write('Bash', {}, command)

    def unrelated(dest):
        return dest[0] != '-' and not OWNER_CODE.search(dest)

    def mask(match):
        if not unrelated(match['dest']):
            return match[0]
        if re.match(r'(?:cp|copy-item)\b', match['verb'], re.I):
            if not re.match(r'[ \t]*(?:[;|&\n]|$)', command[match.end():]):
                return match[0]
            if not re.search(r'\.\w+[\x27"]?$', match['dest']):
                return match[0]
        i, j = match.span('verb')
        return command[match.start():i] + 'SAFE ' + command[j:match.end()]

    for pattern in (_SHELL_DEST, _DOTNET_DEST):
        command = pattern.sub(mask, command)

    def python_write(match):
        dest = match['obj']
        if '(' not in dest:
            # Resolve only a single direct Path assignment before this call.
            if match.start() and command[match.start() - 1] == '.':
                return match[0]
            name = re.escape(dest)
            bindings = re.findall(rf"""(?m)^\s*{name}\s*=\s*Path\((['"][\w ./:-]+['"])\)\s*$""",
                                  command[:match.start()])
            if len(bindings) != 1 or len(re.findall(rf'\b{name}\s*=', command)) != 1:
                return match[0]
            dest = bindings[0]
        return match['obj'] + '.SAFE(' if unrelated(dest) else match[0]

    command = _PY_DEST.sub(python_write, command)
    command = _PY_LOG.sub(lambda m: 'LOG(' if unrelated(m['dest']) else m[0], command)
    return _gate_write('Bash', {}, command)


def _shell_reason(command):
    command = _without_text(command.replace('\\', '/'))
    if OWNER_CODE.search(command) and _owner_write(command):
        return GATE_REASON
    if len(command) <= TEXT_LIMIT and not ACTIVE.search(command):
        # A standalone literal documentation write has no executable suffix.
        if re.fullmatch(
                r"(?i)(?:set|add)-content +(?:-(?:literalpath|path) +)?"
                r"[\w./-]+\.(?:md|txt) +(?:-value +)?'[-\w ./,@#:]+\x27", command.strip()):
            return None
        # Generated unittest source inside a literal PowerShell Python script.
        # Ignore only argument-free command names in assertion fixture tuples.
        script = re.match(r"@'\r?\n(.*?)\r?\n'@ *\| *python(?: +-B)? *(?=\r?\n|$)",
                          command, re.S)
        if script and "\n'@" not in script[1]:
            def fixture(match):
                return re.sub(
                    r"'(?:claude plugin|codex plugin|npx skills|skills) "
                    r"(?:add|install|update|upgrade)'", "'EXAMPLE'", match[0])
            body = re.sub(
                r"(?m)^[ \t]*for +(\w+) +in +\('[-\w ./,@#]+'"
                r"(?:,\s*'[-\w ./,@#]+')+,?\):\s+self\.assert(?:Not)?In\(\1,",
                fixture, script[1])
            command = command[:script.start(1)] + body + command[script.end(1):]
    # Keep quoted log values intact when classifying plugin updates.
    command = re.sub(
        r'(?im)(^|[;&|])\s*(?:echo|write-host|write-output)\s+'
        r'(?:\x27[^\x27]*\x27|"[^"$\x60]*")\s*(?=[;&|]|$)', r'\1', command)
    if _foreign_plugin_update(command):
        return INSTALL_REASON
    for part in re.split(r'[;\r\n]|&&|\|\|', command):
        part = part.strip()
        if MANAGER.search(part):
            return INSTALL_REASON
        if not ACTIVE.search(part):
            continue
        if WRITE.search(part):
            targets = re.split(r'>>?|\|', part)
            if any(_manifest(t) for t in targets[1:]) or (
                    _manifest(targets[0]) and WRITE.search(targets[0])):
                return INSTALL_REASON
        if re.search(r'\bgit\s+-C\s+.+?\s+pull\b', part, re.I):
            return INSTALL_REASON
        transfer = TRANSFER.search(part)
        if transfer:
            # A copy out to a staging directory is not an installation.
            operands = re.findall(r'"[^"]*"|\x27[^\x27]*\x27|[^\s]+', part[transfer.end():].split('|')[0])
            paths = [p for p in operands if not p.startswith('-')]
            dest = re.search(r'-Destination\s+("[^"]*"|\x27[^\x27]*\x27|\S+)', part, re.I)
            target = dest[1] if dest else (paths[-1] if paths else '')
            if ACTIVE.search(target.rstrip(')')):
                return INSTALL_REASON
    return None


def decide(payload):
    """Return (block_reason, None) for both hosts."""
    if not isinstance(payload, dict):
        return 'Invalid hook input', None
    if payload.get('hook_event_name') != 'PreToolUse':
        return None, None
    tool = payload.get('tool_name')
    edits = ('Write', 'Edit', 'MultiEdit', 'NotebookEdit')
    if tool not in edits + ('Bash', 'PowerShell', 'apply_patch'):
        return None, None
    args = payload.get('tool_input')
    if not isinstance(args, dict):
        return 'Missing tool arguments', None
    if tool == 'apply_patch':
        return _patch_decision(args)
    if tool in edits:
        path = str(args.get('file_path') or args.get('notebook_path') or args.get('path') or '')
        path = posixpath.normpath(path.replace('\\', '/'))
        if OWNER_CODE.search(path):
            return GATE_REASON, None
        return (INSTALL_REASON if _manifest(path) else None), None
    command = args.get('command') or args.get('shell_command') or args.get('cmd')
    if isinstance(command, list):
        command = ' '.join(map(str, command))
    if not isinstance(command, str) or not command:
        return 'Missing shell command', None
    return _shell_reason(command), None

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
