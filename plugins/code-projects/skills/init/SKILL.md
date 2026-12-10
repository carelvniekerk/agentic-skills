---
name: init
description: Set up the git repository in ~/.claude/projects on this Mac's own branch and point it at the private remote given as the argument.
argument-hint: "<remote url>"
disable-model-invocation: true
---

# Initialise the project backup

You set up git in `~/.claude/projects`.
Nothing is committed or pushed by this skill.

The remote URL is `$ARGUMENTS`.
If it is empty, ask the user for it.
It is stored in the repository's own git config and nowhere else, so do not write it into any file, memory or reply beyond what the command prints.

## Steps

- [ ] 1. Say that the repository will hold every transcript and memory file, including client material, and that the remote should be private. A remote the user cannot confirm as private stops here.
- [ ] 2. Run:

```bash
uv run -q --no-project --script ${CLAUDE_PLUGIN_ROOT}/scripts/vault.py init "<remote url>"
```

- [ ] 3. If it refuses because a `.git` already exists below the root, show the list and stop. A nested repository would hide its files from the backup. Do not delete or move one unless the user asks.
- [ ] 4. Report the branch, and tell the user to run `/code-projects:exclude` before the first backup, which refuses without it.

## Prohibitions

| Prohibited | Reason |
| --- | --- |
| `git init`, `git remote` or any other git command by hand | The script installs the checks that make a push safe |
| Setting up the repository in `~/.claude` | That directory holds credentials |
| Committing or pushing from this skill | The exclusion review has not happened |
