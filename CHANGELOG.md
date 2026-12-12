# Changelog

Notable changes to the plugins in this repo. Versions are plan-review's; each is a GitHub release tagged `plan-review--v<version>`.

## plan-review

### Unreleased

- **Settled-decisions check and `Decisions` viewer tab** ([#91](https://github.com/Selimmo/claude-workbench/issues/91)). `plan.json` now supports `decisions` (`PlanDecision` with `topic`, `decision`, `choice`, and non-empty `targets`). `plan-review validate` checks `decisions.md` next to `plan.json` (excluding `## Out of scope`) and fails if any settled decision is missing from `plan.decisions`; the test and code reviewers also verify `decisions.md` coverage. The viewer adds a `Decisions` tab right after `Acceptance criteria` (hidden when empty) grouped by topic with clickable target links.

### 0.9.0

- **Antigravity CLI (`agy`) support** ([#107](https://github.com/Selimmo/claude-workbench/issues/107)). `plan-review install agy` writes the `/plan-review-ship` skill and five agents (`plan-review-<role>`) to `~/.gemini/config/`, and `plan-review upgrade` updates them alongside Codex and opencode. Subagents run via `agy -p` with `--agent`, `--model`, and `--effort` (`low`, `medium`, `high`, `xhigh`, `max`), and wait for the viewer with `plan-review wait`.

### 0.8.1

- Typing fast in a grill answer box no longer loses letters when saved answers reload while you type ([#87](https://github.com/Selimmo/claude-workbench/issues/87)).

### 0.8.0

- **Flowcharts with decisions** ([#98](https://github.com/Selimmo/claude-workbench/issues/98)). A flowchart step can have a `kind` (`start`, `end`, `action` or `decision`) and a line can be marked `main: true`. The viewer draws start and end as pills, actions as rounded rectangles and decisions as diamonds, puts each line's text in a small tag, draws the main path thicker and blue, and shows status as a coloured outline with a light tint, in light and dark themes. Only flowcharts get the new look; a step with no `kind` is an action, so old plans still open. `plan-review validate` now fails (exit 1) when a decision has fewer than two lines leaving it or a line with no label, and the architect is told to use decisions, label their lines and mark the main path. The example plans use the new kinds.
- **Readable comment titles.** The new-comment box and saved comment cards show the element's name (`Choosing the hint level › hints_given < max_hints?`) with the raw id in small grey text underneath; the side panel lists show the name, with the id on hover.
- The class popup's × no longer shows a focus ring after a mouse click; it still does for the keyboard.
- Tests that catch the three changes a mutation run found unnoticed in the viewer's backtick splitting (`codeSpans`).

### 0.7.1

- **Mutation testing for the viewer** ([#100](https://github.com/Selimmo/claude-workbench/issues/100)), for working on plan-review itself. StrykerJS now covers the viewer's TypeScript, on only the web source files a branch touched (`scripts/mutate-web.sh`); this repo's `mutation` command runs mutmut and then Stryker. Nothing changes for projects that use plan-review.
- **Settings are found from any folder in the project** ([#99](https://github.com/Selimmo/claude-workbench/issues/99)). Every command now reads `.plan-review/` from the project root, the nearest folder upwards that has it (not above the git root), so running one from a subfolder no longer falls back to the built-in defaults. `plan-review config` names the folder it read as `project`, and the implementer and reviewers are told to run plan-review from the project root.

### 0.7.0

- **A clearer class popup** ([#65](https://github.com/Selimmo/claude-workbench/issues/65)). The class name is bold and coloured by its status, with its parents in small grey text. Members sit in a green (new), orange (changed) and red (removed) box, fields before methods, each as a bold name with its description below; fields show their type, methods open to their full signature, removed names are crossed out and unchanged members fold behind **Show N unchanged**. **Comment** becomes a speech-bubble icon on hover or Tab. The popup, thread card and new-comment box share one set of sizes, and a tall one scrolls its body under a fixed top line.
- Text in `backticks` shows as a code chip everywhere written text appears in the viewer (not in diagram labels); the architect, grill explorer and orchestrator are told to put code and file paths in backticks.
- `plan-review validate` now refuses a class or member `note` over 300 characters, and the architect is told to write notes in plain words (older plans with longer notes still open in the viewer).

### 0.6.0

- **One config file at two levels** ([#66](https://github.com/Selimmo/claude-workbench/issues/66)). `config.json` now lives in your own folder (`~/.plan-review/`, or `%APPDATA%\plan-review\` on Windows) as well as in the project's `.plan-review/`, merged setting by setting: the project over yours over the built-in defaults. `plan-review prefs grill` saves to your file (or to the project's with `--project`). `plan-review config --harness <tool>` checks the settings and shows which file each came from, and `/ship` runs it first.
- **Per-tool workflow, models and effort.** A `harness` section per tool sets the `workflow` (agent names in order; a list inside it runs at the same time, with its findings fixed in one combined round) and each agent's `model` and `effort` in that tool's own words. Claude Code keeps today's models; Codex and opencode follow your session unless you set them. A model that is refused when an agent starts falls back to the session's, with one line. New settings: `tdd` (on by default), `mutation`, `agents` (custom reviewers).
- **Optional mutation testing, off by default.** Set `mutation` to `"agent"` and the test reviewer breaks changed lines by hand on a throwaway copy of your project; set it to your own tool's command (e.g. `uv run mutmut run`) and it runs that on the copy instead. Either way it reports the breaks no test caught. Unset, the test reviewer only reads the tests, as before.
- **A grill explorer.** Grilling is done by a new agent, a fresh one each round, whose instructions are Matt Pocock's `grilling` skill copied word for word (MIT notice included), followed by our own section on how a round is delivered. Everything is kept in `grill.json`; the chat grill gets `plan-review grill answer`, `confirm` and `reopen`. It works the same in all three tools and no longer needs the `grilling` skill installed.
- **Your old page-or-chat choice moves.** `preferences.json` is gone: the first `plan-review config` copies its choice into the project's `.plan-review/config.json` and deletes the file (an old `.claude/work/preferences.json` is only copied). plan-review writes `.plan-review/.gitignore` (`config.json` and itself) whenever it writes or finds that file, so the project's `config.json` is never committed and `/ship`'s clean-start check isn't tripped. A project that already commits its `config.json` keeps tracking it; then the move shows as a change for you to commit (`git rm --cached .plan-review/config.json` stops sharing it).
- **Change to watch for: your own agent files.** Your own `implementer`, `test-reviewer` or `code-reviewer` file is now used only when the config lists the role in `replace`. Before, a project's `.claude/agents/code-reviewer.md` replaced plan-review's by itself; now add `"harness": {"claude-code": {"replace": ["code-reviewer"]}}` to `config.json` (a file in your own folder, e.g. `~/.claude/agents/code-reviewer.md`, works the same way). Without it plan-review's own runs, and `/ship` says so in one line. A project's own `architect` file is no longer used at all.
- plan-review now installs five agents (the grill explorer is new) for Codex and opencode, and the release proofs check it.

### 0.5.0

- plan-review runs in opencode ([#89](https://github.com/Selimmo/claude-workbench/issues/89)). `plan-review install opencode` writes the `/plan-review-ship` command and four agents into `~/.config/opencode` (or `$XDG_CONFIG_HOME/opencode`); the agent waits for you in slices of 100 seconds, because opencode stops a shell command after 2 minutes.
- `plan-review upgrade` now refreshes every tool installed from the wheel (Codex and opencode). A uv copy counts for a tool only when that tool's own files are in place, so one with no Codex files is no longer taken for Codex: `upgrade` then says it can't tell and prints the commands, including `plan-review install codex`.

### 0.4.0

- plan-review's code is reorganised into one folder per part ([#69](https://github.com/Selimmo/claude-workbench/issues/69)), so a new tool touches only its own files. Apart from the changes below, every command, page and message works as before.
- Approving takes the drafts lock while it checks and writes, as sending a review does, so an approval and a review sent at the same moment can't both succeed.
- `serve --detach` no longer picks a port and lets it go: the viewer binds its own port and records it in `viewer.json`, and the command waits for that record.
- A review can't be sent once the plan is approved: the viewer answers 409 and keeps your drafts.
- A review no longer withdraws an approval. If an approval and a review are both waiting, the agent gets them in the order they came.

### 0.3.0

- plan-review runs in OpenAI Codex. `plan-review install codex` writes the `$ship` skill and four agents into your home folders; `plan-review upgrade` installs the newest release wheel and writes them again. Each release now also carries a wheel.
- Your actions are kept in a per-run log (`events.json`). `plan-review wait <id>` hands them to the agent one at a time, again until the agent sets a status, so nothing is lost or repeated. `serve --detach` and `stop` run the viewer as its own process, which stops itself 2 hours after its page closes.
- **Resolve now needs the agent to have the last word in the thread** (Claude Code too): the button appears only after the agent replied, the server answers 409 otherwise, and a follow-up from you reopens a resolved thread. Approval is refused while a thread still waits for an answer.
- The viewer page reconnects when the viewer restarts and reads what it missed. A review submitted while an approval is waiting withdraws the approval.

### 0.2.0

- plan-review no longer depends on Claude Code inside. Settings are now `.plan-review/config.json`, runs live in `.plan-review/work/<id>/`, and your recorded grill mode in `.plan-review/work/preferences.json`. If the new file is missing, the old `.claude/pipeline.json` and `.claude/work/preferences.json` are still read, with one line on stderr saying how to move them; nothing is ever written or moved. Runs already in `.claude/work/` stay where they are and are not opened: finish a run before upgrading, or move its folder by hand. `examples/pipeline.json` is now `examples/config.json`.
- Replies are signed `agent` instead of `claude`, help texts and the page say "the agent", and the page shows **Agent** for old and new replies alike (saved files are not rewritten).
- Everything that belongs to one CLI moved into a Claude Code adapter: the upgrade steps, the generated files, and how `/ship` waits and starts the viewer. `plan-review upgrade` finds the adapter from the plugin's own folder; if it cannot tell, or the CLI is missing, it prints what to run and changes nothing.
- The `/ship` workflow and the four agents are written once in `workflow/`; `skills/ship/SKILL.md` and `agents/*.md` are generated from them (`uv run python -m plan_review.generate`), and `check.sh` fails on a stale copy.
- **If you copied the agents into your project's `.claude/agents/`, copy them again after upgrading**: the old copies write the plan to `.claude/work/<id>/`, where `/ship` no longer looks.

### 0.1.12 (2026-11-07)

- The Classes tab is smaller and clearer. Each class says which side it is on (`side`: `front` or `back`), and the tab draws one side at a time with a **Front end** / **Back end** switch (no switch when the plan has one side). A box lists only member names (properties first, methods as `name()`) with a small colour mark on new, changed and removed ones, and its title shows what it extends or implements (`Car: AutoMobile, Insurable`, from a new `bases` list) instead of inherits/implements arrows. New and changed classes are drawn in full, unchanged classes linked to them faded, and plain functions live in a `module` box. Clicking a box opens a popup beside it with the full signatures, what the plan changes and Comment buttons (so commenting on a class takes two clicks). Members get `name`, `kind` (`property` or `method`) and an optional `note`; classes get `side`, `bases`, an optional `note` and the kind `component`. The architecture diagram uses smaller gaps and wrapped edge labels, so arrows stay short. Old plans still open and are drawn as before; only `plan-review validate` now requires the new shape (a new `shape_problems` check), and the architect agent writes it ([#60](https://github.com/Selimmo/claude-workbench/issues/60)).

### 0.1.11 (2026-11-06)

- The page grill has simpler answer controls. Each question is a set of radio buttons, the choices plus **Other**, with one text box under the picked option (optional for a choice, required for Other). The separate own-answer and ask-back boxes are gone: an Other goes into the question's thread, and Claude settles it with a decision or replies (after 3 replies it must settle it; `plan-review grill pending` marks that `must_settle`). The last step is **Yes** or **No**. The page gets answered rows with a tick, a heading per round, a collapsible decisions list grouped by topic (replaced ones behind 'Show replaced'), and Claude's banner stays at the top. `/ship` keeps each decision to one line. `own` and `ask` answers are no longer accepted, but a `grill.json` from 0.1.9 or later still loads. A `grill_drafts.json` left over from an earlier version with `own` or `ask` drafts shows as a broken file: delete it (it only holds unsent answers). A draft left on a question Claude closes is dropped, so it can no longer block Submit, and the broken-file alert and Claude's banner share one solid sticky header on the grill and plan pages ([#56](https://github.com/Selimmo/claude-workbench/issues/56)).

### 0.1.10 (2026-11-05)

- A broken run file is named in its error. A bad `grill.json` or `plan.json` now reads `.claude/work/53/grill.json: Invalid JSON: ...` in the terminal and on the page, like `preferences.json` already did. The same goes for `comments.json`, `drafts.json`, `grill_drafts.json`, `status.json`, `last_event.json` and `approved.json`, which used to crash with a long technical error: a command prints the named lines and exits 1, and the viewer keeps the plan or the questions on screen under a red banner naming the broken file. plan-review only reports a broken file and never overwrites it, except `status.json` (only the status line): when Claude sets a new status over a broken one, it is renamed to `status.json.broken` first ([#55](https://github.com/Selimmo/claude-workbench/issues/55)).

### 0.1.9 (2026-11-05)

- `/plan-review:ship --grill` can ask its questions on a page of its own: with `--grill=page` (or `grill` in `.claude/pipeline.json`, or a recorded preference set with `plan-review prefs grill page|chat`, or the answer to a one-time question) the grilling rounds move from the chat to `/grill` in the viewer. Pick a choice, write your own answer or ask back, submit the round at once, watch the decisions beside it, then confirm; `plan-review grill post|pending|decisions|schema` carry Claude's side. The chat grill is unchanged and stays the fallback ([#53](https://github.com/Selimmo/claude-workbench/issues/53)).

### 0.1.8 (2026-11-05)

- `/plan-review:ship` takes any tracker issue or a plain prompt: a GitHub issue number or link, a Jira or Linear link or a bare key (read through the tracker's connector), or any other text as a prompt. It reads the input once into `.claude/work/<id>/issue.md`, and the agents read that file instead of calling `gh`. Runs are keyed by a text id (`42`, `PROJ-123`, `add-dark-mode-2026-11-05`) in every command; `plan-review init --prompt <name>` creates a dated run folder. A prompt run's plan carries `acceptance_criteria`, shown on their own first tab where each one can be commented on. `plan-review branch` records the branch in `plan.json`, and the viewer shows it the next time it opens. `/ship` no longer comments on or closes anything in a tracker, and the commit references the issue without a closing keyword (unless the project's CLAUDE.md says otherwise). Plans with `issue.number` still load. Only the GitHub and prompt inputs are proven end to end. **If you copied the agents into `.claude/agents/`, copy them again**: the 0.1.7 copies still call `gh` ([#47](https://github.com/Selimmo/claude-workbench/issues/47), supersedes [#40](https://github.com/Selimmo/claude-workbench/issues/40)).

### 0.1.7 (2026-11-04)

- Windows (with Git for Windows) is supported: files are locked with the `filelock` package, a write retries while another process has the file open, and CI runs the backend tests on Windows. `plan-review upgrade` also works with an npm-installed Claude Code on Windows. The minimum Python is now 3.15 and the minimum uv 0.13.0 ([#39](https://github.com/Selimmo/claude-workbench/issues/39)).

### 0.1.6 (2026-11-04)

- Fix: an approval or review sent before Claude's Monitor connected was lost. The last event is now kept in `last_event.json`; the viewer shows a full-width banner that waits for Claude, turns red after 120 s without a response, and offers **Resend** (`GET /api/last-event`, `POST /api/resend`). `/ship` sets a status on approval, ignores a review it already handles, and checks `approved.json` when it re-arms the Monitor ([#45](https://github.com/Selimmo/claude-workbench/issues/45)).

### 0.1.5 (2026-11-03)

- Docs: the README leads with the viewer, has a demo and a security note; maintainer docs moved to [CONTRIBUTING.md](CONTRIBUTING.md) and [RELEASING.md](RELEASING.md) ([#43](https://github.com/Selimmo/claude-workbench/issues/43)).

### 0.1.4 (2026-11-03)

No changes to the plugin. Released to prove `plan-review upgrade` against a public release ([#34](https://github.com/Selimmo/claude-workbench/issues/34)).

### 0.1.3 (2026-11-03)

No changes to the plugin. The first public release: `claude plugin install plan-review --marketplace Selimmo/claude-workbench` works from here on.

### 0.1.2 (2026-11-03)

No changes to the plugin. A private test release, to prove upgrades.

### 0.1.1 (2026-11-03)

The first release, a private test release.

- **Viewer**: `plan-review serve <issue>` opens an issue's `plan.json` as tabs of diagrams and tables: Classes, Architecture, Flows (sequence diagrams and flowcharts), Files, Tests and Risks. Full-page pan and zoom, and an Auto, Light or Dark theme.
- **Review**: click any element to comment. Comments and replies are drafts until you submit the review; Claude answers in the thread or revises the plan, and the page updates live. Approve when every thread is resolved.
- **Pipeline**: `/plan-review:ship <issue>` runs the architect, the viewer review, then the implementer with strict TDD, checked by a test reviewer and a code reviewer. Optional `--grill` to settle decisions first. Project agents in `.claude/agents/` override the plugin's.
- **CLI**: `init`, `serve`, `schema`, `validate`, `threads`, `reply`, `status`, `config`, `branch`, `verdict`, `tree-hash` and `upgrade`.
- **Settings**: `.claude/pipeline.json` for checks, review rules, the branch pattern, how the viewer opens and the review round limit.
- **Install**: one command from a GitHub release zip; upgrade with `plan-review upgrade` or marketplace auto-update.
