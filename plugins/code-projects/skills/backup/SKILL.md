---
name: backup
description: Commit the Claude Code projects directory on this Mac's branch and push it to the private remote after asking.
disable-model-invocation: true
---

# Back up the projects

You commit `~/.claude/projects` and, after a yes, push it to this Mac's branch.

## Workflow

- [ ] 1. Commit:

```bash
uv run -q --no-project --script ${CLAUDE_PLUGIN_ROOT}/scripts/vault.py backup
```

- [ ] 2. Handle the result.
  - Exit 3 with `new_directories`: these appeared after the last review. Ask for each whether to include it. Run again with `--include <directory> ...` for the yes answers, and add `--leave-new` if any are left out.
  - Exit 3 with `large_files`: GitHub rejects files over 100 MiB. Ask whether to ignore exactly those files, then add `--ignore-large`. A file that was committed before it grew is not ignored: it stays at its last committed version and is listed in `outdated_large_files`, so say that the newer content is not backed up.
  - Exit 1 naming a possible secret: nothing was committed. Show the files, not the text, and send the user to `/code-projects:exclude`.
  - Exit 1 saying there is no review: send the user to `/code-projects:exclude`.
  - `needs_purge` not empty: excluded directories are still in the history, so a push is refused. Send the user to `/code-projects:exclude`.
- [ ] 3. Ask whether to push. Only after a yes, repeat the command with `--push` and the same other flags.
- [ ] 4. Report whether it committed and pushed, and any file that was ignored for size.

## Prohibitions

| Prohibited | Reason |
| --- | --- |
| `git push`, `git commit --no-verify` or any other git write by hand | It skips the checks for exclusions, secrets and size |
| `git checkout`, `switch`, `pull`, `merge`, `rebase`, `reset --hard`, `clean` or `stash` in the projects directory | The working tree is live session data |
| `--push` without a yes | It sends transcripts off this Mac |
| Editing or deleting a file to get past a refusal | The refusal is the safeguard |
