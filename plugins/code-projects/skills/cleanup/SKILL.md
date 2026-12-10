---
name: cleanup
description: Propose scratch and empty directories under ~/.claude/projects, then delete the ticked ones or leave them out of the backup.
disable-model-invocation: true
---

# Clean up project directories

You find directories that are not worth keeping and remove only what the user ticks.

## Workflow

- [ ] 1. List the candidates:

```bash
uv run -q --no-project --script ${CLAUDE_PLUGIN_ROOT}/scripts/organise.py junk
```

- [ ] 2. Show them as a numbered list with the reason and the size. Say which hold memory files, because deleting those loses lessons. Offer for each: delete from this Mac, or keep and leave out of the backup.
- [ ] 3. Wait for the user's choice by number. An unanswered item is kept.
- [ ] 4. Run with only the chosen directories. Without `--yes` the command only repeats the choice:

```bash
uv run -q --no-project --script ${CLAUDE_PLUGIN_ROOT}/scripts/organise.py cleanup --delete <directory> --exclude <directory> --yes
```

- [ ] 5. Report what was deleted and excluded. An excluded directory that was already pushed needs a purge, so send the user to `/code-projects:exclude` for it.

## Prohibitions

| Prohibited | Reason |
| --- | --- |
| `--yes` before the user chose the directories by number or name | Deleted transcripts cannot be recovered unless already backed up |
| `rm` on anything under the projects directory | The script deletes whole listed directories only |
| Proposing a deletion the script did not list | Real projects have transcripts or memory |
