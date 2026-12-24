# Antigravity instruction files

Read this when the target is Antigravity, or both harnesses.
Sources are <https://antigravity.google/docs/rules.md> and tests with `agy` 1.6.3, checked on 2026-12-24.
Antigravity changes quickly, so check the page again before relying on a detail.

## Contents

- What this replaces
- Locations
- Rule frontmatter
- Limits
- Both harnesses
- Verify

## What this replaces

| In `SKILL.md` | In Antigravity |
| --- | --- |
| `CLAUDE.md` | `AGENTS.md` or `GEMINI.md`. `CLAUDE.md` is not read |
| `.claude/rules/` with `paths:` | `.agents/rules/` with `trigger:` and `globs:` |
| A plugin has no rules component | A plugin ships `rules/AGENTS.md` and `rules/*.md` |
| A subdirectory `CLAUDE.md` loads lazily | Files below the workspace folder are not loaded |
| `rules/` is read recursively | Only direct children, unless `.agents/rules.json` registers more |
| `/memory`, `/context`, `claude --debug` | No equivalent for these checks, so ask the user what the agent sees |

## Locations

| Path | Loads |
| --- | --- |
| `AGENTS.md`, `GEMINI.md` | From the workspace folder up to the repository root, always |
| `.agents/rules/*.md` | The same walk, by `trigger` |
| `~/.gemini/AGENTS.md`, `~/.gemini/config/AGENTS.md` | Every project |
| `~/.gemini/config/rules/*.md` | Every project, by `trigger` |
| `<plugin>/rules/` | While the plugin is enabled |

Files under `~/.gemini/` may be chezmoi destination files, so check before editing them.

## Rule frontmatter

`AGENTS.md` and `GEMINI.md` need none.
Every other file in `rules/` needs it, and a file with no `trigger` or a misspelt one is discarded.

```yaml
---
trigger: glob              # always_on | model_decision | glob | manual
description: "..."         # required for model_decision
globs: "*.py, *.pyi"       # required for glob, one comma-separated string
---
```

A YAML list for `globs`, or Claude Code's `paths:` without `trigger:`, fails validation.
The CLI does not support `manual` mentions.

## Limits

- Each file is cut at 24,000 bytes, counted after `@[label](path)` includes are expanded.
- Always-on and global rules share 20,000 tokens, and the rest are reduced to a path and description.

## Both harnesses

Keep one source for shared text.
`CLAUDE.md` can hold `@AGENTS.md`, which Claude Code expands, with anything Claude-only below it.
A path-scoped rule needs one file in `.claude/rules/` and one in `.agents/rules/`, because the frontmatter differs.
Say which text is duplicated, so that the user can decide whether to generate one file from the other.

## Verify

For a plugin, run `agy plugin validate <plugin>`.
For project and global files nothing validates them, so check `trigger` and `globs` by eye and ask the user to confirm in a session that the rule applies.
