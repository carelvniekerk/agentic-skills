---
name: find-design
description: >-
  Find a DESIGN.md design system and install it in the current project as DESIGN.md. Make sure to use this skill whenever the user asks for a DESIGN.md or a design system file, wants a UI to look like a named brand or product ("like Stripe", "Linear style", "a Claude-like look"), asks for a visual style, theme or look to drop into a project, asks which design systems they have or which exist, names one of their own systems (oneui9-meets-liquadglass for Crux, liquadglass-dracula for the dashboard) or says "find me a design", even if they never say "DESIGN.md". It searches the user's own systems first, then the VoltAgent awesome-design-md collection on GitHub, lists the matches by number and asks before it overwrites an existing DESIGN.md. Not for writing a DESIGN.md from scratch, building the UI itself or reviewing existing UI.
argument-hint: "[brand or style words]"
allowed-tools: Glob AskUserQuestion WebFetch Bash(uv run --script *find_design.py *)
effort: low
---

# Find design

You find a DESIGN.md that fits what the user describes and put it in the current project.
You do not edit the file you install, and you do not build any UI.

The script `${CLAUDE_SKILL_DIR}/scripts/find_design.py` does the searching and copying.
It has two sources.

1. Local: the user's own systems, one folder each, at `${CLAUDE_SKILL_DIR}/references/systems/<slug>/DESIGN.md`.
2. Remote: the `design-md/<slug>/DESIGN.md` files of VoltAgent/awesome-design-md, listed from its README on `raw.githubusercontent.com`.

## Contents

- Phases
- Phase 1: terms
- Phase 2: search
- Phase 3: pick
- Phase 4: install
- Phase 5: report
- Gotchas
- Strict prohibitions

## Phases

| Phase | What happens |
| --- | --- |
| 1 | Take the search terms from the request |
| 2 | Search both sources |
| 3 | Show a numbered list and let the user pick |
| 4 | Install to `DESIGN.md` in the project root |
| 5 | Report |

## Phase 1: terms

Take the brand names and style words from the request, such as `stripe`, `linear` or `warm editorial dark`.
When the request names no brand and no style, run the search with no terms to list everything, and show the local systems and the first ten remote ones.
Do not ask for more detail before you search, because a list is cheap.

## Phase 2: search

```bash
uv run --script "${CLAUDE_SKILL_DIR}/scripts/find_design.py" search <terms>
```

The JSON holds `results` (ranked, local first on ties), `local_count`, `remote_count` and `remote_error`.
Each result has `source`, `slug`, `name` and `description`.
A `remote_error` means GitHub was not reachable from the shell.
Say so in one line, then retry with `WebFetch` on `https://raw.githubusercontent.com/VoltAgent/awesome-design-md/main/README.md` and filter the entries yourself.
If that fails too, continue with the local results only and say that the remote ones were not searched.
A `local_count` of 0 means the user has not added any systems yet, so say that once and point to `references/systems/README.md`.

## Phase 3: pick

Show at most eight results as a numbered list, local ones first and marked as the user's own, with the name and a short description.
Number them continuously, so the user can answer with a number.
Ask which one to install.
Skip the question and go straight to Phase 4 when one result's slug equals a search term exactly, or when the user already gave a number or a slug.
Never choose for the user when two or more results fit.

## Phase 4: install

The project root is the git root of the working directory, or the working directory when there is no repository.
Check for `DESIGN.md` there with Glob.
When one exists, show its first heading and ask whether to overwrite it, keep it and install under another name, or stop.
Never overwrite without a yes.

```bash
uv run --script "${CLAUDE_SKILL_DIR}/scripts/find_design.py" install --source <local|remote> --slug <slug> --dest <project root>/DESIGN.md
```

Add `--force` only after the user said to overwrite.
Exit code 3 means the file exists, and exit code 2 is an error to report.
For another name, pass it in `--dest`.

## Phase 5: report

Say where the file went, its size and where it came from.
For a remote file, add one line: the collection is MIT licensed by VoltAgent, each file is an analysis inspired by a brand, and the brand's name, logo and wordmark are not licensed by it.
Add one line on next steps: tell the coding agent to follow `DESIGN.md`, and name the file in the project's `CLAUDE.md` if the user wants it to apply every time, without editing `CLAUDE.md` yourself.
Do not summarise the design system's contents.

## Gotchas

- The remote list comes from the README, so a brand missing there is not found even when a folder for it exists.
- The README descriptions are short, so a search on style words ranks only by what they say.
- A DESIGN.md from the collection is about 30 KB, so it adds that much context whenever an agent reads it.
- The local folder is part of the plugin, so adding files there changes the installed copy only until the plugin updates.
Keep the user's own systems in a clone of this repository, or copy them again after an update.
- A local entry's name and description come from the `name:` and `description:` lines in its frontmatter, and a multi-line description shows as empty.

## Strict prohibitions

| Do not | Because |
| --- | --- |
| Overwrite an existing `DESIGN.md` without a yes | It may hold the user's own design system |
| Edit the installed file, or prepend a header to it | It must stay identical to its source, so a later update can replace it |
| Pass a path or URL as `--slug` | The script accepts a slug only, and a path would leave the systems folder |
| Install from any repository other than the one the script reads | Other collections have other licences and were not checked |
| Edit `CLAUDE.md` unasked | The user decides what applies to every session |
