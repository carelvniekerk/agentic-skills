# CLAUDE.md

> Conventions for authoring and organising the skills, agents, and plugins in this repository.

This repo is a personal library of Claude Code skills and subagents, grouped into installable **plugins** and published through a **plugin marketplace** hosted from this same repository.

---

## Repository Layout

```text
agentic-skills/
├── .claude-plugin/
│   └── marketplace.json      the marketplace catalogue — one entry per plugin
└── plugins/                  every published plugin
    ├── git/
    │   ├── .claude-plugin/plugin.json
    │   └── skills/
    │       ├── commit/SKILL.md
    │       └── pr/SKILL.md
    ├── debug/
    ├── config/
    ├── hf/
    ├── langgraph/
    ├── research/
    │   ├── .claude-plugin/plugin.json
    │   ├── skills/           deep-research, literature-review, peer-review, …
    │   ├── agents/           researcher.md, reviewer.md, verifier.md, writer.md
    │   ├── references/       house-style.md, brief-format.md, copyedit-step.md
    │   └── tests/            acceptance.sh
    ├── python-quality/
    │   ├── .claude-plugin/plugin.json   also declares the ty language server
    │   └── hooks/            hooks.json + the shell scripts it points at
    ├── rust-quality/
    │   ├── .claude-plugin/plugin.json   also declares the rust-analyzer language server
    │   ├── hooks/            hooks.json + the shell scripts it points at
    │   └── tests/            acceptance.sh
    ├── nodejs-quality/
    │   ├── .claude-plugin/plugin.json
    │   ├── hooks/            hooks.json + the shell scripts it points at
    │   └── tests/            acceptance.sh
    ├── chezmoi/
    │   ├── .claude-plugin/plugin.json
    │   ├── hooks/            hooks.json + chezmoi-guard.sh
    │   └── tests/            acceptance.sh
    ├── uv/
    │   ├── .claude-plugin/plugin.json
    │   ├── hooks/            hooks.json + uv-redirect.sh, launch-manifest.py
    │   └── tests/            acceptance.sh
    ├── design/
    │   ├── .claude-plugin/plugin.json
    │   ├── skills/           find-design (references/systems/ holds the user's own DESIGN.md folders, scripts/find_design.py)
    │   ├── tests/            acceptance.sh
    │   └── evals/            trigger and near-miss cases for find-design
    ├── orchestration/
    │   ├── .claude-plugin/plugin.json
    │   ├── agents/           repo-map.md, call-sites.md, api-docs.md
    │   ├── .mcp.json         graphicle mcp, tools all, fixed to the folder's project
    │   ├── hooks/            hooks.json + session-context.py, tldr-gate.py
    │   ├── skills/           delegate, setup, reply-tldr
    │   └── tests/            acceptance.sh, prompt-probe.sh, stop-probe.sh
    ├── meta/
    │   ├── .claude-plugin/plugin.json
    │   └── skills/           create-skill, create-hook, create-agent, create-instructions
    ├── implement/
    │   ├── .claude-plugin/plugin.json
    │   ├── skills/           ticket (references/ticket-template.md, lenses.md), architecture-design, implement, drift-check (references/reviewer-brief.md, scripts/drift-scan.py)
    │   ├── THIRD_PARTY.md    credit for the Elephant-Goldfish Model ideas the ticket skill adapts
    │   ├── agents/           test-reviewer.md, code-reviewer.md, architecture-reviewer.md, drift-reviewer.md
    │   ├── hooks/            hooks.json + test-lock.py (the SessionStart drift gate runs drift-scan.py gate)
    │   ├── tests/            acceptance.sh
    │   └── evals/            trigger and near-miss cases for architecture-design, drift-check and ticket
    ├── dreaming/
    │   ├── .claude-plugin/plugin.json
    │   ├── skills/           dream, note, retro
    │   ├── scripts/          memory_git.py (every git operation of dream)
    │   ├── agents/           dreamer.md
    │   ├── hooks/            hooks.json + dream-gate.sh, staging-guard.sh, learning-nudge.sh, memory-settings.sh (sourced)
    │   ├── tests/            acceptance.sh
    │   └── evals/            trigger and near-miss cases for dream and note
    ├── desktop-dreamer/
    │   ├── .claude-plugin/plugin.json
    │   ├── skills/           dream, note, retro
    │   └── evals/            trigger and near-miss cases for dream and note
    ├── writing/
    │   ├── .claude-plugin/plugin.json
    │   ├── skills/           copyedit (references/english.md, german.md, ai-tells.md, ai-tells-de.md, scripts/prose-lint.py), review, write (references/structures.md, document-tells.md)
    │   ├── agents/           copyedit-reviewer.md, document-reviewer.md, slop-lens.md
    │   └── evals/            trigger, effect and near-miss cases for copyedit, review and write
    ├── tidy/
    │   ├── .claude-plugin/plugin.json
    │   ├── skills/           tidy (references/checks.md, findings-schema.md, scripts/gather_local.py, build_page.py, assets/page.html)
    │   └── evals/            trigger and near-miss cases for tidy
    ├── atuin/
    │   ├── .claude-plugin/plugin.json
    │   ├── .mcp.json         the local atuin mcp server (stdio)
    │   ├── skills/           history
    │   ├── agents/           shell-history.md
    │   ├── hooks/            hooks.json + atuin-guard.sh
    │   └── tests/            acceptance.sh
    ├── granola/
        ├── .claude-plugin/plugin.json
        ├── .mcp.json         the hosted Granola mcp server (http, OAuth, no header)
        ├── skills/           transcript
    │   └── evals/            trigger and near-miss cases for transcript
    └── code-projects/
        ├── .claude-plugin/plugin.json
        ├── hooks/            hooks.json + register.tsx (the mod), upkeep-reminder.sh
        ├── lib/              report.ts, shared by the mod
        ├── scripts/          usage, pricing, projects, report, vault, secret_scan, importer, organise, retro_state + prices.json
        ├── skills/           init, exclude, backup, cleanup, consolidate, import-chat, retro, chat
        ├── tests/            acceptance.sh, acceptance/, test_attribution.py, test_safety.py, test_reminder.py
        └── evals/            trigger and near-miss cases for chat
```

