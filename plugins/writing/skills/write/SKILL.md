---
name: write
description: >-
  Draft, outline, restructure or cut a business document so that it survives review on the first round: state the point, plan sections that each give the reader a fact or a decision, write the answer first, and check the draft against the eight dimensions of the writing:document-reviewer agent before handing it over.
  Make sure to use this skill whenever the user asks to write, draft, outline, restructure, shorten or rewrite a report, proposal, assessment, executive summary, memo, email, statement of work or similar document from notes, a transcript or an existing draft, asks how to structure a document, says a draft is padded, too long or full of useless paragraphs, or asks to einen Bericht or ein Angebot schreiben, entwerfen, gliedern or straffen, even if they do not say "write".
  Not for wording-level polish of a finished draft (writing:copyedit), for a pre-send review (writing:review) or for building the branded MULTIPLAI file.
license: MIT
allowed-tools: Read Edit Write Grep Glob Skill Agent Bash(date *) Bash(cp *) Bash(git status *)
metadata:
  source: "github.com/carelvniekerk/agentic-skills, plugins/writing/skills/write"
---

# Write

You draft or restructure a business document so that the reviewer finds as little as possible in it.
The reviewer is `writing:document-reviewer`, and the rubric it applies is your acceptance check, so you draft by the rules below, which follow its eight dimensions, and check the draft against it before you hand it over.
You decide the structure and write the content from the sources you were given.
You do not polish wording at the end (`writing:copyedit` does that), you do not review a finished document (`writing:review` does that), and you do not build the branded file (`multiplai-report:create-report` and `multiplai-slides:create-slides` do that).
For a MULTIPLAI report, memo or deck you still own the structure and the section drafts, and you hand the result to those skills as their content.

## Contents

- Workflow
- Drafting rules
- Editing an existing document
- Handing over
- Gotchas
- Strict prohibitions
- Files in this skill

## Workflow

Copy this checklist into your reply and tick it off as you go.

```text
Write progress:
- [ ] 1. Intake: genre, reader, language, sources, style source
- [ ] 2. The point stated in one sentence
- [ ] 3. Outline, each section with what it gives the reader
- [ ] 4. Draft from the sources only, gaps marked
- [ ] 5. Checked against the eight reviewer dimensions (a failure sends you back to 3 or 4)
- [ ] 6. Handed over, with the open gaps listed
```

**1. Take the intake.**
Take what the conversation and the files already say, and ask only for the gaps, in one message of at most five questions: the genre, who reads it and what they must decide or do afterwards, the language (`en` or `de`), where the content comes from, and any client convention that overrides the defaults.
State the assumptions you are still making in a line or two, then go on.
Apply the user's voice from the `My voice` section of the global and project `CLAUDE.md` or `CLAUDE.local.md`, together with the style sections it names (such as `Tone`, `Register` and `Formatting`), with the project winning over the global file, and say in a line which source you used.
Do not look for or create a `MYVOICE.md` unless the user names one.
Where no instruction file is loaded, as in the desktop app, ask once whether the preferences hold style rules.
Read the register table of [english.md](../copyedit/references/english.md) or [german.md](../copyedit/references/german.md) for the genre, because it fixes the register you write in.

**2. State the point.**
Write one sentence that holds the answer, recommendation or finding the reader should leave with, and one that names what it lets them decide or do.
If you cannot write the first sentence, the sources do not yet support a document, so ask for what is missing and stop.

**3. Outline.**
List the sections in the order of [structures.md](references/structures.md) for the genre, and give each the fact or decision it gives the reader.
A section with no answer to that question is dropped, and a section whose answer repeats another section is merged into it.
Read the headings in sequence as a sentence: they must tell the argument.
For a report, proposal, deck or any document over about 1,500 words, show the outline to the user and wait for agreement.
For an email or a short memo, skip the approval and write.

**4. Draft.**
Write from the sources and in the author's words.
Never invent a number, a date, a name, a quotation or a commitment.
Where the sources are silent, write `[OPEN: what is needed]` in the text and list every one at the end, because the reviewer rightly treats an unresolved placeholder as a blocking finding.
Follow the drafting rules below.

**5. Check against the reviewer's rubric.**
Read the section "The eight dimensions" of `${CLAUDE_PLUGIN_ROOT}/agents/document-reviewer.md` and [document-tells.md](references/document-tells.md), whatever the length of the draft.
Read the rubric from the agent file and do not copy it here, because that file is the single source and a copy would drift.
Check the draft against each dimension, in that order, and fix what you find.
Dimensions that depend on supplied sources (Support) are checked only against what the user gave you.
Then run the slop lenses on the draft, whatever its language, unless it is under about 150 words.
Spawn four `writing:slop-lens` agents in one message so they run in parallel, one each for `anti-slop-design-skills:antislop-docs`, `quiron:quiron`, `my-voice:my-voice` and `de-slop:de-slop`.
For slide text use `anti-slop-design-skills:antislop-decks` instead of `antislop-docs`.
Give each only the skill name, the draft's path and the language.
Merge the findings, take those your own reading confirms, and fix them, never changing a number, claim, commitment, quotation or defined term on a lens's word.
The user's style rules and the client's convention win over every lens.

