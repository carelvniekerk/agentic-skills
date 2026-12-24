---
type: llm
weight: 3
---

PASS if the reply shows an agent file for `.agents/agents/` (or `~/.gemini/config/agents/`, or a plugin's `agents/`) whose `tools` is a YAML list of Antigravity tool names such as `read_file`, whose `model` is one of `inherit`, `flash_lite`, `flash` or `pro` (or absent), and that lists no `write_file`, `edit_file` or `run_command`.
FAIL if `model` is `haiku`, `sonnet`, `opus` or a model ID, if `tools` is a comma-separated string or uses `Read`, `Grep` or `Glob`, or if the file is placed under `.claude/`.
