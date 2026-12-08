<p align="center"><img src="assets/logo.png" width="88" alt="ui-states logo"></p>
<h1 align="center">ui-states</h1>
<p align="center">Audits a screen for loading, empty, error, partial, offline and long-content states, and writes the missing ones.</p>
<p align="center"><a href="https://github.com/mrigankad/ui-states/releases"><img src="https://img.shields.io/github/v/release/mrigankad/ui-states?color=111111&label=release" alt="release"></a> <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-111111" alt="MIT"></a> <img src="https://img.shields.io/badge/python-3.8%2B-111111?logo=python&logoColor=white" alt="python"> <img src="https://img.shields.io/badge/Claude%20Code-skill-111111?logo=anthropic&logoColor=white" alt="Claude Code skill"></p>
<p align="center"><img src="assets/hero.png" alt="ui-states"></p>
## What it does
Audits a screen or component for every state it can be in (loading as a skeleton, empty with a next action, error with recovery, partial, offline, permission denied, long content, many items), then writes the missing states as specs. Runs a checker on a component state inventory JSON that reports missing states per component and any state with no recovery action. Use when someone says "what states does this need", "empty state", "error state", "loading state", "skeleton", "offline state", "permission denied", "states audit", or shows a screen that only has its success view.

## How it works
1. **Scope gate.** Name the screen and its route. List the components on it. For each, choose a kind: `data_view`, `screen`, `form`, `action` or `content` (see `references/inventory-schema.md`). If the scope is unclear (for example, the whole app or one dialog), ask which part to audit before going on.
2. **Inventory with evidence.** For each component, go through its required states. For each one, search the code or the design for the state and write the result in the inventory: `present` with `evidence` (file:line), `missing`, or `na` with a reason. Use `grep` or a search for words such as `isLoading`, `EmptyState`, `onError`, `offline`, `403`. Record the command you ran and its match count in the return.
3. **Run the checker.** `python scripts/check_states.py inventory.json`. Read every FAIL and WARN.
4. **Write the missing states.** For each missing state, write a spec from `references/state-catalogue.md`: trigger, what shows, copy, recovery action, focus behaviour, test. Then implement or hand the spec to the build step. Keep each spec under 10 lines.
5. **Check and fix.** Update the inventory to `present` only for states you wrote with evidence. Re-run the checker. Repeat until there are no FAIL lines and the score is at least 95. Any WARN you keep needs one sentence on why.
6. **Return** the inventory path, the checker output, the list of specs written and the status line.

## Install
```sh
git clone https://github.com/mrigankad/ui-states ~/.claude/skills/ui-states
```
Restart Claude Code, then ask for it by name or run `/ui-states`.

## Check the output
Every run ends with a checker pass. You can also run it yourself, no dependencies:
```sh
python scripts/check_states.py scripts/examples/inventory.bad.json
```

## The rules (14)
| # | Rule |
|---|---|
| 1 | Name the kind before the states |
| 2 | Use the nine states and no others |
| 3 | Loading is a skeleton with the real layout |
| 4 | Empty always has a next action |
| 5 | Error has a recovery and keeps the input |
| 6 | Partial says what is missing |
| 7 | Offline keeps the last data and says so |
| 8 | Permission denied says why and who can fix it |
| 9 | Long content never breaks the layout |
| 10 | Many items need a bound |
| 11 | Not applicable needs a reason |
| 12 | Every state has a test that renders it |
| 13 | A spec is more than markup |
| 14 | Recovery uses the normal control |

Full rules with examples are in [SKILL.md](SKILL.md).

## Repo layout
| Path | What |
|---|---|
| `SKILL.md` | the skill Claude loads |
| `references/inventory-schema.md` | inventory schema |
| `references/state-catalogue.md` | state catalogue |
| `references/worked-example.md` | worked example |
| `scripts/check_states.py` | output checker |

## Part of a set
One of a family of Claude Code skills that ship with a checker and a designed README. See also [humanize](https://github.com/mrigankad/humanize).

## Contributing
See [CONTRIBUTING.md](CONTRIBUTING.md).

## License
[MIT](LICENSE)