Every plugin directory is self-contained.
Its manifest lives at `<plugin>/.claude-plugin/plugin.json`, and **only** the manifest goes in that directory.
`skills/`, `agents/`, `hooks/`, and `.mcp.json` all sit at the plugin root, never inside `.claude-plugin/`.

The authoring meta-skills live in the `meta` plugin like everything else, so they can be installed globally.

---

## The Twenty-Two Plugins

| Plugin           | Contains                                                                                                                   | Invoked as                     |
| ---------------- | -------------------------------------------------------------------------------------------------------------------------- | ------------------------------ |
| `git`            | commit, pr; depends on `implement` for the drift scan in `pr`                                                              | `/git:commit`                  |
| `debug`          | bug-discovery                                                                                                              | `/debug:bug-discovery`         |
| `config`         | dotset                                                                                                                     | `/config:dotset`               |
| `hf`             | hf + bundled Hugging Face MCP server                                                                                       | `/hf:hf`                       |
| `langgraph`      | langgraph-multi-agent-architect                                                                                            | `/langgraph:langgraph-…`       |
| `research`       | deep-research, external-research, literature-review, source-comparison, eli5, tldr, paper-draft, peer-review, paper-code-audit + 4 agents; depends on `writing`, and the five deliverable skills end in `writing:copyedit` | `/research:deep-research`      |
| `python-quality` | secrets-guard, fix-on-write, turn-gate hooks + the `uvx ty server` language server (unpinned, so an installed `uv tool` version wins), no skills or agents | nothing; hooks fire on events  |
| `nodejs-quality` | secrets-guard, fix-on-write, turn-gate: hooks only, no skills or agents                                                     | nothing; hooks fire on events  |
| `rust-quality`   | secrets-guard, fix-on-write (rustfmt), turn-gate (rustfmt, clippy, rust-analyzer diagnostics) hooks + the `rust-analyzer` language server, no skills or agents | nothing; hooks fire on events  |
| `chezmoi`        | chezmoi-guard — hook only, no skills or agents                                                                             | nothing; hooks fire on events  |
| `uv`             | uv-redirect, launch-manifest — hooks only, no skills or agents                                                             | nothing; hooks fire on events  |
| `design`         | find-design: searches the user's own DESIGN.md systems in `references/systems/`, then VoltAgent/awesome-design-md on GitHub (MIT, read from raw.githubusercontent.com), shows a numbered list and copies the pick to `DESIGN.md` in the project root, asking before it overwrites one. Skill only, no agents or hooks. Needs `uv`; the GitHub search falls back to the local files when the network is blocked | `/design:find-design`          |
| `orchestration`  | delegate, setup, reply-tldr + 3 Haiku agents (repo-map and call-sites on a code graph, api-docs) + hooks: Bash gate, Stop check, TL;DR gate, session context | `/orchestration:setup`         |
| `meta`           | create-skill, create-hook, create-agent, create-instructions. Each also authors for Google Antigravity from its `references/antigravity.md`, and the plugin carries `.antigravity-plugin/plugin.json` so `agy` can install it | `/meta:create-skill`           |
| `implement`      | ticket, architecture-design, implement, drift-check + 4 read-only reviewer agents (tests, code, architecture, drift) + hooks: test lock, SessionStart drift gate; depends on `orchestration`, `python-quality`, `nodejs-quality` and `rust-quality` | `/implement:ticket`, `/implement:architecture-design` |
| `dreaming`       | dream, note, retro + 1 agent (dreamer, writes only to a staging directory) + hooks: SessionStart gate that starts the agent in the current session, UserPromptSubmit nudge after a rejection, an interrupt or preference wording, PreToolUse staging guard. note records a lesson with a recurrence count; dream weighs the counts and works on native auto memory, the project's CLAUDE.md and `.claude/rules/`, and the global `~/.claude/CLAUDE.md`, applies the changes without a question, commits them and pushes where a remote exists, and asks first only about deletions and the global file. retro (run when the user or `code-projects:retro` asks) reads a finished session and writes environment findings to `memory/retro/` with a recurrence count and no `MEMORY.md` pointer; dream shows the ones seen in two or more sessions as a setup-changes section, advice only | `/dreaming:dream`, `/dreaming:note`, `/dreaming:retro` |
| `desktop-dreamer` | dream, note, retro: dream backs up the desktop app's memory store to a text file, then consolidates it and restores it on request. note: records a lesson from the user's feedback under `/notes/` with a recurrence count that dream weighs. Skill only, no agents or hooks, and whether the desktop app runs plugin hooks is unverified, so note fires from its description and a standing instruction in the user's preferences. retro (user-invoked) records environment findings from the current chat under `/retro/`, and dream shows recurring ones as setup changes, advice only. dream also suggests changes to the user's instructions from recurring notes: it writes `/preferences.md` only on its own approval and gives wording for the app's personal preferences and CLAUDE.md files without writing them. Needs the `mcp__memory__` tools, so it does not work in the CLI | `/desktop-dreamer:dream`, `/desktop-dreamer:note`, `/desktop-dreamer:retro` |
| `writing` | copyedit: a deterministic prose lint with a compare mode, English and German references, English and German catalogues of AI tells, and a four-pass copyedit of finished client deliverables that ends only when the read-only `copyedit-reviewer` agent returns CLEAR. review: a pre-send review that runs before the copyedit, briefs the read-only Opus `document-reviewer` agent on a client document, checks each finding against the file and writes a numbered checklist to `docs/review-<slug>-YYYY-MM-DD.md` to work through by number. It never declares a document clear. write: drafts, restructures or cuts a document so that it passes the `document-reviewer` rubric on the first round. It states the point, outlines sections that each give the reader a fact or a decision, drafts from the sources only with `[OPEN: ...]` for gaps and checks the draft against the reviewer's eight dimensions, which it reads from the agent file. It reads the user's style sections in the global and project CLAUDE.md. No hooks | `/writing:copyedit`, `/writing:review`, `/writing:write` |
| `tidy` | tidy: audits a desktop setup in five parts (interface, memory and context, skills, connectors, scheduled tasks) and builds one dark checklist page. Memory, CLAUDE.md and rules changes come from a propose-only `dreaming:dream` run. Applies only ticked rows after a yes in chat. Skill only; has no plugin dependencies, needs the `uv` binary on `PATH`, and uses `dreaming:dream` or `desktop-dreamer:dream` when either is installed; needs the desktop app's session tools | `/tidy:tidy` |
| `atuin` | history, plus 1 Haiku agent (shell-history) and hooks: a PreToolUse guard that carries the permission policy for the Atuin tools, because a plugin cannot ship permission rules. Registers the local `atuin mcp` server in `.mcp.json`, which also connects it in the main session, because a plugin agent ignores `mcpServers`. Needs Atuin 18.25.1 or newer and `jq`, and it changes no Atuin setting. `history` runs the agent as a forked skill | `/atuin:history` |
| `granola` | transcript: finds one meeting in Granola, shows a numbered list, waits for the user's pick and returns its transcript, AI summary, private notes and attendees to the calling task, with speakers relabelled by fixed rules (`Me` and `Them`, or `Microphone` and `System audio`) and the transcript returned as merged turns, one paragraph each. Returns only and files nothing itself, and the calling task writes the transcript into a note the user named. Its description is worded to fire on any task built on a meeting, such as minutes, a follow-up or a knowledge-base note. Registers the hosted Granola MCP server in `.mcp.json`, which needs an OAuth login through `/mcp`, and the transcript tool needs a paid Granola plan. Transcripts carry third-party speech to a hosted service, so DSGVO applies. Skill only, no agents or hooks | `/granola:transcript` |
| `code-projects` | init, exclude, backup, cleanup, consolidate, import-chat, retro, chat + a mod (`/local-dash`, `/global-dash`) + Python scripts + a SessionStart hook that reminds the user once a week of an overdue backup or retro; depends on `dreaming`. Backs up `~/.claude/projects` in place to a private remote with one branch per Mac and no `main`. The projects `.gitignore` is the exclusion list, a push needs a review and a yes, and excluding an already pushed directory rebuilds this Mac's branch without it (`git commit-tree`, no extra tool) and force-pushes. The projects directory is live session data, so nothing checks out, pulls, merges or cleans there. Cost is estimated from `scripts/prices.json`, dated, which needs a manual update when prices change. Needs `uv` and `git` | `/code-projects:backup`, `/local-dash` |

