# Antigravity hooks

Read this when the target is Antigravity, or both harnesses.
Everything here comes from <https://antigravity.google/docs/hooks.md> and the reference bundled with Antigravity, checked on 2026-12-24 against `agy` 1.6.3.
Antigravity changes quickly, so check the page again before relying on a detail.

## Contents

- What this replaces
- Locations
- File format
- Events
- Tool names
- Input and output
- Failure behaviour
- One hook for both harnesses
- Testing

## What this replaces

| In `SKILL.md` | In Antigravity |
| --- | --- |
| `exit 2` blocks | Any non-zero exit is logged and the call **proceeds**. Block with exit 0 and `{"decision": "deny"}` |
| `hookSpecificOutput.permissionDecision` | Top-level `decision` |
| `.tool_name` and `.tool_input.command` | `.toolCall.name` and `.toolCall.args.CommandLine` |
| `stop_hook_active` | `continuationActive` |
| `hooks/hooks.json` with a top-level `hooks` key | `hooks.json` at the plugin root, keyed by hook name |
| `args` exec form and `CLAUDE_PLUGIN_ROOT` | A single `command` string with a path relative to the folder holding `hooks.json` |
| The prohibition on a guard that exits 0 on error | Exit 0 with a `deny` on error. Exiting 0 silently is still prohibited |
| `claude plugin validate` | `agy plugin validate` |
| `http`, `mcp_tool`, `prompt` and `agent` handlers, `if`, `async` | Only `type: "command"`, always synchronous |
| `UserPromptSubmit` and the other Claude Code events | Six events, listed below |

## Locations

| Path | Scope |
| --- | --- |
| `.agents/hooks.json` | Workspace, blocked until the folder is trusted |
| `~/.gemini/config/hooks.json` | All projects |
| `<plugin>/hooks.json` | Wherever the plugin is enabled |

A native plugin never loads `hooks/hooks.json`.
`agy plugin install` of a Claude Code plugin converts its hooks, but it drops `args`, skips non-command handlers and leaves the scripts reading Claude Code's payload, so a converted guard can allow everything.
Write the Antigravity file by hand.

## File format

```json
{
  "guard-push": {
    "enabled": true,
    "PreToolUse": [
      {
        "matcher": "run_command",
        "hooks": [
          { "type": "command", "command": "./scripts/guard-push.sh antigravity", "timeout": 30 }
        ]
      }
    ],
    "Stop": [
      { "type": "command", "command": "./scripts/check-done.sh" }
    ]
  }
}
```

- The top-level keys are names you choose.
- `PreToolUse` and `PostToolUse` take matcher groups.
- `SessionStart`, `PreInvocation`, `PostInvocation` and `Stop` take a flat list of handlers, and wrapping them in a matcher group makes the file fail validation.
- `timeout` is in seconds and defaults to 30.
- The command runs through `sh -c` (`cmd /c` on Windows) in the folder that holds `hooks.json`.
- Put plugin scripts in `scripts/`, the only folder the Marketplace promises to keep executable, because a guard that cannot run fails open.
- Plugin hooks get `PLUGIN_ROOT` and `PLUGIN_DATA` as environment variables.

## Events

| Event | Fires | Output it reads |
| --- | --- | --- |
| `SessionStart` | Once per new conversation | `injectSteps` |
| `PreToolUse` | Before a tool runs | `decision`, `reason`, `overwrite`, `permissionOverrides` |
| `PostToolUse` | After a tool completes | `{}` or `overwriteResult` |
| `PreInvocation` | Before every model call | `injectSteps`, `terminationBehavior: "terminate"` |
| `PostInvocation` | After each model call | `injectSteps`, `terminationBehavior: "force_continue"` or `"terminate"` |
| `Stop` | When the loop ends | `decision: "continue"` with `reason` |

`PreInvocation` fires before every model call, so gate a once-per-turn reminder on `invocationNum == 0`.
An `injectSteps` entry takes the form `{"systemMessage": {"systemMessage": "..."}}` or `{"userMessage": "..."}`.

## Tool names

Matchers are regular expressions compared with the tool name as it is, and `""` or `*` matches every tool.

