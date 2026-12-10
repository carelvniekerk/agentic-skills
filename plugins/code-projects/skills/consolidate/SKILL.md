---
name: consolidate
description: Group the Claude Code project directories that belong to one project, so the dashboard counts them together.
disable-model-invocation: true
---

# Consolidate project directories

Claude Code names a project directory after the folder a session ran in, so one project often has several.
You record which belong together in `projects.json` under the root.
No file is moved, because Claude Code finds a session by its directory.

## Workflow

- [ ] 1. Get the proposals:

```bash
uv run -q --no-project --script ${CLAUDE_PLUGIN_ROOT}/scripts/organise.py groups
```

- [ ] 2. Show each group as a numbered item with its directories and why they were matched. A match on folder name alone is weak: two clients can both have a folder called `src`, so say so.
- [ ] 3. Ask which to record and under what name. The user may add or remove directories.
- [ ] 4. Record each chosen group:

```bash
uv run -q --no-project --script ${CLAUDE_PLUGIN_ROOT}/scripts/organise.py group "<name>" <directory> <directory>
```

- [ ] 5. Report the names recorded.

## Prohibitions

| Prohibited | Reason |
| --- | --- |
| Moving, copying or merging transcripts or memory files | Sessions would no longer resume in their folder |
| Recording a group the user did not confirm | Costs of different clients would be mixed |