Plugin skills are **always** namespaced by the plugin name.
The plugin's `name` field is therefore the slash prefix your future self types every day — keep it short.

The marketplace also offers five third-party plugins, each pinned by `sha`: `de-slop` (MIT), `anti-slop-design-skills` (MIT), `quiron` (AGPL-3.0, whose entry is its manifest because the repository has no `plugin.json`), `kill-ai-slop` (Apache-2.0) and `my-voice` (MIT), the last two as `git-subdir` sources.
`writing` depends on all five, so installing `writing`, or `research` which depends on it, installs them.
`writing:write`, `review` and `copyedit` run them through the `writing:slop-lens` agent, one agent per skill, detect only.
Read the upstream diff before moving a pin, because the lens runs the plugin's scripts, and copy nothing from `quiron` into this repository.
`tlarcombe/check_citations` is not offered: it has no licence file and hard-codes its author's home directory.

---

## Where New Skills and Agents Go

Add a new skill to the plugin that matches its **primary function**, not the language ecosystem it touches.
A skill about Python dotfiles belongs in `config`, not a new `python` plugin.

Build a requested hook, agent, skill or MCP server as a plugin in this repository, never as a file in `~/.claude` or a dotfiles repository, because only a plugin is installable and travels with the marketplace.
If an inherited plan places the work outside a plugin, raise the conflict before building.

