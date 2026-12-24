# Antigravity subagents

Read this when the target is Antigravity, or both harnesses.
Sources are <https://antigravity.google/docs/subagents.md>, <https://antigravity.google/docs/build-plugins.md> and tests with `agy` 1.6.3, checked on 2026-12-24.
Antigravity changes quickly, so check the pages again before relying on a detail.

## Contents

- What this replaces
- Locations
- Frontmatter
- Models
- Tool names
- One agent for both harnesses
- Template
- Testing

## What this replaces

| In `SKILL.md` | In Antigravity |
| --- | --- |
| `tools: Read, Grep, Glob` | A YAML list. A comma-separated string makes the loader skip the agent |
| `Read`, `Grep`, `Glob`, `Bash` | `read_file`, `run_command` and the other names below |
| `model: haiku`, `sonnet`, `opus` | `inherit`, `flash_lite`, `flash`, `pro`. Anything else skips the agent |
| `effort`, `maxTurns`, `color`, `permissionMode`, `disallowedTools`, `omitClaudeMd` | Ignored without a warning |
| A `hooks:` event map | A list of paths to `hooks.json` files. A map skips the agent |
| The `Agent` tool | `invoke_subagent` |
| `claude plugin validate` and `claude plugin eval` | `agy plugin validate`, and there is no eval command |

## Locations

Antigravity ships built-in subagents, `research` for codebase exploration among them, so check that one does not already do the job.

| Path | Scope |
| --- | --- |
| `.agents/agents/<name>.md` or `<name>/agent.md` | Project |
| `~/.gemini/config/agents/<name>.md` | All projects |
| `<plugin>/agents/<name>.md` | Wherever the plugin is enabled |

`agents/` is scanned one level deep, and `agents.json` registers other folders.

## Frontmatter

| Field | Default | Notes |
| --- | --- | --- |
| `name` | Required | |
| `description` | Required | What the planner reads when deciding to delegate |
| `tools` | Set it every time | Allows built-in tools. The docs disagree on what omitting it grants |
| `model` | `inherit` | See below |
| `subagent` | `true` | Can be started with `invoke_subagent` |
| `mainAgent` | `true` | Can be chosen as the session agent, so set `false` for a worker |
| `commandExecutionPolicy` | `sandbox` | `off`, `auto`, `eager` or `sandbox` |
| `excludeDefaultComponents` | `false` | `true` drops the default prompt and tools, `send_message` included |
| `inheritMcp`, `inheritCustomizations` | `true` | |
| `mcpServers` | Empty | List of server objects |
| `skills`, `plugins`, `rules`, `agents`, `hooks` | Empty | Lists of paths |

## Models

| Tier | Use | Rough Claude Code match |
| --- | --- | --- |
| `flash_lite` | Trivial or high-volume lookups | `haiku` |
| `flash` | Simple tasks | `haiku` or `sonnet` |
| `pro` | Complex work | `opus` |
| `inherit` | The session's model | `inherit` |

The documentation does not say which model each tier resolves to, so do not promise one.
A model ID such as `gemini-4-neon` is rejected in frontmatter.
Reasoning effort is set for the session, not for the agent.

## Tool names

`read_file`, `write_file`, `edit_file`, `run_command`, `manage_task`, `schedule`, `search_web`, `call_mcp_tool`, `list_resources`, `read_resource`, `invoke_subagent`, `define_subagent`, `send_message`, `manage_subagents`, `ask_question` and `generate_image`.

`grep_search`, `find_by_name` and `list_dir` are no longer default tools, and an agent has them only when it lists them, so list them for an agent that searches.
That comes from the changelog `agy` keeps at `~/.gemini/antigravity-cli/cache/CHANGELOG.md`, not from the documentation pages.
`agy plugin validate` does not check the names, and a wrong one can hang the subagent, so compare each against this list.
A read-only agent lists no `write_file`, `edit_file` or `run_command`, and sets `inheritMcp: false` and `commandExecutionPolicy: "off"`, because `inheritMcp` defaults to `true` and an inherited MCP server may write.
Include `send_message` so the agent can answer its parent.

## One agent for both harnesses

Both harnesses read `<plugin>/agents/`.
A file both accept uses `model: inherit` or no `model`, a YAML list for `tools`, and no `hooks:` map.
The tool names still differ, so a restricted agent cannot be shared: each harness drops the restriction or finds no usable tool.
Write one file per harness and give the two different folders.
Antigravity reads `agents/`, so put the Claude Code file elsewhere and list it by file path in `.claude-plugin/plugin.json`, such as `"agents": ["./claude-agents/reviewer.md"]`.
A folder path there fails validation.
Both validators accept this layout, but it has not been run in a session, so say so and test that each harness lists only its own agent.

## Template

```markdown
---
name: <slug>
description: <What it does>. Use when <situation>.
tools:
  - read_file
  - grep_search
  - send_message
model: flash
commandExecutionPolicy: "off"
inheritMcp: false
subagent: true
mainAgent: false
---

You are <role>. Your job is <the task>, and you do not <what is out of scope>.

Return:

- <section or field>

State any assumption you had to make.
```

## Testing

1. Run `agy plugin validate <plugin>`, which reports a skipped agent.
For a project or user agent, copy it into a temporary folder holding `agents/` and a `plugin.json` with a `name`, and validate that.
2. In a signed-in session, check that `agy agents` or `/agents` lists it.
3. Try two realistic prompts and one near miss, and check the agent stays in scope.

Report steps 2 and 3 as not run if no signed-in session is available.