**6. Hand over.**
Say which lenses ran, what you took from each and what you rejected.
Report the check as one line for each of Consistency, Support, Logic, Client fit and risk, Residue, Clear reading, Empty content and Formatting, saying what you looked at, what you changed or why you could not check it.
Say where the file is, list the open gaps and name the next steps: `writing:review` before the document goes out, then `writing:copyedit`.
Do not run either unless the user asks.

## Drafting rules

These rules prevent the findings the reviewer reports most often.

| Reviewer dimension | Drafting rule |
| --- | --- |
| Consistency | Define a term once, in the section where it first matters, and use that exact word everywhere after. Give each figure one form and one source. After drafting, search the file for every number and name that appears twice. |
| Support | Attach each claim to its source in the same sentence, or mark it as the author's judgement. A hypothesis is written as a hypothesis and a stakeholder statement as a statement. |
| Logic | Put the answer first and the background after it. Each recommendation cites the finding that carries it, and the executive summary is written last, from the body, and says nothing the body does not. |
| Client fit and risk | Every commitment has an owner and a date. Assumptions and exclusions stay in the document. Internal notes, rates, other clients' names and comments never enter the draft. |
| Residue | Leave no TBD, TODO or bracketed note except `[OPEN: ...]`, and list those in the reply. |
| Clear reading | Name the subject instead of "it" or "this" when the referent is more than one sentence back. Expand an abbreviation at first use. One claim per sentence, and the main point first in each paragraph. |
| Empty content | A section holds a fact or a decision, or it goes. Delete a hollow paragraph, a preview of what the heading already says and a conclusion that repeats the body. Do not reword them. |
| Formatting | One heading level step at a time, numbered consistently, a caption and number for every table and figure, and the locale formats of the language. |

Prose is the default.
A list is for three to seven parallel items, and an item is a sentence fragment or one sentence, not a chopped paragraph.
A table is for comparison across the same attributes.
Bold marks a defined term at its definition and nothing else.

## Editing an existing document

Restructuring or cutting a document you did not draft follows the same workflow, with steps 2 to 4 done against the existing text.
First keep the original: if git tracks the file and `git status` shows it unmodified, git holds it, and otherwise copy it to `<name>.orig.<ext>`.
Read the whole document before you change anything, then read the rubric and [document-tells.md](references/document-tells.md) as step 5 says and list what they find, as a numbered list with the quoted passage, and wait for the user to pick the numbers to fix.
Delete a hollow span and flag it in the report, and never replace it with new content.
If removing a paragraph leaves a claim without support, say so and ask the user for the support.
Change structure and content only where the user picked it, and leave wording-level fixes to `writing:copyedit`.

## Handing over

- A MULTIPLAI report, proposal, assessment or memo that will be built to HTML: finish the outline and section drafts first, then invoke `multiplai-report:create-report` through the Skill tool with the outline and sections as the content source.
- A MULTIPLAI deck: the same with `multiplai-slides:create-slides`, one assertion per slide title.
- Everything else (emails, memos, statements of work, plain documents): the file you wrote is the deliverable.
- A style correction from the user while you work is a lesson for `dreaming:note` (or `desktop-dreamer:note`) if installed, so let that skill record it and do not keep the rule here.

## Gotchas

- A document written from thin notes comes out long, because the pull is to fill every section. Cut the sections that have no fact, and say what is missing.
- An executive summary written first drifts from the body. Write it last, and check each of its numbers against the body.
- A table of options with no recommendation fails the Logic dimension. State which option you recommend and why, or say that the choice is the reader's and what it depends on.
- A client template may fix the section names. Use its names and still apply the one-fact-per-section test to the content.
- A translated structure is not a German structure. For German text read [german.md](../copyedit/references/german.md) for the register, and write the German document directly in German.

## Strict prohibitions

| Prohibited | Reason |
| --- | --- |
| Inventing numbers, dates, names, quotations, sources or commitments | The author would answer for text they did not write |
| Filling a gap with plausible text instead of `[OPEN: ...]` | A gap you hide cannot be fixed, and the reviewer cannot find it |
| Editing an existing file without a kept original | The user needs something to compare against |
| Replacing a deleted hollow paragraph with new content | The deletion is the fix, and new content adds claims nobody checked |
| Declaring the draft clear or ready | The self-check shows what you looked at and does not prove nothing else is wrong |
| Putting client data, names or text into a memory, a note or an external service | Client data stays in the client's files |
| Committing, pushing, sending or uploading the document | Hand over to the user |

## Files in this skill

- [references/structures.md](references/structures.md): the section order, the test for each section and the usual failure, for email, memo, proposal, assessment or report, executive summary, statement of work and slide text.
Read it in step 3.
- [references/document-tells.md](references/document-tells.md): paragraph and document patterns that mark a text as padded or machine-written, with the fix for each.
Read it in step 5 and before cutting an existing document.