| Purpose | Name | Main arguments |
| --- | --- | --- |
| Read a file | `read_file` | `Path` |
| Write a file | `write_file` | `Path`, `Content` |
| Edit a file | `edit_file` | `Path`, `Target`, `Replacement` |
| Shell | `run_command` | `CommandLine` |
| Web search | `search_web` | `query` |
| MCP | `call_mcp_tool`, or `mcp_<server>_<tool>` for eager tools | `ServerName`, `ToolName`, `Arguments` |
| Subagents | `invoke_subagent`, `define_subagent`, `send_message`, `manage_subagents` | |

Retired names such as `write_to_file` and `view_file` match nothing.

## Input and output

The payload is camelCase JSON on stdin.
Every event carries `conversationId`, `workspacePaths`, `transcriptPath`, `artifactDirectoryPath`, `modelName`, `hookEventName` and `cwd`.
`cwd` is the agent's working directory, not the folder the hook runs in.

```json
{
  "toolCall": { "id": "toolu_01", "name": "run_command", "args": { "CommandLine": "git push" } },
  "stepIdx": 19,
  "hookEventName": "PreToolUse",
  "cwd": "/path/to/workspace"
}
```

`PreToolUse` decisions are `allow` (the default), `auto_approve`, `deny`, `ask`, `force_ask` and `deny_unless_prior_grant`.
Print no key the event does not list, because Antigravity parses the output strictly.

## Failure behaviour

A missing script, a non-zero exit, a timeout, invalid JSON or an unknown decision is logged and the call goes ahead.
This holds for user, workspace and plugin hooks, and only organisation-managed hooks fail closed.
A safety gate must therefore catch its own errors and missing dependencies, exit 0 and print a `deny`.
Say plainly in the report that a timeout still allows the call.

## One hook for both harnesses

Ship `hooks/hooks.json` for Claude Code and root `hooks.json` for Antigravity, both calling one script in `scripts/`.
Each file passes the harness as an argument, because a script that guesses it from the input guesses wrong when the input is what broke.

```bash
#!/usr/bin/env bash
# PreToolUse guard. Usage: guard-push.sh claude|antigravity
# No set -e: an error must end in a deny, never in a silent exit.
set -uo pipefail

harness=${1:-}

deny() {
  if [[ "$harness" == antigravity ]]; then
    printf '{"decision": "deny", "reason": "%s"}\n' "$1"
    exit 0
  fi
  printf '%s\n' "$1" >&2
  exit 2
}

case "$harness" in
  claude) field='.tool_input.command' ;;
  antigravity) field='.toolCall.args.CommandLine' ;;
  *) deny "The hook was started without a harness argument." ;;
esac

input=$(cat)
command -v jq >/dev/null || deny "jq is missing, so the command could not be checked."
cmd=$(jq -er "$field" <<<"$input" 2>/dev/null) || deny "The hook input could not be read."

# git, then any options and their values, then push.
push='(^|[;&|(/[:space:]])git([[:space:]]+-[^[:space:]]+([[:space:]]+[^-[:space:]][^[:space:]]*)?)*[[:space:]]+push([[:space:];&|)]|$)'
[[ "$cmd" =~ $push ]] && deny "Pushing is left to the user."

[[ "$harness" == antigravity ]] && echo '{}'
exit 0
```

The pattern is a starting point: it misses a push inside quotes, such as `sh -c 'git push'`, so list the forms that matter as deny cases.
Keep the reason free of quotes and backslashes, or build the JSON with `jq -n --arg`.
Claude Code calls it as `"\"${CLAUDE_PLUGIN_ROOT}/scripts/guard-push.sh\" claude"` with the matcher `Bash`, and Antigravity as `./scripts/guard-push.sh antigravity` with `run_command`.
An unknown argument denies in Claude Code's form, which the Antigravity test reports as a failure.

## Testing

1. Copy `assets/acceptance-template-antigravity.sh` from this skill's folder to `<plugin>/tests/acceptance-antigravity.sh`.
Set `HOOK` and `HOOK_ARGS` in it.
For a project or user hook, set `PLUGIN` to the folder that holds `hooks.json`.
In a dual plugin, call it from the plugin's main test script if it has one.
2. Run `agy plugin validate <plugin>`, which checks the file's shape and not what the script does.
It needs a `plugin.json`, so for a project or user hook copy `hooks.json` into a temporary folder that has one.
3. In a session, run `/hooks` to confirm the hook is listed, then trigger it once with an input it should block and once with one it should not.

Report step 3 as not run if no signed-in Antigravity session is available.
