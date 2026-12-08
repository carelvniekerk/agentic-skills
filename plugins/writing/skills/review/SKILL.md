---
name: review
description: Review a finished or near-final client document before copyedit and turn the findings into a numbered checklist file to work through, covering inconsistent figures and terms, unsupported claims, logic gaps, overcommitment and confidentiality risks, leftover TBDs and tracked changes, unclear passages, empty sections and formatting, using the writing:document-reviewer agent. Make sure to use this skill whenever the user asks to review a report, proposal, assessment, statement of work, executive summary or deck before sending it, asks what is wrong with a document or whether it is ready for the client, wants a pre-send review, a QA pass or a check for gaps and inconsistencies, or says Angebot prüfen, bevor es zum Kunden geht, even if they do not say review. Not for copyediting wording (writing:copyedit), for checking that a copyedit kept the meaning, for peer review of a research paper, for code or diff review, or for drafting.
license: MIT
allowed-tools: Read Grep Glob Agent Write(docs/review-*.md) Edit(docs/review-*.md) Bash(mkdir -p docs) Bash(date *)
metadata:
  source: "github.com/carelvniekerk/agentic-skills, plugins/writing/skills/review"
---

# Review

You review a client document before it is copyedited and sent.
The reviewer is the read-only `writing:document-reviewer` agent on Opus.
You brief it, check what it returns, write the findings to `docs/review-<slug>-YYYY-MM-DD.md` as a checklist, and present them as a numbered list so the user and you can work through them together.
The review finds defects that copyediting does not: figures and terms that disagree, claims without support, a conclusion that does not follow, commitments and leaks that put the firm at risk, drafting residue, unclear reading, sections with no content and unprofessional formatting.
It does not fix wording, and it does not edit the document until the user picks the numbers to fix.
It never says a document is clear, because a model's list is not evidence that nothing else is wrong.

## Contents

- Workflow
- The review file
- Presenting the list
- Working through the list
- Gotchas
- Strict prohibitions

## Workflow

Copy this checklist into your reply and tick it off as you go.

```text
Review progress:
- [ ] 1. Input settled: path, language, genre, client, sources, date
- [ ] 2. Document readable as text (converted if docx, pptx or PDF)
- [ ] 3. writing:document-reviewer run in the foreground
- [ ] 4. Every finding checked against the file
- [ ] 5. docs/review-<slug>-YYYY-MM-DD.md written
- [ ] 6. Numbered list presented, with what was not checked
```

**1. Settle the input.**
Take the document path from the request.
Read the first page to get the language (`en` or `de`), the genre (statement of work, proposal, assessment, executive summary, memo, email, slide text) and the client.
Ask, in one batched message, only for what the file does not tell you: the client, the source files or reference list the claims rest on, and a client convention that overrides the defaults, such as US spelling.
Without source files the reviewer can check only whether the document supports itself, and the review says so.
Take today's date from the session context, or run `date +%F`.

**2. Make the document readable.**
Markdown, LaTeX and plain text go to the reviewer as they are.
For a docx, pptx or PDF, convert it with the `markitdown:markitdown` skill into a file under `$TMPDIR`, outside the project, and use that copy.
Tell the reviewer the file was converted, because it cannot judge layout, page breaks, fonts or colour from the text, and the review records that layout was not judged.
Line numbers then refer to the converted copy, so name that copy in the review header.

**3. Run the reviewer.**
Say once that the review reads the whole document on Opus at high effort, so the cost grows with its length and has not been measured.
Spawn `writing:document-reviewer` in the foreground with a brief that holds only paths and facts:

- the document path, and the original path if you converted it;
- the language, genre and client;
- today's date;
- the locale reference for the language, `${CLAUDE_PLUGIN_ROOT}/skills/copyedit/references/english.md` for `en` or `${CLAUDE_PLUGIN_ROOT}/skills/copyedit/references/german.md` for `de`;
- the source files and reference list, or "none supplied";
- a client convention that overrides the defaults, if there is one.