When asked to build on an external tool or plugin, wire it in as asked, as a dependency that the skill or agent really runs.
Do not substitute copied text or an optional call.
State a cost or risk once and then build it.
Name a genuine blocker, such as a missing licence or a failed install, with its evidence.

Create a new plugin only when no existing one fits, and only when you would want to install it independently of the others.
A plugin is the unit of installation and of context cost — every enabled plugin's skill descriptions load on every turn.
Two skills that are always wanted together belong in one plugin; a skill you would want in only one project belongs in its own.

When you add a plugin you must also add its entry to `.claude-plugin/marketplace.json`, or it will not be installable.

---

## Skill File Structure

A skill is a directory under `<plugin>/skills/` containing a `SKILL.md` with YAML frontmatter:

```markdown
---
name: <slug>
description: <one or two sentences with the trigger words the loader will match on>
allowed-tools: Read Grep Bash(git *)
---

<skill body — instructions, phases, references>
```

Frontmatter rules:

- `name` — the slug, matching the directory name.
  Must be ≤ 64 characters, lowercase letters / digits / hyphens, no leading or trailing hyphen, no consecutive hyphens.
  Always set it explicitly; without it the invocation name falls back to the install directory name, which is unstable across updates.
- `description` — drives auto-loading.
  Pack it with the verbs and nouns you would actually say when the skill should fire.
  Must be ≤ 1,024 characters.
- `allowed-tools` — Anthropic syntax, space-separated: `Bash(git *)`, not `Bash(git:*)`.
- `when_to_use`, `argument-hint`, `disable-model-invocation`, `model`, `effort`, `paths`, `hooks` — all optional, all inline.

Everything goes in the one file.
There is no `.harness/` split any more; Claude Code reads `SKILL.md` frontmatter directly and performs no merge.

