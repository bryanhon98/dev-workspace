# Skills

A skill is a folder of instructions that Claude Code or Codex loads for one kind of job. A copy here is a backup, not an install. [inventory.json](../inventory.json) has the source and review result of each skill, and [installations/](../installations) says what was installed on each device.

## Bryan's own skills

| Skill | What it does |
|---|---|
| [tool-advisor](custom/tool-advisor) | Interviews you about a project, finds suitable skills and tools, proposes a combination and coordinates the work. Starts only when you call it. |
| [workspace-setup](custom/workspace-setup) | Sets up Claude Code or Codex on a device from this repository |
| [skill-install-review](custom/skill-install-review) | Scans and reviews a skill before it is installed or updated |
| [workspace-sync](custom/workspace-sync) | Backs up changes to this repository and keeps its records correct |
| [flight-finder](custom/flight-finder) | Finds the cheapest flight on six sites, with or without luggage (free or paid), also as separate bookings, and confirms the total in MYR at the agency. Never books or pays. |
| [human-writer](custom/human-writer) | Writing rules that make a text sound like Bryan |
| [humanizer](custom/humanizer) | Rewrites AI-sounding text without changing what it says (his edited copy of blader/humanizer) |
| [reel-knowledge-extractor](custom/reel-knowledge-extractor) | Turns saved reels into a reusable library |
| [repo-flow-atlas](custom/repo-flow-atlas) | Explains an existing repository as a function-by-function flow map |

## Downloaded skills

Each has one folder, `external/<author or collection>/<skill>/`. The rules for saved copies are in [docs/INVENTORY.md](../docs/INVENTORY.md#where-saved-copies-live).

| Job | Skills |
|---|---|
| Question a plan or a decision | [grilling](external/matt-pocock/grilling), [grill-me](external/matt-pocock/grill-me), council for [Codex](external/0xnyk/council) and for [Claude](external/0xnyk/council-claude) |
| Find skills | [find-skills](external/vercel-labs/find-skills) |
| Shape software | [codebase-design](external/matt-pocock/codebase-design), [domain-modeling](external/matt-pocock/domain-modeling), [improve-codebase-architecture](external/matt-pocock/improve-codebase-architecture) |
| Plan and build software (Superpowers) | [using-superpowers](external/superpowers/using-superpowers), [brainstorming](external/superpowers/brainstorming), [writing-plans](external/superpowers/writing-plans), [executing-plans](external/superpowers/executing-plans), [subagent-driven-development](external/superpowers/subagent-driven-development), [dispatching-parallel-agents](external/superpowers/dispatching-parallel-agents), [using-git-worktrees](external/superpowers/using-git-worktrees) |
| Test and review software (Superpowers) | [test-driven-development](external/superpowers/test-driven-development), [systematic-debugging](external/superpowers/systematic-debugging), [requesting-code-review](external/superpowers/requesting-code-review), [receiving-code-review](external/superpowers/receiving-code-review), [verification-before-completion](external/superpowers/verification-before-completion), [finishing-a-development-branch](external/superpowers/finishing-a-development-branch) |
| Lead workers on Codex | [astra-foreman](external/dontsleeponai/astra-foreman) |
| Animate web pages | [animation-performance](external/emilkowalski/animation-performance), [gsap-core](external/greensock/gsap-core), [gsap-timeline](external/greensock/gsap-timeline), [gsap-scrolltrigger](external/greensock/gsap-scrolltrigger), [gsap-performance](external/greensock/gsap-performance) |
| Make 3D scenes | [threejs-geometry](external/cloudai-x/threejs-geometry), [threejs-materials](external/cloudai-x/threejs-materials), [threejs-lighting](external/cloudai-x/threejs-lighting), [threejs-animation](external/cloudai-x/threejs-animation), [threejs-interaction](external/cloudai-x/threejs-interaction), [threejs-performance](external/cloudai-x/threejs-performance), [archviz](external/arjun988/archviz) (Blender) |
| Get data from websites | [obscura](external/h4ckf0r0day/obscura) (hidden browser), [api-anything](external/goodnight000/api-anything) (the site's own data requests) |
| Watch a video | [watch](external/bradautomates/watch) |
| Look inside an app | [reverse-engineer-anything](external/morluto/reverse-engineer-anything) |
| Find and remove AI marks in files | [remove-ai-marks](external/guillaumemeyer/remove-ai-marks) |
