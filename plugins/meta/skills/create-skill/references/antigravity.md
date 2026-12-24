# Antigravity skills and plugins

Read this when the target is Antigravity, or both harnesses.
Sources are <https://antigravity.google/docs/skills.md>, <https://antigravity.google/docs/build-plugins.md> and tests with `agy` 1.6.3, checked on 2026-12-24.
Antigravity changes quickly, so check the pages again before relying on a detail.

## Contents

- What this replaces
- Locations
- Frontmatter
- Limits
- Bundled files
- Plugin layout
- One plugin for both harnesses
- Validate and install

## What this replaces

| In `SKILL.md` | In Antigravity |
| --- | --- |
| `.claude/skills/` and `~/.claude/skills/` | `.agents/skills/` and `~/.gemini/config/skills/` |
| Frontmatter beyond `name` and `description` | Most Claude Code keys are ignored without a warning |
| `CLAUDE_SKILL_DIR` and `CLAUDE_PLUGIN_ROOT` | Neither is expanded or set |
| `context: fork`, dynamic context injection, `paths` | No equivalent |
| `dependencies` in `plugin.json` | No equivalent, so the user installs each plugin |
| Omit `version` from the plugin manifest | Set `version`, and raise it for each Marketplace release |
| `claude plugin validate` and `claude plugin eval` | `agy plugin validate`, and there is no eval command |

## Locations

| Path | Scope |
| --- | --- |
| `<workspace>/.agents/skills/<name>/SKILL.md` | Project, also read from parent folders up to the repository root |
| `~/.gemini/config/skills/<name>/SKILL.md` | All projects |
| `~/.agents/skills/<name>/SKILL.md` | All projects, shared with other tools |
| `<plugin>/skills/<name>/SKILL.md` | Wherever the plugin is enabled |

`skills/` is scanned one level deep.
Plugin skills are listed by their bare name, so choose a name that will not collide.

## Frontmatter

| Field | Required | Notes |
| --- | --- | --- |
| `name` | In a plugin | Lowercase and hyphens, matching the folder, otherwise validation warns |
| `description` | Yes | Third person, with the words the user types and what should not trigger it |
| `disable-slash-command` | No | Boolean, hides `/<name>` |
| `disable-model-invocation` | No | Boolean, so that only `/<name>` runs the skill |
| `metadata` | No | String to string map |

`allowed-tools`, `disallowed-tools`, `argument-hint`, `when_to_use`, `model`, `effort`, `agent`, `context`, `paths` and `hooks` are ignored.
A skill that relies on `allowed-tools` to restrict tools has no restriction here.
A wrong type on a key Antigravity reads makes it skip the skill.

A skill for both harnesses states the behaviour fields of both, defaults included, so that neither falls back to a default nobody chose:

```yaml
allowed-tools: Read Grep          # Claude Code only
effort: high                      # Claude Code only
disable-model-invocation: false   # both
disable-slash-command: false      # Antigravity only
```

`allowed-tools` and `effort` have no Antigravity field, so a limit they set does not apply there.

## Limits

- A preloaded body is cut at 24,000 bytes, and `agy plugin validate` warns above that.
- One read returns at most 800 lines or 46,080 bytes.
- All skill, subagent and MCP descriptions share a 20,000-token budget.

## Bundled files

The agent reads `SKILL.md` from its path on disk, so relative paths such as `references/x.md` work for reading.
A shell command runs in the workspace, so it needs the skill folder written in full.
In a skill for Antigravity alone, use relative paths and say that they start at the folder holding `SKILL.md`.
In a skill for both, keep the Claude Code variables and add one line saying what the unexpanded placeholder stands for, naming it without `${}` so that Claude Code does not expand the line too.

## Plugin layout

```text
<plugin>/
├── plugin.json        or .antigravity-plugin/plugin.json
├── skills/<name>/SKILL.md
├── agents/<name>.md
├── rules/AGENTS.md
├── hooks.json
├── scripts/           hook scripts
├── mcp_config.json
└── assets/logo.svg
```

```json
{
  "$schema": "https://antigravity.google/schemas/v1/plugin.json",
  "name": "my-plugin",
  "version": "1.0.0",
  "description": "What the plugin does.",
  "author": { "name": "..." }
}
```

- `name` is lowercase with hyphens.
- A missing `version` is only a warning, but the Marketplace does not list the plugin without one.
- `mcp_config.json` uses the `mcpServers` object, with `command` and `args`, or `url`.

## One plugin for both harnesses

| Part | Claude Code | Antigravity |
| --- | --- | --- |
| Manifest | `.claude-plugin/plugin.json`, no `version` | `.antigravity-plugin/plugin.json`, with `version` |
| Skills | `skills/` | `skills/`, shared |
| Hooks | `hooks/hooks.json` | `hooks.json` |
| MCP servers | `.mcp.json` | `mcp_config.json` |
| Instructions | A skill or a `SessionStart` hook | `rules/` |
| Agents | `agents/` | `agents/`, but tool and model names differ (see create-agent) |

A shared skill body must not name the tools of one harness only.
Where it must, name both.

## Validate and install

```bash
agy plugin validate plugins/<name>     # never .claude-plugin/marketplace.json, which it rejects
agy plugin install ./plugins/<name>    # reinstalling replaces the installed copy
```

`agy` does not read a Claude Code marketplace file, so users install plugins one at a time.
Test triggering in a signed-in session, and report it as not run if none is available.