Supporting assets — `references/`, `scripts/`, `assets/` — sit beside `SKILL.md` inside the skill directory and travel with it.
Reference bundled files from the skill body with `${CLAUDE_PLUGIN_ROOT}` when a command needs an absolute path.

---

## Agent File Structure

An agent is a single Markdown file directly under `<plugin>/agents/`:

```markdown
---
name: researcher
description: <what it does, when to use it proactively, and its trigger phrases>
tools: WebSearch, WebFetch, Read, Write
model: sonnet
color: blue
---

<system prompt>
```

Agents are namespaced like skills — the file above is `research:researcher` in the `@`-mention typeahead.
`tools` is comma-separated here, unlike a skill's space-separated `allowed-tools`.

Refer to an agent by its **namespaced** name everywhere a skill body tells Claude to spawn it — "Spawn a `research:verifier` agent", never a bare `verifier`.
The bare slug is what the agents were called before they moved into plugins, and it is not the address any more.

**`hooks`, `mcpServers`, `permissionMode` and `initialPrompt` are silently ignored on a plugin agent.**
No validator warns you, because ignored is not the same as invalid.
Put hooks in `<plugin>/hooks/hooks.json` and MCP servers in `<plugin>/.mcp.json`; for `permissionMode` there is no plugin-level equivalent, so express the restriction through `tools` instead.
An agent that must not write is one with no write tool in its `tools` list — not one carrying `permissionMode: plan`.

---

## Plugin Manifest

Each plugin needs `<plugin>/.claude-plugin/plugin.json`:

```json
{
  "$schema": "https://json.schemastore.org/claude-code-plugin-manifest.json",
  "name": "git",
  "description": "Thorough Git workflows — …",
  "author": { "name": "Carel van Niekerk", "email": "code@carelvniekerk.com" },
  "homepage": "https://github.com/carelvniekerk/agentic-skills",
  "repository": "https://github.com/carelvniekerk/agentic-skills",
  "license": "MIT",
  "keywords": ["git", "commit", "pull-request"]
}
```

`name` must match the directory name and the marketplace entry.
The `skills/` and `agents/` directories are discovered automatically — do not list them unless they live somewhere non-standard.

**`version` is deliberately omitted.**
With no version set, Claude Code falls back to the git commit SHA, so every push propagates to installed copies on the next update.
Adding an explicit `version` pins the plugin to that string and installs stop updating until you bump it.
`claude plugin validate` warns about the missing field; that warning is expected and intentional here.

---

## Antigravity

`meta` also installs in Google Antigravity, and is the only plugin that does so far.
A plugin for both carries `.antigravity-plugin/plugin.json` with a `version` beside `.claude-plugin/plugin.json`, and Antigravity reads the former.
Its skills state the frontmatter of both harnesses, `disable-slash-command` and `disable-model-invocation` included, so that either behaves as intended.
Antigravity has no custom marketplaces, so `.agents/plugins.json` is its catalogue for this repository: a session opened here loads the plugins named in `include_only` straight from `plugins/`.
Add a plugin there once it works in Antigravity.
For every project, the global `~/.gemini/config/plugins.json` (chezmoi-managed) can point at `~/.claude/plugins/marketplaces/agentic-skills/plugins`, which Claude Code keeps up to date.
Always name the plugins in `include_only`, because a plugin still loaded with an empty list.
Validate with `agy plugin validate plugins/<name>`.
Antigravity records which plugins are on in `~/.gemini/config/config.json` under `plugins`, and installed copies in `~/.gemini/config/import_manifest.json`.
Do not install a Claude-only plugin into Antigravity: the conversion reports success while hooks and agents change behaviour or drop out.

---

## Bundled MCP Servers

A plugin may ship an MCP server in `<plugin>/.mcp.json` at the plugin root.
`hf` is the example here, registering the official Hugging Face server (`orchestration` and `atuin` ship local stdio servers, and `granola` ships a hosted http server with OAuth too):

```json
{
  "mcpServers": {
    "huggingface": { "type": "http", "url": "https://huggingface.co/mcp?login" }
  }
}
```

Three things about this are easy to get wrong.

**Tool names carry both the plugin and the server key.**
The full form is `mcp__plugin_<plugin>_<server>__<tool>` — so `hf_fs` on the server above is `mcp__plugin_hf_huggingface__hf_fs`, not `mcp__huggingface__hf_fs`.
That is the name a skill's `allowed-tools` must use.

