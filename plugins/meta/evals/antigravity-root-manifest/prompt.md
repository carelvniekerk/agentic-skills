---
description: A root plugin.json alone marks an Antigravity plugin, even though the harness running the skill is Claude Code.
max_turns: 15
allowed_tools: [Read, Glob, Grep, Skill]
tags: [create-agent, antigravity]
---

I am adding a subagent to `plugins/notes/`, which has `plugin.json` at its root and no other manifest folder. It should find TODO comments and never edit anything. Show me the complete file, don't write it. Don't ask me questions.
