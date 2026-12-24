# AgenticSkills

A personal library of [Claude Code](https://code.claude.com/docs) skills and subagents, packaged as installable **plugins** and served from a **plugin marketplace** hosted in this repository.

For authoring conventions (plugin layout, frontmatter rules, semantic line breaks), see [`CLAUDE.md`](./CLAUDE.md).

---

## Plugins

| Plugin           | Skills                                                                                                                    | Agents                                     | Hooks                                      |
| ---------------- | ------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------ | ------------------------------------------ |
| `git`            | `commit`, `pr`                                                                                                            | —                                          | —                                          |
| `debug`          | `bug-discovery`                                                                                                           | —                                          | —                                          |
| `config`         | `dotset`                                                                                                                  | —                                          | —                                          |
| `hf`             | `hf`                                                                                                                      | —                                          | —                                          |
| `langgraph`      | `langgraph-multi-agent-architect`                                                                                         | —                                          | —                                          |
| `research`       | `deep-research`, `external-research`, `literature-review`, `source-comparison`, `eli5`, `tldr`, `paper-draft`, `peer-review`, `paper-code-audit` | `researcher`, `writer`, `verifier`, `reviewer` | —                                          |
| `python-quality` | —                                                                                                                         | —                                          | `PreToolUse`, `PostToolUse`, `Stop`        |
| `nodejs-quality` | —                                                                                                                         | —                                          | `PreToolUse`, `PostToolUse`, `Stop`        |
| `rust-quality` | — | — | `PreToolUse`, `PostToolUse`, `Stop` |
| `chezmoi`        | —                                                                                                                         | —                                          | `PreToolUse`                               |
| `uv`             | —                                                                                                                         | —                                          | `PreToolUse`, `UserPromptExpansion`        |
| `design`         | `find-design`                                                                                                             | —                                          | —                                          |
| `orchestration`  | `delegate`, `setup`, `reply-tldr`                                                                                         | `repo-map`, `call-sites`, `api-docs`       | `SessionStart`, `PreToolUse`, `Stop`       |
| `meta`           | `create-skill`, `create-hook`, `create-agent`, `create-instructions`                                                      | —                                          | —                                          |
| `implement`      | `ticket`, `architecture-design`, `implement`, `drift-check`                                                                   | `test-reviewer`, `code-reviewer`, `architecture-reviewer`, `drift-reviewer` | `PreToolUse`, `SessionStart` |
| `dreaming`       | `dream`, `note`, `retro`                                                                                                  | `dreamer`                                  | `SessionStart`, `UserPromptSubmit`, `PreToolUse` |
| `desktop-dreamer` | `dream`, `note`, `retro`                                                                                         | —                                          | —                                          |
| `writing`        | `copyedit`, `review`, `write`                                                                                             | `copyedit-reviewer`, `document-reviewer`   | —                                          |
| `tidy`           | `tidy`                                                                                                                    | —                                          | —                                          |
| `atuin`          | `history`                                                                                                                 | `shell-history`                            | `PreToolUse`                               |
| `granola`        | `transcript`                                                                                                              | —                                          | —                                          |
| `code-projects`  | `init`, `exclude`, `backup`, `cleanup`, `consolidate`, `import-chat`, `retro`, `chat`                                    | —                                          | mod: `/local-dash`, `/global-dash`         |

### What each one does

- **`code-projects`**: backs up `~/.claude/projects` to a private git repository, in place, with one branch per Mac, and shows what each project cost.
Start with `/code-projects:init <remote url>`, then `/code-projects:exclude` to choose what stays off the remote, then `/code-projects:backup`, which pushes only after a yes.
Transcripts hold everything said in a session, so a push of client projects is a DSGVO and contract question.
`cleanup`, `consolidate` and `import-chat` tidy the directories and bring a single session over from the other Mac, and `retro` runs `dreaming:retro` over changed sessions up to a cap you set.
`/local-dash` and `/global-dash` open a pane with tokens and estimated cost, and `/code-projects:chat` answers questions about the same figures.
Once a week, a `SessionStart` hook reminds you when no backup was pushed or no retrospective ran in the last seven days, and stays silent until you have set up the backup or run a retrospective.
It needs `uv` and `git`, depends on `dreaming`, and is tested by `plugins/code-projects/tests/acceptance.sh`.

- **`git`** — conversation-aware commits that review every diff and split unrelated changes into separate logical commits, plus an end-to-end pull request flow with tests, lint, type-check, explicit review gates, and merge.
Never bypasses hooks, never force-pushes.

- **`debug`** — diagnostic-first debugging.
Gathers environment and run-condition evidence, reads the code and the full terminal output, searches issues and PRs exhaustively, then delivers a ranked hypothesis report and stops for discussion before any fix.

- **`config`** — project dotfile management through the [`dotset`](https://github.com/carelvniekerk/DotSet) CLI: `.gitignore`, `.uvgroups`, `.envrc`, `.cleanup`, `.skyignore`, `.rsync-exclude`.

- **`hf`** — Hugging Face hub assistant: model and dataset profiles, prompt and chat templates, inference providers, licences, linked papers, and search for models suited to agentic or tool-use workloads.
It bundles the official Hugging Face MCP server, see [Hugging Face MCP](#hugging-face-mcp) below.
`orchestration` and `atuin` bundle local stdio servers, and `granola` bundles the hosted Granola server.

- **`langgraph`** — multi-agent architecture selection for LangChain and LangGraph.
Argues for a single agent first, then maps constraints onto subagents, handoffs, skills, router, or a custom workflow, and delivers an architecture decision record with an explicit call and token cost model.

- **`research`** — the full research pipeline: evidence gathering, synthesis, citation anchoring, and critique.
Ships four subagents (`researcher` → `writer` → `verifier` → `reviewer`) that the skills delegate to.
It depends on `writing`: `deep-research`, `literature-review`, `source-comparison`, `paper-draft` and `paper-code-audit` run `writing:copyedit` on the verified file before delivery, and check that no citation changed.
`tldr`, `eli5`, `external-research` and `peer-review` are not copyedited.

- **`python-quality`** — no skills and no agents.
It ships three hooks that enforce Python hygiene without asking Claude to remember to, and it registers the `ty` language server.
See [Python quality hooks](#python-quality-hooks) below.

- **`nodejs-quality`**: no skills and no agents.
The same three hooks as in `python-quality`, for JavaScript and TypeScript, built on Biome, or on ESLint and Prettier when the project configures those, plus the `tsc` type check.
See [Node.js quality hooks](#nodejs-quality-hooks) below.

- **`chezmoi`** — one hook that refuses to edit a chezmoi-managed dotfile in the working tree and names the source file to edit instead.
See [Guard hooks](#guard-hooks) below.

- **`uv`** — a hook that refuses `pip install` and `pip uninstall` in a Bash command and names the uv equivalent, and a `UserPromptExpansion` hook that adds the project's launch facts when `/verify`, `/run` or `/run-skill-generator` starts.

- **`orchestration`** — three read-only Haiku subagents for lookups (two of them query a local [Graphicle](https://github.com/Graphicle-AI/graphicle) code graph and check it against the source), a `delegate` skill that tells the main session when to use them, a `reply-tldr` skill that writes a short summary of a long reply, a `setup` skill that writes the main and advisor models, the Flightdeck options and the CLAUDE.md rules into your own files, and hooks: a Sonnet gate on six risky Bash command families, a Sonnet Stop check and a command-only TL;DR gate that adds a note when a long reply has no summary.
See [`plugins/orchestration/README.md`](./plugins/orchestration/README.md).

- **`meta`** — authoring workflows for Claude Code skills, hooks, subagents and instruction files (CLAUDE.md and `.claude/rules/`), and their Antigravity equivalents.
  It also installs in Antigravity, with `agy plugin install plugins/meta` from a checkout of this repository.
Each runs a draft, test, review and iterate loop against the current reference docs and delegates to its siblings when a job needs more than one primitive.
Inside a plugin marketplace repository they follow the `plugins/<plugin>/` layout; elsewhere they default to personal or project scope.
See [Guard hooks](#guard-hooks) below.

- **`implement`**: ticket, design and build in a loop, for Python and for TypeScript or JavaScript.
`ticket` is the first step.
You describe what you want, with screenshots if you have them, and it interviews you over several turns, stress-tests the idea with six short lenses (build or buy first) and writes `docs/tickets/<slug>.md` only after you confirm a summary.
The ticket holds the problem, the observable behaviour, the constraints, what is out of scope, the open questions and the attachments.
It holds no acceptance criteria and no solution, so `architecture-design` stays the one place that writes them.
The output is a Markdown file for now, and the delivery step is the place a tracker such as GitHub, Linear, Jira or Asana gets added later.
The interview and the lenses are adapted from the Elephant-Goldfish Model (Apache-2.0), credited in the plugin's `THIRD_PARTY.md`.
`architecture-design` picks module boundaries and dependency direction and picks a design pattern only when a named force justifies it, with the language idiom checked first.
For TypeScript it designs for `strict` mode by default and knows the Node and MERN layouts, including MVC, which it treats as background: it surveys an existing MVC codebase and never proposes MVC for a new design unless you ask.
When you name a ticket, `architecture-design` reads it in Phase 0 and asks only for the gaps.
A read-only architecture reviewer checks the draft once, with one extra round only on stated grounds, and the skill then ends at a human approval gate.
`implement` writes a lean set of acceptance tests from the design, has a test reviewer check them once, locks them with a hook, implements in the main session and runs read-only reviewers for code and architecture, and for tests when tests changed, in a clean context for one round by default. Briefs name files instead of pasting them, and a re-check goes only to the reviewer whose area a significant fix changed.
When a loop succeeds, `implement` sets the design's `status` to `implemented` and lists the acceptance test files under `tests:` in its frontmatter.
`drift-check` then compares implemented designs with the code.
A script (`drift-scan.py`) runs the checks a tool can run: backticked paths and identifiers that no longer exist, acceptance criteria with no test whose name carries the ID, test IDs that no criterion names, and the design's import-linter, dependency-cruiser or Biome boundary check when the project has the tool.
A read-only `drift-reviewer` in a clean context then judges only the designs the script flags or whose referenced files changed since the last pass, and the skill writes a differences-only report to `.implement/drift-report-YYYY-MM-DD.md`.
A `SessionStart` hook proposes the check when at least seven days have passed since the last pass and a referenced file changed.
It only tells the session to mention `/implement:drift-check` and starts no agent.
It remembers its last proposal in `.implement/drift-gate.json` and stays quiet for 24 hours after it, and writes nothing else.
`.implement/` is kept out of git through `.git/info/exclude`, so none of this state lands in the repository.
`git:pr` offers a scan of the designs the branch touches, and the `git` plugin depends on `implement` for it.
The pattern guide is paraphrased from open sources, marks its thin rows, and contains no text from the book.
It needs the `orchestration` plugin for its lookups.
It also depends on `python-quality`, `nodejs-quality` and `rust-quality`, so their hooks (secrets guard, fix on write, turn gate) run in every project that installs it.

- **`dreaming`**: captures lessons from your feedback and consolidates Claude Code native auto memory, with no install script and no background process.
A `UserPromptSubmit` hook reads the end of the transcript and tells the session when you rejected a tool call or interrupted a request in the last turn, or when your prompt holds preference or praise wording.
The session then decides whether to run `/dreaming:note`, which writes the lesson as a memory with `recurrence`, `occurrences`, `scope` and `polarity` in its frontmatter, or adds one to the count of the memory that already holds it.
Reviewer verdicts from `implement` and `writing` reach `note` through its description, without a hook.
`note` never edits `CLAUDE.md` or rules.
A `SessionStart` hook checks whether memory changed since the last pass and at least seven days have passed, or whether `MEMORY.md` exceeds 80 lines, and then tells the session to start the `dreamer` subagent where you can see it.
The agent writes a proposal and a report to a staging directory beside the memory directory, and a `PreToolUse` hook refuses any other write by that agent.
The agent also reads the project's `CLAUDE.md` and `.claude/rules/`.
It drops memories that a project file already states, merges rules that two project files state twice, flags contradictions without resolving them, and proposes moving a memory into `CLAUDE.md` when it is a rule for the whole team.
It weighs each lesson by its recurrence, puts a lesson repeated within one session first, routes a directory-scoped lesson to a `.claude/rules/` file with `paths:`, and flags a rule that is already written down but still ignored as a candidate for a hook.
It never promotes a `user` memory into a project file and leaves `CLAUDE.local.md` alone.
A lesson that applies to every project can go into `~/.claude/CLAUDE.md`, which always gets its own question, and when chezmoi manages that file the change goes to the chezmoi source and only that target is applied.
`/dreaming:dream apply` snapshots memory in whichever git repository holds it (creating one inside the memory directory when there is none), applies the memory and project file changes and shows the diff afterwards.
Only deletions and the global file are asked about first.
It commits what it changed and pushes where a remote exists, unless the push would send commits that the pass did not make.
`/dreaming:dream all` runs each project on its own, and `/dreaming:dream revert` undoes a pass.
`/dreaming:retro` runs when you invoke it at the end of a session, or when `code-projects:retro` asks for it.
It writes environment findings to `memory/retro/` with a recurrence count and no `MEMORY.md` pointer, and `dream` shows the ones seen in two or more sessions as a setup-changes section, which is advice only.
It needs `jq`, and the three hooks are tested by `plugins/dreaming/tests/acceptance.sh`.

- **`desktop-dreamer`**: consolidates the memory store of the Claude desktop app, which `dreaming` cannot reach because the store is a set of files behind the `mcp__memory__` tools and not a directory on disk.
`/desktop-dreamer:dream` reads every memory file, writes them verbatim to `desktop-memory-backup-<timestamp>.txt`, sends you that file and waits until you confirm you have saved it.
It then proposes merges, removals and new facts from the current conversation, shows the diff, and writes only what you approve, with deletions approved separately.
`/desktop-dreamer:dream revert <backup-file>` restores the store from a backup.
`/desktop-dreamer:retro` is a skill you invoke, and it records environment findings from the current chat under `/retro/` with a recurrence count.
`dream` shows the recurring ones as setup changes, which is advice only.
It needs the desktop app's memory tools and stops with a message in the CLI.
`/desktop-dreamer:note` records a correction, a standing preference or a confirmed approach as `/notes/<slug>.md` with a recurrence count and an occurrence list, and raises the count when the same lesson comes back.
`dream` adds the counts when it merges notes, lists repeated lessons first and suggests instruction changes from them: a line for `/preferences.md` in the store (its own approval question), wording for the app's personal preferences and for `CLAUDE.md` files, both for you to paste because nothing there can write to them.
The plugin ships no hook, and whether hooks fire in the desktop app is unverified, so nothing flags a correction the way the `dreaming` nudge does and `note` fires only when your words match its description.
To make that more likely, add this to your personal preferences in the app:

```text
When I correct you, state a standing preference, say "from now on", "always", "never" or "I told you already", or praise an approach and ask you to keep it, run the desktop-dreamer:note skill before you continue. Do not run it for a one-off instruction about the current task.
```

The apply and revert paths and the apply path of `note` cannot be tested by `claude plugin eval`, so only the trigger and near-miss cases are in `plugins/desktop-dreamer/evals`.

- **`writing`**: copyedits a finished client deliverable in English or German before it goes out.
`/writing:copyedit` lints the draft with `prose-lint.py`, edits in four passes (mechanics, words, sentences, consistency), lints again and runs `prose-lint.py --compare` against the original to confirm that numbers, negations, modals and quotations survived.
It reports the weak points it did not fix before the changes it made, and it never adds claims or changes a commitment.
The checks are the lint, the comparison and the diff.
The skill then ends only when `writing:copyedit-reviewer`, a read-only agent in a clean context, returns `CLEAR` on whether any edit changed a claim, a number, a commitment or the strength of a statement.
`/writing:review` runs before the copyedit.
It briefs `writing:document-reviewer`, a read-only Opus agent at high effort, to review the document for inconsistent figures and terms, unsupported claims, logic gaps, overcommitment and confidentiality risks, drafting residue, unclear reading, sections with no content and formatting.
The skill checks each finding against the file and writes a numbered checklist to `docs/review-<slug>-YYYY-MM-DD.md`, which the user and the session work through by number.
The reviewer never declares a document clear, and the skill edits the document only for the numbers the user picks.
`/writing:write` comes before both.
It drafts, restructures or cuts a document so that the reviewer finds as little as possible: it states the point, outlines sections that each give the reader a fact or a decision, writes from the sources only and marks gaps as `[OPEN: ...]`.
It then checks the draft against the eight dimensions that it reads from `document-reviewer.md`, and hands a MULTIPLAI report or deck to `create-report` or `create-slides` for the file format.
`writing` depends on five third-party plugins pinned to a commit: `de-slop`, `anti-slop-design-skills`, `quiron` (AGPL-3.0), `kill-ai-slop` and `my-voice`.
`write`, `review` and `copyedit` run them through `writing:slop-lens` agents on Sonnet, one per skill, in detect-only mode, and the agents run the plugins' own detector scripts.
Each document check therefore costs several extra Sonnet runs.
The trigger, effect and near-miss cases are in `plugins/writing/evals`.

---

- **`tidy`**: audits a Claude desktop setup in five parts (interface, memory and context, skills, connectors, scheduled tasks) and builds one dark checklist page, Dracula-based, where you tick what to change.
Memory, `CLAUDE.md` and `.claude/rules/` proposals come from `/dreaming:dream propose`, which starts the dreamer without applying anything, so the page lists each merge, promotion and deletion as its own row.
On the desktop app it also offers to run `/desktop-dreamer:dream` for the app's memory store.
After you type "go", tidy lists the ticked rows and applies them only after a yes in chat, and dream shows its own diff before it writes.
It needs the `dreaming` and `uv` plugins and the desktop app's session and sidebar tools for chat and section changes, and its scripts run with `uv run --script` on Python 3.14.
The scripts and the page were adapted from a third-party skill called detox, with its branding removed.

- **`atuin`**: answers questions about your own terminal history from [Atuin](https://atuin.sh).
The `shell-history` agent (Haiku) looks up how you ran a command before and why one you typed failed, and returns exact commands, dates, directories, exit codes and history IDs.
`/atuin:history <question>` runs it by hand.
The plugin registers the local `atuin mcp` server, so the server is also connected in the main session, because a plugin agent cannot carry its own `mcpServers`.
A `PreToolUse` hook carries the permission policy, since a plugin cannot ship permission rules: `atuin_history` is allowed, `atuin_output` and `atuin_output_search` are refused in the main session and ask inside the agent, and the thread and feedback tools are refused.
Reading captured output needs Atuin's daemon and `[output]` capture, which the plugin does not switch on, and anything the agent reads is sent to Anthropic.
It needs Atuin 18.25.1 or newer and `jq`, and it makes no change to your Atuin settings.

- **`granola`**: finds one meeting in [Granola](https://www.granola.ai) and returns its transcript, AI summary, private notes and attendees.
`/granola:transcript` lists the meetings that match the day, title or client, waits for your number and fetches that one meeting.
The skill returns the record to the task that called it and writes nothing, so filing and duplicate checks stay in the calling skill, which can use `granola_id` for that.
Its description is worded to fire on any task built on a meeting, such as minutes, a follow-up email or a knowledge-base note, even when you do not say Granola, but a description is a probabilistic trigger, so a skill that must always look up the meeting should name `granola:transcript` itself.
`Me` becomes your display name, which the skill takes from Granola's account info, and `Them` is renamed only when the attendee list shows exactly two people.
The tool names the skill calls were taken from an earlier version of the integration and have not been checked against the live server yet.
Because you confirm the meeting from a numbered list, the skill's `allowed-tools` grant ends before the summary and transcript calls, so Claude Code may ask permission for those two [Likely].
A `PreToolUse` allow hook for the read-only Granola tools would remove the prompts, and the plugin does not ship one.
The plugin registers `https://mcp.granola.ai/mcp` with no `Authorization` header, so `/mcp` runs the browser login.
The transcript tool needs a paid Granola plan, and without it you get the summary and notes.
A transcript carries speech from third parties to a hosted service and then to Anthropic, so check DSGVO and any client agreement before you use it on a client meeting.
The trigger and near-miss cases are in `plugins/granola/evals`, and they have not been run.

## Install

Add the marketplace once:

```bash
/plugin marketplace add carelvniekerk/agentic-skills
```

This repository is **public**, so that command resolves for any account.
Claude Code clones over HTTPS, or over your GitHub credentials if you have configured them.
If the clone fails, run `gh auth status` and check that `git@github.com` works from your shell.

Then install the plugins you want.
Scope decides where they apply:

```bash
# global — available in every project on this machine
claude plugin install git@agentic-skills

# project — shared with collaborators via .claude/settings.json
claude plugin install research@agentic-skills --scope project

# local — this repo only, not committed
claude plugin install debug@agentic-skills --scope local
```

Inside a session, `/plugin install git@agentic-skills` opens the same flow with a scope picker.
If the install summary says `Run /reload-plugins to activate.`, run that; otherwise the plugin is already live.

### Declarative project setup

To have a project pull the marketplace automatically once collaborators trust the folder, add this to that project's `.claude/settings.json`:

```json
{
  "extraKnownMarketplaces": {
    "agentic-skills": {
      "source": { "source": "github", "repo": "carelvniekerk/agentic-skills" },
      "autoUpdate": true
    }
  },
  "enabledPlugins": {
    "git@agentic-skills": true,
    "research@agentic-skills": true
  }
}
```

Registering the marketplace this way does not fetch the plugins themselves — collaborators still run `claude plugin install` once.
`enabledPlugins` decides what is switched on afterwards.

---

## Using the skills

Plugin skills are namespaced by plugin name:

```text
/git:commit
/git:pr
/debug:bug-discovery
/research:deep-research
/research:peer-review
/langgraph:langgraph-multi-agent-architect
```

Most also fire automatically from their `description` — you rarely need to type them.
Two are slash-only by design (`disable-model-invocation: true`): `/research:paper-draft` and `/research:paper-code-audit`.

Agents are namespaced the same way and appear in the `@`-mention typeahead as `research:researcher`, `research:writer`, `research:verifier`, `research:reviewer`.

---

## Hugging Face MCP

The `hf` plugin bundles the official Hugging Face MCP server in `plugins/hf/.mcp.json`, pointed at `https://huggingface.co/mcp?login`.
The `?login` parameter is what Hugging Face's own Claude Code install command uses; it makes the server drive the authentication flow rather than answering unauthenticated.
Installing the plugin is therefore enough — there is no separate connector to configure.

Authenticate once, then restart or `/reload-plugins`:

```bash
claude mcp login huggingface     # or run /mcp inside a session
```

No token goes in the manifest.
The entry deliberately carries no `Authorization` header, because a header the server rejects makes Claude Code report the connection as failed instead of falling back to the OAuth flow.

### If you already use the claude.ai Hugging Face connector

Nothing breaks, and nothing is duplicated.
Plugin servers and claude.ai connectors are matched by endpoint rather than by name, and both resolve to the same Hugging Face endpoint, so Claude Code connects one of them — the plugin copy, which outranks a connector.

The visible consequence is the tool prefix: `mcp__plugin_hf_huggingface__*` when the plugin provides the server, `mcp__claude_ai_Hugging_Face__*` when the connector does.
The `hf` skill allows both and refers to tools by their unqualified names, so it works either way.
Run `/mcp` to see which one is live.

### Which tools you get

The HF server exposes a **per-account** tool set, configured at <https://huggingface.co/settings/mcp>.
Only `hf_fs` is guaranteed; `hub_repo_details`, `hub_repo_search`, `hf_doc_search`, `paper_search`, `space_search`, and the rest are opt-in there.
The skill degrades to `hf_fs`, then `WebFetch`, then `WebSearch` when a tool is absent, and says which fallback it used rather than inventing metadata.

---

## Python quality hooks

The `python-quality` plugin carries no skills and no agents.
Its three hooks fire on the lifecycle instead, so the rules hold whether or not Claude remembers them.
The plugin also registers `uvx ty server` as the language server for `.py` and `.pyi` files, which gives Claude diagnostics after edits and code navigation.

| Event         | Script             | Does                                                                                          |
| ------------- | ------------------ | --------------------------------------------------------------------------------------------- |
| `PreToolUse`  | `secrets-guard.sh` | Denies an `Edit`, `Write`, or `NotebookEdit` to a `.py`/`.pyi` file whose content holds a private key |
| `PostToolUse` | `fix-on-write.sh`  | Runs `ruff check --fix-only`, `ruff format`, trailing-whitespace and end-of-file fixers, then tells Claude the file on disk changed |
| `Stop`        | `turn-gate.sh`     | Blocks the turn while the Python files changed in it fail `ruff check`, `ty check`, the docstring-position check, or the private-key check |

Install it like any other plugin:

```bash
claude plugin install python-quality@agentic-skills
```

### What it needs on PATH

`jq` is the only hard requirement for the hooks.

The language server runs `uvx ty server`, so it needs `uv`.
`uvx` uses the version from `uv tool install ty` when there is one, and otherwise downloads `ty` on first use.
Without `uv` the server fails to start and the hooks still work with the tools on PATH.

`ruff`, `ty`, and the four `pre-commit-hooks` console scripts (`detect-private-key`, `check-docstring-first`, `trailing-whitespace-fixer`, `end-of-file-fixer`) are each resolved from PATH first and fall back to `uvx`, so the hooks work on a machine with none of them installed.
The fallback pays uvx's resolution cost on every invocation, and `fix-on-write.sh` calls ruff three times per write, so install them once for the fast path:

```bash
uv tool install ruff
uv tool install ty
uv tool install pre-commit-hooks
```

The four gate checks run independently: each is clean on exit 0, contributes findings on exit 1, and on anything else is reported to you on stderr without blocking the turn or suppressing the checks that did run.
When a tool is reachable by neither route the hooks say so on stderr and let the action through, rather than blocking every Python write behind a missing checker or passing every turn because the linter was silently absent.

### Behaviour worth knowing

Nothing is configured in the plugin.
`ruff` reads your `pyproject.toml`, and the write hook asks `ruff check --force-exclude` whether a path is excluded rather than keeping a second copy of the exclude list, so a vendored directory is skipped by both hooks automatically.

The `Stop` gate re-runs the checks rather than trusting the write hook, because `PostToolUse` only matches `Edit`, `Write`, and `NotebookEdit` — a file written by a shell heredoc bypasses it entirely.
It blocks at most twice per session before letting the turn end, so a violation Claude cannot satisfy does not ping-pong forever.
The retry counter lives in `$TMPDIR`, keyed by session id, never in the repository.

One thing to expect from the `ty` check: it reports `unresolved-import` as an error, so a project whose environment is not synced will fail the gate on every third-party import, for reasons unrelated to what was just written.
`uv sync` fixes it properly.
Silencing it is a project decision, not the plugin's, so it goes in your own `pyproject.toml`:

```toml
[tool.ty.rules]
unresolved-import = "ignore"
```

---

## Node.js quality hooks

The `nodejs-quality` plugin carries no skills and no agents.
It has the same three hooks as `python-quality`, for `.ts`, `.tsx`, `.mts`, `.cts`, `.js`, `.jsx`, `.mjs` and `.cjs` files.

| Event         | Script             | Does                                                                                          |
| ------------- | ------------------ | --------------------------------------------------------------------------------------------- |
| `PreToolUse`  | `secrets-guard.sh` | Denies an `Edit`, `Write`, or `NotebookEdit` to a JavaScript or TypeScript file whose content holds a private key |
| `PostToolUse` | `fix-on-write.sh`  | Runs `biome check --write`, or `eslint --fix` and `prettier --write`, then tells Claude the file on disk changed |
| `Stop`        | `turn-gate.sh`     | Blocks the turn while the files changed in it fail the lint and format check, the `tsc` type check or the private-key check |

```bash
claude plugin install nodejs-quality@agentic-skills
```

### What it needs

`jq` is the only hard requirement on PATH.
The tools come from the project's own `node_modules/.bin`, searched from the working directory upwards so that a workspace root install is found.
The hooks never call `npx`, `npm exec` or `pnpm exec`, because `npx` can prompt for or fetch a package, and a hook must not touch the network.
A tool that is configured but not installed is reported on stderr and skipped.

A MERN layout with `client/` and `server/` packages and no `package.json` at the root works: the gate groups the changed files by their nearest `package.json` and checks each package from inside it, with its own configuration and `tsconfig.json`.

Toolchain choice defers to the project.
Biome is used when a `biome.json` or `biome.jsonc` exists.
Otherwise ESLint (flat config only, as ESLint 10 reads nothing else) and Prettier are used for whichever of them the project configures.
A project with no configuration at all gets Biome with its defaults, but only when Biome is installed.

### Behaviour worth knowing

The type check runs `tsc -p . --noEmit` over the whole project and keeps the diagnostics in files changed this turn.
TypeScript 7 refuses file arguments when a `tsconfig.json` is present, so a per-file run is not possible.
Errors in other files go to stderr and do not block, so an old backlog cannot hold up unrelated work.
The check is skipped when there is no `tsconfig.json` in the project root, so a plain JavaScript project is not type-checked unless that file sets `allowJs` and `checkJs`.
The build cache lives in `$TMPDIR`.

Biome exits 1 both for findings and for a broken `biome.json`, so the gate reads the output to tell them apart and reports a broken configuration on stderr instead of blocking.
Biome also reports an absolute file path through a symlinked directory as "Checked 0 files" with exit 0, so the write hook passes a path relative to the project.

The `Stop` gate blocks at most twice per session before letting the turn end, with the counter in `$TMPDIR`, as in `python-quality`.
The acceptance tests in `plugins/nodejs-quality/tests/acceptance.sh` use stub tools and run the real Biome when one is on PATH.

---

## Guard hooks

`chezmoi` and `uv` each start from a `PreToolUse` deny hook that stops one correction repeating: editing a dotfile that `chezmoi apply` will silently revert, and reaching for pip in a uv project.
Both deny hooks need only `jq`, and both plugins are installed independently.
The `uv` plugin also ships the `UserPromptExpansion` hook described under its heading below, which needs `uv`:

```bash
claude plugin install chezmoi@agentic-skills
claude plugin install uv@agentic-skills
```

### `chezmoi`

`chezmoi-guard.sh` matches `Edit|Write|NotebookEdit` and denies the write when the target is a chezmoi destination file.
The refusal names the source path and tells Claude to edit that, then run `chezmoi apply`.

The managed set comes from `chezmoi managed --path-style absolute` and is cached under `$TMPDIR`, keyed by uid, with a 30-minute TTL.
Without the cache every file edit would spawn chezmoi.

Paths are normalised before comparison, so an absolute path, a path relative to `cwd`, and a path with a leading `~` all resolve to the same target.
Symlinks in the directory chain are resolved with `cd -P` rather than `realpath`, which macOS does not ship; that is also what makes `/tmp` and `/private/tmp` compare equal.
Both the resolved and unresolved spellings are checked against the managed set, because chezmoi emits its own destination paths and those may or may not be symlink-resolved.

Anything inside `chezmoi source-path` is allowed unconditionally.
Editing there is the correct action, so it is checked before the managed-set lookup.

The hook fails open throughout.
A chezmoi that is absent from PATH, uninitialised, or erroring produces exit 0 and no output, because a broken dotfile manager must not make every file edit fail.

### `uv`

`uv-redirect.sh` matches `Bash` and denies `pip install` and `pip uninstall`, spelled `pip`, `pip3`, `python -m pip` or `python3 -m pip`, with or without a `sudo` prefix, anywhere in a compound command.
Read-only subcommands pass: `pip list`, `pip show`, `pip --version`.

The refusal follows the context.
Inside a uv project, meaning a `pyproject.toml` or `uv.lock` at or above `cwd`, it names `uv add` or `uv remove`.
Outside one it names `uv pip install` or `uv pip uninstall`.
`uv pip install` is never refused; it is the deliberate escape hatch.

The matcher is a quote-aware tokeniser in pure bash, so the decision costs one `jq` and no other process.
It drops heredoc bodies, then walks the token stream and considers `pip` only in command position: at the start, after `&&`, `||`, `;`, a pipe or a newline, or after a `sudo` that was itself in command position.
That is what keeps pip-as-data out of the matcher, and what stops `pipx`, `pipenv` and `pipdeptree` from ever matching.

What it does not catch, by design:

- pip inside a string passed to another shell, such as `bash -c "pip install foo"` or `ssh host 'pip install foo'`.
The tokeniser sees one quoted argument to `bash`, which is correct at the token level and wrong at the intent level.
- pip behind an alias, a shell function, a Makefile target, or a script the command invokes.
Nothing is executed to reach the decision, so only the literal command text is visible.
- a versioned interpreter, `python3.12 -m pip install`.
Only the bare `python` and `python3` spellings are matched.
- pip in a brace group or subshell whose opening brace is glued to the command, as in `{pip install foo;}`.
`(` and `)` are treated as separators, so `(pip install foo)` is caught, but `{` is not.
- a second heredoc opened on the same line as the first.
Only the first delimiter on a line is tracked.
- `<<` used as an arithmetic left shift outside `$(( ))`, which is read as a heredoc and drops the following lines until a matching delimiter that never arrives.

#### Launch facts for `/verify`, `/run` and `/run-skill-generator`

`launch-manifest.py` runs on `UserPromptExpansion`, which fires when you type a slash command.
A `PreToolUse` hook on the `Skill` tool would miss that case, because the hooks reference says typing `/skillname` bypasses `PreToolUse`.
When `command_name` is `verify`, `run` or `run-skill-generator`, the hook walks up from `cwd` to the nearest `pyproject.toml` and adds a summary of at most 40 lines and 9,000 characters, under the documented cap of 10,000.
The summary lists the console scripts, packages with a `__main__.py`, PEP 723 scripts in the project root and in `scripts/`, the dependency groups, `.uvgroups`, `.python-version` and the variable names exported in `.envrc`.
It never prints an `.envrc` value, because that file often holds secrets.
Nothing is run, so the text says that its lines are declarations and not proof that a launch works.

One point is not yet confirmed against Claude Code itself.
The hooks reference says the event covers "skill and custom commands" but does not name the bundled skills, so `/verify`, `/run` and `/run-skill-generator` may not fire it.
The matcher is an exact list, because the reference treats a string of only letters, digits, hyphens and `|` that way.
The status line `reading uv launch facts` appears when the hook fires, which is the quickest check.
The hook does not cover the model calling the `Skill` tool, because the hooks reference gives no input shape for that call.

All three hooks are covered by acceptance suites that feed real event JSON on stdin:

```bash
plugins/chezmoi/tests/acceptance.sh
plugins/uv/tests/acceptance.sh
```

---

## Updating

No plugin here sets a `version`, so Claude Code uses the git commit SHA as the version.
Every push to `main` therefore counts as a new version and flows through to installed copies.

Enable background auto-update once per marketplace — third-party marketplaces have it **off** by default:

`/plugin` → **Marketplaces** → `agentic-skills` → **Enable auto-update**

Or set `"autoUpdate": true` on the `extraKnownMarketplaces` entry as shown above.

To update by hand:

```bash
claude plugin marketplace update            # refresh all marketplace catalogues
claude plugin update git@agentic-skills     # update one plugin
```

There is no built-in "update all plugins" command.
The JSON output makes one easy:

```bash
claude plugin list --json | jq -r '.[].id' | xargs -n1 claude plugin update
```

Updates apply on restart or `/reload-plugins`.

---

## Managing

```bash
claude plugin list                          # what's installed, with scope and version
claude plugin details git                   # component inventory and context cost
claude plugin disable git@agentic-skills    # keep installed, stop loading
claude plugin uninstall git@agentic-skills
```

Installed plugins are cached at `$CLAUDE_CONFIG_DIR/plugins/cache/<marketplace>/<plugin>/<version>/`, and the marketplace clone sits in `$CLAUDE_CONFIG_DIR/plugins/marketplaces/`.

---

## Local development

Test a plugin without installing it:

```bash
claude --plugin-dir plugins/git --plugin-dir plugins/research
```

A `--plugin-dir` copy takes precedence over an installed plugin of the same name for that session, so you can iterate on a plugin you already have installed.
Run `/reload-plugins` to pick up edits without restarting.

Validate before committing:

```bash
claude plugin validate .                        # marketplace manifest
claude plugin validate plugins/git              # plugin manifest
claude plugin validate plugins/git/skills       # the skill files
```

Plugin manifests here intentionally omit `version`, so `validate` reports one warning per plugin.
That is expected.

Those validators also run automatically via pre-commit:

```bash
pre-commit install
pre-commit run --all-files
```

### Loading them without installing at all

Because the plugin directories are already in the right shape, a symlink into your skills directory makes them load automatically as `<name>@skills-dir`, with no marketplace, install, or cache involved:

```bash
ln -s ~/Projects/AgenticSkills/plugins/git ~/.claude/skills/git
```

Handy if you keep more than one Claude Code config directory and want them to share a single checkout.

---

## Contributing

See [`CLAUDE.md`](./CLAUDE.md) for the authoring conventions — plugin membership, frontmatter rules, semantic line breaks, and the prohibitions-table requirement for anything that touches Git, the filesystem, or remote services.
