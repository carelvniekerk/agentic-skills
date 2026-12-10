---
name: retro
description: Run dreaming:retro over every Claude Code session that changed since its last retro, up to a cap, and commit the record.
argument-hint: "[maximum sessions]"
disable-model-invocation: true
---

# Retro across projects

You run one retrospective per due session, in subagents, under a cap the user sets.

## Workflow

- [ ] 1. Count what is due:

```bash
uv run -q --no-project --script ${CLAUDE_PLUGIN_ROOT}/scripts/retro_state.py due --limit 1
```

- [ ] 2. State `total_due` and what it costs. Each session is one subagent run; estimate $0.50 each [Guessing] until this skill has run once, then use what the first run cost. Take the cap from `$ARGUMENTS`, or ask. Do not start without a number and a yes.
- [ ] 3. Take the due sessions:

```bash
uv run -q --no-project --script ${CLAUDE_PLUGIN_ROOT}/scripts/retro_state.py due --limit <cap>
```

- [ ] 4. In batches of four, spawn one general-purpose subagent per session, all four in one message. Brief each one with exactly this, filling in the id:

```text
Invoke the skill dreaming:retro with the argument <session id>. Follow it. Reply with its one-line-per-finding report and nothing else, or with the line saying why it stopped.
```

- [ ] 5. After each batch, record the sessions whose subagent finished. A session that failed or stopped stays due:

```bash
uv run -q --no-project --script ${CLAUDE_PLUGIN_ROOT}/scripts/retro_state.py record <session> <session>
```

- [ ] 6. Commit the record, if `~/.claude/projects` is a backup repository. This pushes nothing:

```bash
uv run -q --no-project --script ${CLAUDE_PLUGIN_ROOT}/scripts/vault.py backup --leave-new --message "retro: run $(date +%F)"
```

- [ ] 7. Report how many sessions ran, how many failed and why, how many stay due, and that `/dreaming:dream` turns findings seen twice into proposals. If the commit was refused, say why.

## Prohibitions

| Prohibited | Reason |
| --- | --- |
| Starting without a cap and a yes | The backlog can be hundreds of billed runs |
| Reading a transcript in the main session | One transcript can fill the context |
| Recording a session whose retro did not finish | It would never be looked at again |
| Pushing from this skill | `/code-projects:backup` asks before a push |