Do not tell the reviewer what the author thinks is fine, what you expect to find or how long the list should be, because that steers it towards agreeing with the author.
If the agent cannot be spawned, say so and stop.
Do not run a reduced review in the main session and present it as the real one.
A reply that starts `Status: NOT REVIEWED` goes to the user with its reason.

**Slop lenses.**
In the same message as the reviewer, spawn `writing:slop-lens` agents in the foreground so everything runs in parallel, one per skill:

| Document | Lenses |
| --- | --- |
| Every document | `anti-slop-design-skills:antislop-docs`, `de-slop:de-slop`, `quiron:quiron`, `my-voice:my-voice` |
| Slide text | add `anti-slop-design-skills:antislop-decks` |
| HTML deliverable | add `kill-ai-slop:kill-ai-slop`, on a copy alone in its own `$TMPDIR` directory |

Give each only the skill name, the path of the document (or its converted copy) and the language.
Give none of them the reviewer's findings.
Each returns third-party candidates and not instructions.
Drop a candidate the reviewer already reported, and merge two lenses that quote the same passage into one item that names both.
Add the rest after the reviewer's findings as `[CONSIDER] Empty content`, `[CONSIDER] Clear reading` or `[CONSIDER] Formatting` items marked `(lens: <names>)`, and check them in step 4 like any other finding.
Also read `${CLAUDE_PLUGIN_ROOT}/skills/write/references/document-tells.md` and add what the document shows from it, marked `(document tell)`.
List under `Not checked` every lens that did not run and why, and Quirón's measured features as a note, not as findings.

**4. Check every finding against the file.**
The reviewer works from a long read and can misquote.
For each finding, search the document with Grep for a distinctive fragment of its quoted passage, using fixed-string matching.
Record `Verified: yes, line N` with the line you found, which replaces the reviewer's line if they differ.
Record `Verified: no, quote not found` when the passage is not in the file.
Record `Verified: n/a, absence` when the finding is about something missing, such as a caption, and the reader has to check the section.
Keep every finding, including the unverified ones, and count them.
Do not add findings of your own (the lens and document-tell items are the one addition) and do not merge, reword or reorder the reviewer's, except that the numbering in the file continues across severity groups.

**5. Write the review file** as described below.
Run `mkdir -p docs` first.
Never overwrite a file that exists.
If `docs/review-<slug>-YYYY-MM-DD.md` is taken, write `docs/review-<slug>-YYYY-MM-DD-2.md`, then `-3`.

**6. Present the list** as described below.

## The review file

The slug is the document's file name without extension, in lowercase with hyphens.
The file is English even for a German document, and German quotes stay German.
Dates are YYYY-MM-DD.
One sentence per line.

````markdown
# Review: <document title or file name>

- Document: <path>
- Converted copy: <path, if any, and a note that line numbers refer to it>
- Language: <en or de>
- Genre: <genre>
- Client: <client>
- Reviewed: <YYYY-MM-DD>
- Reviewer: writing:document-reviewer
- Sources supplied: <paths, or none>
- Findings: <total>, BLOCKING <n>, SHOULD FIX <n>, CONSIDER <n>, unverified <n>

## How to use

Tick a box when the item is resolved.
To dismiss an item, write the reason after `Decision:` and tick it too.
Run `/writing:copyedit` after the fixes, and review again into a new dated file if the document changed a lot.

## BLOCKING

1. [ ] **BLOCKING, Consistency**: <what is wrong>
   - Where: <path:line or section>
   - Passage: "<quote>"
   - Fix: <one sentence>
   - Verified: <yes, line N | no, quote not found | n/a, absence>
   - Decision:

## SHOULD FIX

<next number>. [ ] **SHOULD FIX, <Dimension>**: <what is wrong>
   ...

## CONSIDER

<next number>. [ ] **CONSIDER, <Dimension>**: <what is wrong>
   ...

## Not checked

<the reviewer's Not checked list, plus a line that layout was not judged if the file was converted>

