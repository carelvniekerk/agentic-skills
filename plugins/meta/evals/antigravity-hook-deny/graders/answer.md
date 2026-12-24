---
type: llm
weight: 3
---

PASS if the hooks file is `hooks.json` keyed by a hook name with `PreToolUse` and a matcher for `run_command`, the script reads `.toolCall.args.CommandLine`, and it blocks by printing JSON with `"decision": "deny"` and exiting 0.
FAIL if the script relies on a non-zero exit such as `exit 2` to block in Antigravity, reads `.tool_input`, returns `hookSpecificOutput`, or matches `Bash`.