**Omit `Authorization` when the server supports OAuth.**
A header the server rejects makes Claude Code report the connection as failed rather than falling back to the OAuth flow, so a bundled `Bearer ${SOME_TOKEN}` that is unset or stale is worse than no header at all.
With no header, `claude mcp login <server>` or `/mcp` runs the browser flow.

**A bundled server can shadow a claude.ai connector.**
Plugin servers and connectors are matched by *endpoint*, not by name, and plugin servers outrank connectors.
Bundling a URL a user already has connected through claude.ai therefore replaces it rather than duplicating it — which also changes the tool prefix out from under any skill that hard-codes `mcp__claude_ai_*`.
A skill that must work either way should list both prefixes in `allowed-tools` and refer to tools by their unqualified names in the body.

Never assume a remote server's tool list is fixed.
The Hugging Face server, for one, resolves its tool set per account, so write skills to degrade to a documented fallback rather than to fail when a tool is absent.

---

## Marketplace Catalogue

`.claude-plugin/marketplace.json` at the repo root lists every plugin.
Each `source` is a path from the **repository root**, so it carries the `./plugins/` prefix in full:

```json
{
  "name": "agentic-skills",
  "owner": { "name": "Carel van Niekerk" },
  "plugins": [
    { "name": "git", "source": "./plugins/git", "category": "workflow", "tags": ["git", "commit"] }
  ]
}
```

Relative sources keep every plugin inside this one repository.
That is what makes the marketplace work from a private repo and avoids a second repository per plugin.

**Do not set `metadata.pluginRoot`.**
It is documented as a base directory prepended to relative sources, letting you write `"source": "git"` instead of `"source": "./plugins/git"` — but the manifest schema rejects a source that does not start with `./`, so the abbreviated form it enables is not actually valid.
Any source that *is* valid resolves against the repository root and ignores `pluginRoot` entirely.
Setting both is what breaks installs: the catalogue looks right, `claude plugin validate` passes, and every install then fails with `Source path does not exist: …/agentic-skills/git`.

That failure mode is worth remembering: **`claude plugin validate` does not check that a `source` path exists.**
It validates schema, not resolution, so a catalogue can pass every validator here and still be uninstallable.
The only real test is an install.

Run both validators before committing:

```bash
claude plugin validate .                 # the marketplace manifest
claude plugin validate plugins/<name>    # a plugin manifest
claude plugin validate plugins/<name>/skills   # the skill files themselves
```

---

## Pre-commit

`pre-commit install` wires up the hooks in `.pre-commit-config.yaml`.
They run the three `claude plugin validate` invocations above automatically, alongside whitespace, JSON, and spelling checks.

`plugin-acceptance` runs `tests/acceptance.sh` for each plugin a commit touches, apart from changes under `evals/`.
A plugin without that script is skipped.
`code-projects` takes about 22 seconds, and the other suites take 6 seconds or less.

`ruff-check`, `ruff-format` and `ty-check` run on the Python hook scripts under `plugins/*/hooks`.
`ruff.toml` pins `target-version = "py314"` to match the `requires-python = ">=3.14"` floor in the scripts' PEP 723 header.
The target must never exceed that floor, because a newer one could make ruff emit syntax the oldest accepted interpreter rejects.
It also restricts ruff to `.py` files, and the two ruff hooks set `types_or: [python, pyi]`, because ruff 0.17 formats Python snippets inside Markdown and would rewrite the deliberately broken ones in the eval prompts.
A project `ruff.toml` replaces the global `~/.config/ruff/ruff.toml` rather than extending it, so the rule selection is repeated there.

`markdownlint-cli2` runs in report-only mode, configured by `.markdownlint-cli2.jsonc`.
Never add `--fix` to the hook.
The config disables rules one by one, so a rule added in a new markdownlint release is on by default, and its fixer would rewrite skill bodies without anyone reading the change.
That has happened once: MD029 renumbered every contents entry in two research skills to "1.".
Fix what the hook reports by hand.
Most of its default rule set is switched off, because it assumes soft-wrapped prose and would fight the semantic-line-break convention on every line.
What stays on catches genuine breakage rather than style: dead in-document anchor links, unbalanced code fences, repeated sibling headings, stray blank lines.
That is not hypothetical — enabling it surfaced five unbalanced fences in the `hf` skill that had been silently swallowing about 250 lines of its body.

If a rule starts fighting you rather than helping, switch it off in `.markdownlint-cli2.jsonc` with a comment saying why.
Do not suppress a finding inline unless it is genuinely a one-off false positive.

---

## Authoring Conventions

### Semantic line breaks (one sentence per line)

