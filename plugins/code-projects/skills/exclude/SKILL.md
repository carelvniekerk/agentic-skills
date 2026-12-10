---
name: exclude
description: Review which Claude Code project directories go into the backup, add the others to .gitignore and delete already pushed ones from the repository history.
argument-hint: "[directory ...]"
disable-model-invocation: true
---

# Exclude projects from the backup

You help the user decide what leaves this Mac.
Everything is backed up unless the projects `.gitignore` excludes it, so this review is the only control over client material.
The user decides; you list, recommend and apply.

## Workflow

- [ ] 1. List the projects with their size, client flag and secret matches:

```bash
uv run -q --no-project --script ${CLAUDE_PLUGIN_ROOT}/scripts/vault.py list
```

- [ ] 2. Show a numbered list. Mark the ones with `client: true`. The flag only recognises a `Clients` folder in the path, so ask the user about any other project that may belong to a client. Mark every directory with secret matches, with the number of matching files and never the matched text.
- [ ] 3. Say that sending client transcripts to GitHub sends client and personal data to a hosted service, which is a DSGVO and possibly a contractual question.
- [ ] 4. Ask which directories to exclude. Add the ones in `$ARGUMENTS` if there are any. Wait for the answer.
- [ ] 5. Record the review, with no directory when the user excludes none:

```bash
uv run -q --no-project --script ${CLAUDE_PLUGIN_ROOT}/scripts/vault.py exclude <directory> <directory>
```

- [ ] 6. For each secret match in a directory that stays in, ask whether to exclude the directory or accept the match. Accept only a match the user says is not a real secret:

```bash
uv run -q --no-project --script ${CLAUDE_PLUGIN_ROOT}/scripts/vault.py accept <hash>
```

- [ ] 7. If step 5 printed `needs_purge`, follow "Purge" below.

## Purge

An excluded directory that is already in a commit stays readable in the history until it is purged, and every push is refused until then.
Show what would be removed:

```bash
uv run -q --no-project --script ${CLAUDE_PLUGIN_ROOT}/scripts/vault.py purge
```

If `partial` is not empty, only those files of their directory are removed, so name the files rather than the directory.
Then tell the user, before asking for a yes:

1. The history of this Mac's branch is rewritten and force-pushed.
2. The files stay on this Mac.
3. GitHub can still serve the old commits by hash until it collects them. For a real leak, ask GitHub support to purge them, or delete and recreate the repository.
4. A chat imported from this project on the other Mac stays there until `exclude` runs on that Mac.

Only after a clear yes:

```bash
uv run -q --no-project --script ${CLAUDE_PLUGIN_ROOT}/scripts/vault.py purge --yes
```

## Prohibitions

| Prohibited | Reason |
| --- | --- |
| `purge --yes` without a yes in this conversation to the list just shown | It rewrites history and force-pushes |
| Accepting a secret match on your own judgement | An accepted secret is pushed |
| Printing a matched secret | It would copy the secret into this transcript, which is backed up |
| Rewriting history or editing the index by hand | The script keeps the working files untouched |
