import type { Register } from 'claude-code'

type Risk = 'Safe' | 'Careful' | 'Risky'
type Note = { risk: Risk; say: string; touches: string[]; danger?: string }

const RANK: Record<Risk, number> = { Safe: 0, Careful: 1, Risky: 2 }
const COLOR: Record<Risk, string> = { Safe: 'green', Careful: 'yellow', Risky: 'red' }
const KEY = 'enabled'

const short = (s: string, n = 60) => (s.length > n ? s.slice(0, n - 1) + '…' : s)
const NOUNDO = 'Undo: usually not, unless you have a backup.'

// ---------- shell commands ----------
const URL_RE = /https?:\/\/[^\s'"]+/g
const isFlag = (t: string) => /^(-|\/[a-z]$)/i.test(t)
const unq = (t: string) => t.replace(/^['"]|['"]$/g, '')

function targets(args: string[]): string[] {
  return args.map(unq).filter(t => t && !isFlag(t) && !/^[|&;<>]/.test(t) && !/^\d+$/.test(t))
}

function explainSegment(raw: string): Note {
  let s = raw.trim()
  s = s.replace(/^(\w+=\S+\s+)+/, '').replace(/^(time|nohup|command|call)\s+/i, '')
  const toks = s.split(/\s+/)
  let w = (toks[0] ?? '').toLowerCase().replace(/\.exe$/, '').replace(/^.*[\\/]/, '')
  let args = toks.slice(1)
  const urls = s.match(URL_RE) ?? []
  const files = targets(args)
  const lower = s.toLowerCase()
  const redirect = />{1,2}\s*[^&\s]/.test(s.replace(/\d>&\d|2>\s*(\/dev\/null|nul)/gi, ''))
  const note = (risk: Risk, say: string, touches = files, danger?: string): Note => ({
    risk, say, touches: touches.slice(0, 4), danger,
  })

  if (w === 'sudo' || w === 'runas') {
    const inner = explainSegment(args.join(' '))
    return { ...inner, risk: 'Risky', say: 'Runs this as the all-powerful boss of the computer: ' + inner.say,
      danger: 'With boss powers it can change or break anything on the computer. ' + (inner.danger ?? NOUNDO) }
  }
  // --- deleting
  if (/^(rm|del|erase|rmdir|rd|remove-item|ri|unlink|shred)$/.test(w))
    return note('Risky', 'Throws files or folders away.', files,
      'Things can be gone for good (they often skip the Recycle Bin). ' + NOUNDO)
  if (w === 'find' && /-delete|-exec\s+rm/.test(lower))
    return note('Risky', 'Hunts for files and throws them away.', files, 'It may delete more than you expect. ' + NOUNDO)
  // --- git
  if (w === 'git') {
    const sub = (args.find(a => !a.startsWith('-')) ?? '').toLowerCase()
    if (/push/.test(sub) && /--force|-f\b/.test(lower))
      return note('Risky', 'Forces your saved work up to the internet, replacing what is there.', ['the remote repository'],
        'It can erase other people\'s work online. Undo: hard, only if someone kept a copy.')
    if (sub === 'push') return note('Risky', 'Sends your saved work up to the internet (like GitHub).', ['the remote repository'],
        'Other people may see it and copies can stay online. Undo: you can add fixes, but cannot fully take it back.')
    if (sub === 'reset' && /--hard/.test(lower)) return note('Risky', 'Wipes out your unsaved changes and goes back in time.', ['your project files'], 'Unsaved work is lost. ' + NOUNDO)
    if (sub === 'clean') return note('Risky', 'Deletes files git does not know about.', ['your project folder'], 'Those files are gone for good. ' + NOUNDO)
    if (sub === 'checkout' && / -- |\s\.$/.test(lower) || sub === 'restore') return note('Risky', 'Throws away your changes to some files.', files, 'Your edits are lost. ' + NOUNDO)
    if (sub === 'branch' && /\s-D\b/.test(s)) return note('Risky', 'Deletes a branch (a side copy of your work).', files, 'Work only on that branch can be lost. Undo: sometimes, if you know its ID.')
    if (/^(status|log|diff|show|branch|remote|blame|ls-files|rev-parse|describe|config|stash\s+list|tag)$/.test(sub) || sub === '')
      return note('Safe', 'Looks at the history and state of your project.', ['your project folder'])
    if (/^(clone|pull|fetch)$/.test(sub)) return note('Careful', 'Brings code down from the internet into your project folder.', urls.length ? urls : ['your project folder'])
    return note('Careful', 'Saves or changes the history of your project.', ['your project folder'])
  }
  // --- installing software
  if (/^(npm|pnpm|yarn|bun)$/.test(w) && /^(i|install|add|ci|update|upgrade|remove|uninstall|rm|link|publish)$/.test(args[0] ?? ''))
    return note('Risky', (args[0] === 'publish' ? 'Posts your project on the internet for anyone to download.' : 'Downloads and adds other people\'s code to your project.'),
      ['your project\'s node_modules folder', 'the npm website'], 'New code can have bugs or bad surprises. Undo: usually yes by uninstalling, but leftovers can stay.')
  if (/^(pip|pip3|pipx|apt|apt-get|brew|winget|choco|scoop|dnf|yum|gem|conda)$/.test(w) && /(install|uninstall|upgrade|remove|add)/.test(lower))
    return note('Risky', 'Downloads and installs software on your computer.', files.length ? files : ['your computer'],
      'It changes your computer and unknown software can be unsafe. Undo: usually yes by uninstalling, but leftovers can stay.')
  if (/^python3?$|^py$/.test(w) && /-m\s+pip\s+(install|uninstall)/.test(lower))
    return note('Risky', 'Downloads and installs software on your computer.', ['your computer'], 'Unknown software can be unsafe. Undo: usually yes by uninstalling.')
  if (/^(cargo|go|dotnet)$/.test(w) && /(install|add)/.test(lower))
    return note('Risky', 'Downloads and installs software on your computer.', ['your computer'], 'Unknown software can be unsafe. Undo: usually yes by uninstalling.')
  if (w === 'npx' || w === 'pnpx' || w === 'bunx' || w === 'uvx')
    return note('Risky', 'Downloads a program from the internet and runs it right away.', ['the internet', 'your computer'], 'You run code you have not looked at. Undo: depends on what it does; the program itself can be removed.')
  // --- internet
  if (/^(curl|wget|iwr|irm|invoke-webrequest|invoke-restmethod|http|https)$/.test(w)) {
    const sends = /(\s-d\b|--data|\s-F\b|--form|\s-T\b|--upload|-X\s*(POST|PUT|PATCH|DELETE)|-Method\s+(Post|Put|Patch|Delete)|-Body\b)/i.test(s)
    const saves = /(\s-o\b|\s-O\b|--output|-OutFile|\s-o\s)/i.test(s) || redirect
    if (sends) return note('Risky', 'Sends information from your computer to a website.', urls.length ? urls : ['a website'], 'Whatever is sent leaves your computer and may be kept. Undo: no, you cannot pull it back.')
    if (saves) return note('Careful', 'Downloads a file from a website and saves it on your computer.', [...urls, ...files.filter(f => !urls.includes(f))])
    return note('Safe', 'Peeks at a web page and brings back what it says.', urls.length ? urls : ['a website'])
  }
  if (/^(scp|rsync|ftp|sftp|ssh|nc|ncat|telnet)$/.test(w))
    return note('Risky', 'Connects to another computer and moves information to or from it.', files.length ? files : ['another computer'], 'Files can be changed or copied away from your computer. Undo: not always.')
  if (/^(chmod|chown|icacls|takeown|attrib)$/.test(w)) return note('Risky', 'Changes who is allowed to use files.', files, 'You could lock yourself out or open files to others. Undo: yes if you remember the old settings.')
  if (/^(reg|setx|netsh|sc|bcdedit|format|diskpart|shutdown|restart-computer|stop-computer|set-executionpolicy|new-service)$/.test(w))
    return note('Risky', 'Changes deep settings of your computer.', ['your computer\'s settings'], 'It can make things stop working or start up wrongly. Undo: sometimes, if you remember the old settings.')
  if (/^(kill|killall|pkill|taskkill|stop-process)$/.test(w)) return note('Risky', 'Forces a running program to stop.', files.length ? files : ['a running program'], 'Anything unsaved in it is lost. Undo: you can start it again, but lost work stays lost.')
  if (/^(mv|move|ren|rename|move-item|cp|copy|xcopy|robocopy|copy-item)$/.test(w)) {
    const force = /(\s-f\b|-force|\s\/y\b|\/mir|--force)/i.test(s)
    if (force || /^robocopy$/.test(w) && /\/(mir|purge)/i.test(s))
      return note('Risky', 'Moves or copies files and replaces ones with the same name.', files, 'Your existing files can be written over. ' + NOUNDO)
    return note('Careful', /^(mv|move|ren|rename|move-item)$/.test(w) ? 'Moves or renames files.' : 'Makes copies of files.', files)
  }
  if (/^(mkdir|md|new-item|touch|ni)$/.test(w)) return note('Careful', 'Makes a new folder or empty file.', files)
  if (/^(set-content|add-content|out-file|tee|sc)$/.test(w) || (w === 'sed' && /\s-i/.test(s)))
    return note('Careful', 'Writes words into a file.', files)
  if (/^(unzip|tar|expand-archive|7z|compress-archive|zip)$/.test(w)) return note('Careful', 'Packs or unpacks a bundle of files.', files)
  // --- read-only
  if (/^(ls|dir|get-childitem|gci|cat|type|get-content|gc|head|tail|more|less|wc|file|stat|tree|pwd|cd|chdir|set-location|push-location|pop-location|echo|write-output|write-host|printf|date|whoami|hostname|which|where|get-command|grep|rg|egrep|select-string|sls|findstr|sort|uniq|cut|diff|fc|du|df|ps|get-process|env|printenv|get-location|test-path|get-item|resolve-path|basename|dirname|realpath|true|false|sleep|start-sleep|ver|systeminfo|tasklist|get-date|measure-object|select-object|where-object|format-table|ft|fl|jq|ping|nslookup|ipconfig|get-service|get-help|man|help)$/.test(w) ||
      (w === 'find' ) || /^(node|python3?|py|npm|pnpm|yarn|git|java|go|cargo|dotnet|tsc|deno|bun|pip3?)$/.test(w) && /^(-v|--version|version)$/.test(args[0] ?? ''))
  {
    const say =
      /^(cat|type|get-content|gc|head|tail|more|less)$/.test(w) ? 'Reads what is written in a file.' :
      /^(ls|dir|get-childitem|gci|tree)$/.test(w) ? 'Lists what is inside a folder.' :
      /^(grep|rg|egrep|select-string|sls|findstr)$/.test(w) ? 'Searches through files for certain words.' :
      /^(find)$/.test(w) ? 'Hunts around for files by name.' :
      /^(cd|chdir|set-location|push-location|pop-location)$/.test(w) ? 'Steps into a different folder.' :
      /^(echo|write-output|write-host|printf)$/.test(w) ? 'Prints some words on the screen.' :
      /^(ping|nslookup)$/.test(w) ? 'Knocks on another computer to see if it answers.' :
      /^(ps|get-process|tasklist)$/.test(w) ? 'Shows which programs are running.' :
      'Looks at something on your computer without changing it.'
    if (redirect) return note('Careful', 'Prints some words and saves them into a file (replacing it if it already exists).', files)
    return note('Safe', say, files.length ? files : ['nothing but your screen'])
  }
  // --- running code / builds / unknown
  if (/^(node|python3?|py|deno|bun|ruby|php|perl|powershell|pwsh|bash|sh|cmd)$/.test(w))
    return note('Careful', 'Runs a little program on your computer. What it does depends on the program.', files.slice(0, 2).length ? files : ['your computer'])
  if (/^(npm|pnpm|yarn|make|cargo|go|dotnet|tsc|vite|webpack|pytest|jest|vitest|gradle|mvn)$/.test(w))
    return note('Careful', 'Builds or tests your project; it may create some new files.', ['your project folder'])
  if (redirect) return note('Careful', 'Runs a program and saves what it says into a file.', files)
  return note('Careful', `Runs a program called "${w}". Not sure what it does, so be careful.`, files.length ? files : ['your computer'])
}

function explainShell(cmd: string): Note {
  const segs = cmd.split(/\s*(?:&&|\|\||;|\||\r?\n)\s*/).map(x => x.trim()).filter(Boolean)
  if (/\|\s*(sh|bash|zsh|iex|invoke-expression|powershell|pwsh)\b/i.test(cmd) && /(curl|wget|iwr|irm|invoke-webrequest)/i.test(cmd))
    return { risk: 'Risky', say: 'Downloads a program from the internet and runs it right away.', touches: (cmd.match(URL_RE) ?? ['a website']).slice(0, 3),
      danger: 'You run code you have not looked at, and it could do anything. Undo: no, not once it has run.' }
  if (segs.length === 0) return { risk: 'Careful', say: 'Runs an empty command.', touches: [] }
  const notes = segs.map(explainSegment)
  const risk = notes.reduce<Risk>((a, n) => (RANK[n.risk] > RANK[a] ? n.risk : a), 'Safe')
  const shown = notes.slice(0, 3).map(n => n.say.replace(/\.$/, ''))
  let say = shown.length === 1 ? shown[0] + '.' : shown.map((x, i) => (i ? 'then ' + x.charAt(0).toLowerCase() + x.slice(1) : x)).join(', ') + '.'
  if (notes.length > 3) say += ` (plus ${notes.length - 3} more steps)`
  const touches = [...new Set(notes.flatMap(n => n.touches))].slice(0, 4)
  const danger = notes.find(n => n.risk === 'Risky')?.danger
  return { risk, say, touches, danger }
}

// ---------- tools ----------
function explainTool(tool: string, input: Record<string, any>, exists: boolean): Note {
  const file = String(input.file_path ?? input.path ?? input.notebook_path ?? '')
  switch (tool) {
    case 'Bash':
    case 'PowerShell':
      return explainShell(String(input.command ?? ''))
    case 'Read':
      return { risk: 'Safe', say: 'Opens a file just to read it.', touches: [file || 'a file'] }
    case 'Glob':
    case 'Grep':
      return { risk: 'Safe', say: tool === 'Glob' ? 'Looks for files with matching names.' : 'Searches inside files for certain words.', touches: [String(input.path ?? 'your project folder')] }
    case 'WebFetch':
      return { risk: 'Safe', say: 'Visits a web page and reads what it says.', touches: [String(input.url ?? 'a website')] }
    case 'WebSearch':
      return { risk: 'Safe', say: 'Asks a search website a question.', touches: [`the web (searching: "${short(String(input.query ?? ''), 40)}")`] }
    case 'Edit':
    case 'MultiEdit':
    case 'NotebookEdit':
      return { risk: 'Careful', say: 'Changes some of the words inside a file that already exists.', touches: [file || 'a file'] }
    case 'Write': {
      return exists
        ? { risk: 'Risky', say: 'Wipes out a file and writes brand new words in its place.', touches: [file],
            danger: 'Everything that was in the file is replaced. Undo: not unless you have a backup or it is saved in git.' }
        : { risk: 'Careful', say: 'Makes a brand new file with words in it.', touches: [file || 'a new file'] }
    }
    case 'Agent':
    case 'Task':
      return { risk: 'Careful', say: 'Hands a job to a helper robot, which may then do more things (you may be asked about those too).', touches: ['whatever the helper needs'] }
  }
  if (tool.startsWith('mcp__')) {
    const [, server, name] = tool.split('__')
    return { risk: 'Careful', say: `Uses an outside helper tool (${name ?? tool}) from "${server}", which may look at or change things in other apps or websites.`, touches: [`the "${server}" service`] }
  }
  return { risk: 'Careful', say: `Uses a tool called "${tool}". Not sure what it does, so be careful.`, touches: [file || 'your computer'] }
}

export const register: Register = on => {
  on('session.start', async ($, e, next) => {
    await $.command.register({ name: 'explain-commands', description: 'Turn plain-English explanations on permission prompts on or off' })
    return next(e)
  })

  on('command.run', { command: 'explain-commands' }, async $ => {
    const was = (await $.store.get(KEY)) !== false
    await $.store.set(KEY, !was)
    return { text: !was
      ? 'explain-commands is ON: every permission prompt now gets a plain-English line with a risk colour.'
      : 'explain-commands is OFF: permission prompts are back to normal.' }
  })

  on('ui.render', { component: 'Ask' }, async ($, e, next) => {
    const inner = await next(e)
    if ((await $.store.get(KEY)) === false) return inner
    const { Box, Text } = $.ui.resolve(e)
    const input = (e.input ?? {}) as Record<string, any>
    let exists = false
    if (e.tool === 'Write') {
      try { await $.fs.stat(String(input.file_path ?? '')); exists = true } catch { exists = false }
    }
    let n: Note
    try {
      n = explainTool(e.tool, input, exists)
    } catch {
      return inner
    }
    const color = COLOR[n.risk]
    return (
      <Box flexDirection="column">
        <Text>
          <Text color={color} weight="bold">[{n.risk.toUpperCase()}]</Text>
          <Text> {n.say}</Text>
        </Text>
        <Text dimColor>Touches: {n.touches.length ? n.touches.map(t => short(t, 70)).join(' · ') : 'nothing else'}</Text>
        {n.risk === 'Risky' && n.danger ? <Text color={color}>What could go wrong: {n.danger}</Text> : null}
        {inner}
      </Box>
    )
  })
}