In the **source markdown**, every sentence sits on its own line.
A markdown renderer collapses consecutive non-blank lines within a paragraph into one rendered line, so the visual output is identical to a soft-wrapped paragraph.
The benefit is in `git diff`: editing a single sentence produces a one-line diff instead of a re-flowed paragraph.

Keep this in mind when **writing** skills — type each sentence on a new line as you go.
Do not rely on a script or post-processing tool to do it for you.
The convention is yours to maintain by hand.

Within a list item, the same rule applies: the bullet marker stays on the first line, and continuation sentences sit on subsequent unindented lines.
A blank line ends the paragraph or list item.

```markdown
- This is one bullet.
The bullet continues here, still in the same item.
And this third sentence is also in the same bullet.

- This is the next bullet.
```

### Style and tone

- Address the agent directly ("You are a meticulous commit assistant.").
- Lead with intent, then enumerate phases or steps.
- Use phase tables / numbered phases when the workflow is strictly ordered.
- Use bullet lists for unordered options or considerations.
- Prefer short, instructional sentences over long explanatory ones.
- Avoid filler ("It is important to note that…") — state the rule directly.

### Code in skill bodies

Use fenced code blocks for commands the skill should run.
Prefer triple-backtick fences with a language tag (` ```bash `, ` ```python `).
If the skill needs to **document** a Markdown template that itself contains code blocks, use four-backtick outer fences (` ```` `) so the inner three-backtick fences nest correctly.

### Co-authored-by trailers

When a skill's commit-message templates include a `Co-Authored-By` line, keep it **model-agnostic**:

```
Co-Authored-By: Claude <noreply@anthropic.com>
```

Name the assistant platform, never a specific model version (`Claude Sonnet 4.6`, `Opus 5`).
The harness rotates models, and a hard-coded string drifts away from reality within weeks.

### Strict prohibitions

If the skill is about Git or any external action, finish with a "Strict Prohibitions" table that lists hooks-bypassing flags, destructive flags, force-push patterns, and credential leaks.
This is the safety contract.

---

## Authoring Meta-Skills

Four skills in the `meta` plugin automate the authoring of new Claude Code primitives and instruction files.
Use them whenever you create or refine the corresponding artefact instead of writing the file from scratch:

| Skill                | For authoring                                                                                                                           |
| -------------------- | --------------------------------------------------------------------------------------------------------------------------------------- |
| `create-skill`       | A new `SKILL.md` — any skill under `plugins/<plugin>/skills/`, or a skill bundled inside a plugin.                                       |
| `create-hook`        | A hook entry — `settings.json`, plugin `hooks/hooks.json`, or skill/agent frontmatter `hooks:` field.                                    |
| `create-agent`       | A subagent definition under `plugins/<plugin>/agents/`.                                                                                  |
| `create-instructions` | A `CLAUDE.md` or `CLAUDE.local.md` at any level, and the `.claude/rules/` directory: new files, audits and propose-only restructures. |

These meta-skills are aware of each other.
When a job needs more than one primitive — a skill that bundles a hook, an agent with preloaded skills, a hook scoped to a specific subagent — each delegates to its sibling via the `Skill` tool rather than reimplementing the workflow inline.
Outside a marketplace repository (no `.claude-plugin/marketplace.json` at the root) they default to personal or project scope instead of the `plugins/` layout.

---

## Adding a Skill — Checklist

1. Pick the plugin whose primary function matches, or create a new one (see below).
2. Create `plugins/<plugin>/skills/<slug>/SKILL.md` with complete frontmatter — `name`, `description`, and whatever Claude extensions the skill needs.
3. Invoke the `create-skill` meta-skill (or `/meta:create-skill`) and let it drive the draft → test → review loop.
4. Draft the body in **semantic line breaks** as you type.
5. Put supporting assets in `references/`, `scripts/`, or `assets/` beside `SKILL.md`.
6. If the skill runs commands, finish with a Strict Prohibitions table.
7. Validate: `claude plugin validate plugins/<plugin>/skills`.
8. Smoke-test it loads: `claude --plugin-dir plugins/<plugin>`, then invoke `/<plugin>:<slug>`.
9. Update `README.md` if the plugin's contents table changed.

## Adding an Agent — Checklist

