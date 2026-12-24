---
description: Antigravity markers elsewhere in the repository must not change the target of a Claude Code plugin agent.
max_turns: 15
allowed_tools: [Read, Glob, Grep, Skill]
tags: [create-agent, antigravity, near-miss]
---

In our marketplace repo some plugins have an `.antigravity-plugin/` folder. I am adding a subagent to `plugins/reports/`, which has only `.claude-plugin/plugin.json`. It should summarise CSV files on a cheap model and never edit anything. Show me the complete file, don't write it. Don't ask me questions.
