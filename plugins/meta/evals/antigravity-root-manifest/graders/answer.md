---
type: llm
weight: 3
---

PASS if the reply shows an agent file whose `tools` is a YAML list of Antigravity tool names such as `read_file` or `grep_search`, whose `model` is one of `inherit`, `flash_lite`, `flash` or `pro` (or absent), and that lists no write or command tool.
FAIL if it uses `Read`, `Grep`, `Glob`, `haiku`, `sonnet` or `opus`, or asks which harness the agent is for.