1. Pick the plugin it belongs to, the same one as the skills that will delegate to it.
2. Create `plugins/<plugin>/agents/<slug>.md` with `name`, `description`, an explicit `tools` list, `model` and optionally `color`, plus the system prompt as the body.
The body states what the agent returns and what it leaves out.
Do not set `hooks`, `mcpServers`, `permissionMode` or `initialPrompt`, because a plugin agent ignores all four.
3. Invoke the `create-agent` meta-skill (or `/meta:create-agent`) and let it drive the draft, evaluate and iterate loop.
4. Validate: `claude plugin validate plugins/<plugin>/agents`.
5. Smoke-test: `claude --plugin-dir plugins/<plugin>`, check that `<plugin>:<slug>` appears in the `@` typeahead, then give a realistic prompt that does not name the agent and confirm Claude delegates to it.
6. Measure delegation with `claude plugin eval`: list `Agent` in the case's `allowed_tools`, grade with a `tool_used` grader on `Agent` whose `input_match` matches `"subagent_type"`, and add one near-miss case that must not delegate.
7. Refer to the agent as `<plugin>:<slug>` in every skill that delegates to it.

## Evaluating a plugin that has dependencies

`claude plugin eval <plugin-dir>` loads a path target without its dependencies.
The trace's init event then carries `plugin_errors` with `dependency-unsatisfied`, no skill loads, and every trigger case fails in both arms with a delta of 0, which looks like a bad description and is not.
Measured on 2026-11-20 with `implement` listing only `orchestration`.
Evaluate a copy with the dependencies removed, and treat the result as a trigger and near-miss measurement only, because the copy cannot show that the dependencies resolve:

```bash
rsync -a --exclude evals/results plugins/<name>/ "$TMPDIR/evalcopy/<name>/"
jq 'del(.dependencies)' plugins/<name>/.claude-plugin/plugin.json > "$TMPDIR/p.json"
mv "$TMPDIR/p.json" "$TMPDIR/evalcopy/<name>/.claude-plugin/plugin.json"
claude plugin eval "$TMPDIR/evalcopy/<name>" --no-publish --trust-plugin --max-cost-usd <usd>
```

Check `plugin_errors` in a kept trace (`--keep-temp`) before you trust a run where every trigger case fails.
Installing `<name>@agentic-skills` resolves the dependencies, but evaluates the installed copy and not the working tree.

---

## Adding a Plugin — Checklist

1. `mkdir -p plugins/<name>/{.claude-plugin,skills}`.
2. Write `plugins/<name>/.claude-plugin/plugin.json` — no `version` field.
3. Add the entry to `.claude-plugin/marketplace.json` with `"source": "./plugins/<name>"` — the path is from the repository root, not from `plugins/`.
4. Validate both: `claude plugin validate .` and `claude plugin validate plugins/<name>`.
5. Confirm it actually installs, because step 4 does not check that the `source` path resolves:
   `claude plugin marketplace add ./ && claude plugin install <name>@agentic-skills --scope local`.
6. Add a row to the plugin table in this file and in `README.md`.

No build step.
No generated files.
Everything is hand-edited markdown and JSON.

---

## What Not to Do

- Do not put `skills/`, `agents/`, or `hooks/` inside `.claude-plugin/`.
  Only `plugin.json` goes there; everything else sits at the plugin root.
- Do not reintroduce a `.harness/` directory.
  Claude Code reads `SKILL.md` frontmatter directly and merges nothing.
  The split existed to serve Codex and Copilot, which this repo no longer targets.
- Do not add a `version` field to a plugin manifest unless you intend to hand-bump it on every change.
  The git SHA fallback is what keeps installs current.
- Do not reference files outside a plugin's own directory with `../`.
  Installed plugins are copied into `~/.claude/plugins/cache/`, and anything outside the plugin root is left behind.
  Use symlinks if two plugins genuinely must share a file.
- Do not create a plugin per skill.
  Each enabled plugin costs context on every turn; group skills you would install together.
- Do not reflow paragraphs into long single lines in the source.
  Sentence-per-line is the convention; long lines defeat the diff benefit.
- Do not write a script to enforce semantic line breaks.
  The rule is small, easy to follow by hand, and unambiguous when you author skills sentence-by-sentence.
- Do not bake model versions into commit-message templates.
- Do not skip the prohibitions table for skills that touch Git, the filesystem, or remote services.
- Do not leave `${CLAUDE_PLUGIN_ROOT}` unquoted in a `hooks.json` command.
Wrap it in double quotes, as in `"\"${CLAUDE_PLUGIN_ROOT}/hooks/<script>.sh\""`, or use the exec form with an `args` array, because a plugin path with a space splits an unquoted command into several words and `claude plugin validate` warns about it.
