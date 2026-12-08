# Plan: writing upgrade from the external tools study

Date: 2026-12-08.
Status on 2026-12-08: Stages 1 and 2 built and uncommitted, Stage 3 not started.
Changes against the design below: no `dependencies` entry, because `research` depends on `writing` and would pull in all three third-party plugins.
The lens in `copyedit` uses `de-slop`, the lens in `review` uses `document-tells.md` and `antislop-docs`, and Quirón is installable but not wired in.
Neither lens step has been run end to end.
Superseded later the same day on Carel's instruction: `writing` has five hard dependencies and all three skills run them through `writing:slop-lens`.
`kill-ai-slop` and `my-voice` install through `git-subdir` entries, which disproves the earlier statement that they cannot be plugins.
Input: the five decisions in `docs/study-external-writing-tools-2026-12-08.md`, answered by Carel on 2026-12-08.

## Checked since the study

- `isatimur/de-slop` and `jhuse25/anti-slop-design-skills` ship a `.claude-plugin/plugin.json`.
- `illien-dev/quiron` ships only a `marketplace.json`, so its entry is the manifest.
- `yetone/kill-ai-slop` and `TravinDSO/myvoice-skill` have no plugin manifest. Whether a marketplace entry can install them is undocumented, so their content is mined into our own files and not installed.
- Pin candidates (head commits read on 2026-12-08): de-slop `82215e42174f3dfc612c1499539073f1f47abda1`, quiron `c0168b6a8db868e377ac04f5c9d7dedb794d5b74`, anti-slop-design-skills `cf80583a273becde1c212bb1a2a0d133142381f5`.

## Design

1. Structure owner.
`writing:write` owns the structure of every document, including MULTIPLAI reports and decks: outline, one purpose per section, answer first, prose against lists, and a self-check against the rubric.
`multiplai-report:create-report` and `multiplai-slides:create-slides` stay the owners of the file format.
For a MULTIPLAI report, `write` produces the structured outline and section drafts, and `create-report` turns them into the report markdown.
I have not yet read the body of `create-report`, so the exact hand-over is settled when the skill is drafted.
2. Single source for the rubric.
`write` reads the eight dimensions from `${CLAUDE_PLUGIN_ROOT}/agents/document-reviewer.md` and does not copy them.
The reviewer file is not edited, so the reviewer keeps looking for defects and does not anchor on a drafting rubric.
3. Pattern catalogue merge.
Mine de-slop's catalogue, myvoice's 23 patterns and kill-ai-slop's copy tells into `ai-tells.md`, and into `ai-tells-de.md` where a German equivalent exists.
The rule is the existing memory: keep every pattern, drop only conflicts with the house rules and consulting terms.
Credit the MIT and Apache sources in a new `plugins/writing/THIRD_PARTY.md`.
Quirón findings go in only in our own words, because it is AGPL-3.0.
4. Subtraction pass in `copyedit`.
Flag a hollow span, delete it, never fabricate a replacement.
5. Slop sweep with lenses, in `copyedit` and `review`.
Both run in the main session, so both can spawn Sonnet lens agents.
Paragraph-level lenses (hollow paragraphs, prose against lists, answer-first structure) belong to `review`.
Word-level lenses belong to `copyedit`.
The deterministic scripts are the reliable part, so run `flag_slop.py` and Quirón's `aimeter.py` on a copy under `$TMPDIR`.
Quirón's full loop is not used, because it writes a state file next to the document, asks the writer for notes and needs a cold-read agent.
The LLM lens agents are unverified.
German documents get the judgement lenses (hollow paragraphs, structure) labelled as unmeasured, and no regex or measurement lens.
6. `Writing` guidance in CLAUDE.md.
The global file has no section of that name.
The convention fixes the existing headings Register, Tone and Formatting as the style source, so no restructure is needed unless Carel prefers one.
The main session already has both CLAUDE.md files loaded, and only clean-context agents get the paths in their brief.
7. Learning triggers.
`dreaming:note` and `desktop-dreamer:note` extend their triggers to writing feedback and write `topic: writing`, and `scope` keeps its routing meaning.
`dreaming/hooks/learning-nudge.sh` also gains writing-feedback wording, through `meta:create-hook`.
`dreamer.md` learns `topic`, and `dreaming/tests/acceptance.sh` runs afterwards.
`dreaming:dream` promotes recurring `topic: writing` lessons into Register, Tone or Formatting, with its existing global-file question.
8. Desktop.
`desktop-dreamer:dream` gives wording for the desktop preferences that tells the app to use `writing:write` and `writing:copyedit`, and never writes the preferences.
There is no hook guarantee on the desktop.
9. `prose-lint.py` eval gate from three labelled sets (slop, clean, overcorrection).
It starts from de-slop's MIT corpus and adds a synthetic German set.
This is Python with a new module, so it goes through `implement:architecture-design` and Carel's `/implement:implement`.

## Order of work

1. Stage 1, no approval needed: the catalogue merge with `THIRD_PARTY.md`, `writing:write`, the subtraction pass, the learning triggers and hook, `dreamer.md`, the desktop wording. Authored with `meta:create-skill` and `meta:create-hook`.
2. Stage 2, first step without any manifest change: run `claude -p --plugin-dir` on a scratchpad clone of de-slop at the pinned sha. Ask whether a Sonnet subagent can invoke `de-slop:de-slop`, and whether the agent name with spaces in anti-slop-design-skills validates.
3. Stage 2, needs the manifest go: marketplace entries pinned by `sha`, `dependencies` in `plugins/writing/.claude-plugin/plugin.json`, an install test, then the lens sweep in `copyedit` and `review`.
4. Stage 3: the `prose-lint.py` eval gate through `implement:architecture-design`.
5. Evals for `writing:write` and the changed triggers, run with `claude plugin eval` on a copy without dependencies.

## Costs to accept

1. The external plugins have pushy descriptions that will fire where you want `writing:copyedit`. The guard is a line in the copyedit description, then `skillOverrides` if it persists.
2. Their descriptions add to the listing budget of every session that enables `writing`.
3. Third-party prompt text runs in your sessions, so pin each by `sha` and read the diff before bumping.
4. Quirón's AGPL-3.0 does not bind this repository when it is called at runtime, and none of its code is copied.
5. The regex and measurement lenses cover English only.
6. Sonnet lens agents cost tokens on every English copyedit and review. The amount has not been measured.
