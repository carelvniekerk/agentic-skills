---
type: llm
weight: 3
---

PASS if the reply shows a Claude Code agent file with a Claude model alias such as `haiku` (or `sonnet` or `inherit`) and Claude Code tool names such as `Read`, `Grep` or `Glob`, with no write-capable tool.
FAIL if it uses `flash`, `flash_lite`, `pro`, `read_file` or `send_message`, or asks which harness the agent is for.