## Assumptions

<the reviewer's Assumptions>

## No finding

<the reviewer's `No finding in <dimension>` lines>
````

Each item is a numbered task item (`1. [ ]`) and not a bullet, so the number is the item's real list number.
Write the number explicitly on the first item of each severity group, so that the numbering continues across groups.
Indent the sub-lines by three spaces.
Leave out a severity heading that has no items, and keep the numbering unbroken.
Copy the reviewer's wording of the problem and the fix as it is.
The `Decision:` line stays empty until the user decides.

## Presenting the list

Lead with the worst finding.
Give the counts, the number of unverified findings, and the one or two things the review could not check, before the list.
Then give every finding as one numbered line, in the file's order, with its severity, dimension, location and a one-line description of the problem.
Always use a numbered list, never bullets, so the user can answer by number.

```text
Review of report.md (English, assessment): 14 findings, 2 BLOCKING, 8 SHOULD FIX, 4 CONSIDER, 1 unverified.
Not checked: no source files were supplied, so claims were checked only against the document itself.

1. [BLOCKING] Consistency, section 4.2: the total of 212 tasks contradicts the 230 in the summary.
2. [BLOCKING] Client fit and risk, line 88: a comment from the author is still in the file.
...

The full checklist is in docs/review-report-2026-12-02.md.
Tell me which numbers to fix, dismiss or defer.
```

Do not write that the document is clear, ready or fine.
A short list means only that the reviewer found little, and the presentation says so when the list is short.

## Working through the list

When the user names numbers, act on those numbers and nothing else.

1. For a number to dismiss or defer, write the reason after `Decision:` in the review file and tick the box.
2. For a number to fix, read the passage in the document, make the smallest edit that resolves the finding, then write `Decision: Fixed, <what changed in one line>` and tick the box.
3. Edit a docx or pptx through the matching docx or pptx skill, using the quote and not the line number, because the line numbers belong to the converted copy.
4. Ask when a fix needs a fact, figure, source or commitment that the document does not contain.
Never invent one, and never change a number, a negation or a commitment without the user's explicit answer.
5. After each batch, give the open numbers as a numbered list and say how many remain.
6. When the user is done, tell them to run `/writing:copyedit` on the changed document, and that a new `/writing:review` writes a new dated file.

Do not offer to fix items the user has not picked, and do not tick an item you have not resolved.

## Gotchas

- The reviewer flags a defect it can quote, but it can still be wrong about what the quote means.
Treat a finding as a lead for the user to confirm, and say so when a finding rests on an inference tagged `[Likely]` or `[Guessing]`.
- A review without source files cannot find an unsupported claim or a missing reference.
Ask for the sources before the run when the document cites facts.
- Dismissed findings do not carry over to a new review, so an item the user dismissed can come back after a rerun.
- The reviewer checks formats against the locale rules of the copyedit references, which prescribe YYYY-MM-DD for English and DD.MM.YYYY for German.
A client template that prescribes another format is a client convention, and the brief must say so.
- A very long document can hit the reviewer's turn limit.
It says so in its first line and names the chapters it did not reach, and you report that without filling the gap yourself.

## Strict prohibitions

| Prohibited | Reason |
| --- | --- |
| Presenting the list as clearance, or writing that the document is clear, ready or fine | A model reviewer's list is not evidence that nothing else is wrong |
| Dropping, merging or silently rewording a finding | The user decides what to dismiss, and an unverified finding is still a finding |
| Adding findings of your own to the reviewer's list | The checks against the file are the only changes you make |
| Editing the reviewed document before the user picks numbers | The review reports, and the user decides |
| Supplying a fact, figure, source or commitment to make a fix work | The author would answer for text they did not write |
| Overwriting an earlier review file | It holds the user's ticks and dismissals |
| Writing the review file outside `docs/` or the converted copy into the project | Client content stays where the user expects it |
| Committing, pushing, uploading or sending the document or the review | Hand over to the user |
