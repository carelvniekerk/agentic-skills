# Study: six external writing tools against the `writing` and `dreaming` plugins

Date: 2026-12-08.
Status: study only, nothing built.
Sources are the six repositories on GitHub, the local plugins and the Claude Code plugin docs.
Subagents read the repositories and none of their scripts were run.

## Verdict

1. `writing:copyedit` already has what four of the six tools sell.
It has a deterministic lint with a compare mode, English and German tell catalogues and a clean-context reviewer.
The external tools are English-only or treat German as best effort, so for your documents they are a step back.
2. Depending on them is technically possible and a poor idea.
Any skill can be invoked through the Skill tool, and `research` already calls `writing:copyedit` that way.
The problem is what a call would do.
`/de-slop:de-slop` would run a second English rewrite on German or house-styled text, with rules that overlap the ones you already have.
egm was dropped on 2026-12-02 because nothing invoked it, and the same would happen here unless a skill has a reason to call the dependency.
3. A separate voice file would duplicate your global `~/.claude/CLAUDE.md`, which already holds your writing style in Register, Tone and Formatting.
The real gaps are smaller and listed below.
4. The concrete gains are narrow.
They are a labelled eval corpus for `prose-lint.py`, a few structural rules for a drafting skill, and the learning-from-edits step of myvoice, stored as rules only.

## The tools

| Tool | Licence (checked with `gh api .../license`) | Form | Fit |
| --- | --- | --- | --- |
| `isatimur/de-slop` 0.7.0 | MIT | Claude Code plugin, one skill, stdlib regex pre-flag `flag_slop.py`, LLM judgement, labelled corpus (151 slop, 85 clean, 40 overcorrection) | Best source of ideas. English only. Eight stars, self-run benchmark. |
| `illien-dev/quiron` 1.5.0 | AGPL-3.0 plus an attribution term in `NOTICE` | Plugin, one skill, `aimeter.py` measures 23 rates against a human band, two clean `check.sh` runs to converge | Ideas only. Code and word lists cannot enter an MIT repo. English and Spanish only. |
| `jhuse25/anti-slop-design-skills` 0.2.0 | MIT | Plugin, three skills (web, decks, docs), two agents, no scripts | `antislop-docs` is a 14 KB checklist. Fourteen stars, written largely by an AI. |
| `yetone/kill-ai-slop` | Apache-2.0 | Plain skill, Node scanner `scan.mjs`, 35 UI tells | Aimed at UI and web code. See the note on HTML deliverables below. |
| `TravinDSO/myvoice-skill` | MIT | Plain skill, `MYVOICE.md` per folder, no scripts, evals without a runner | The learning step is worth adapting. The file design is not. |
| `tlarcombe/check_citations` | None (the API returns 404, the README claims MIT) | One-day prototype, hardcoded paths | Skip. It is weaker than `research:verifier` on every axis. |

Notes that change decisions:

- Quirón's author documents that a clean checklist on a Claude draft "says little".
Blind judges still rated rewrites as AI without the writer's own notes.
The measurement is validated only on the author's own held-out sets.
- de-slop's benchmark (26 of 27) is tuned on the same 27 cases and judged by the same model family.
Treat the ranking as weak evidence.
- Quirón's reference corpora are fetched from dev.to and others by script.
The terms of the underlying texts were not checked.
- Your deliverables are HTML reports and decks.
The kill-ai-slop and `antislop-decks` tells for stat rows, 01/02/03 section markers and badges could apply to them.
I did not check which of these the corporate template already rules out.

## Dependencies: what the docs say

1. A bare name in `dependencies` resolves inside this marketplace.
A plugin from another marketplace needs `"name@marketplace"` or the object form, plus `allowCrossMarketplaceDependenciesOn` in this repo's `marketplace.json`.
Source: <https://code.claude.com/docs/en/plugins-reference.md> and <https://code.claude.com/docs/en/plugin-dependencies.md>.
2. The route you used for egm also works.
Add a marketplace entry whose `source` is a GitHub repo pinned by `sha` (the removed entry is visible in `cf92081`), then list the bare name in `dependencies`.
3. The marketplace reference says an entry can be the manifest when the repo has no `plugin.json`.
Source: <https://code.claude.com/docs/en/plugins/marketplace-reference.md>.
So a repo without a plugin manifest is not automatically excluded.
The docs are silent on whether a repo that holds only a `skills/` folder, such as myvoice or kill-ai-slop, is picked up that way, and on whether `skills/` is scanned from the root of a sha-pinned GitHub source.
Test an install before relying on it.
4. Depending has three costs.
The third party's prompt text runs in your sessions, its descriptions add to the listing budget of every enabled plugin, and an unpinned update changes behaviour without a diff you reviewed.
5. Recommendation: adapt the MIT and Apache material with a credit in a new `plugins/writing/THIRD_PARTY.md`, following `plugins/implement/THIRD_PARTY.md`, and do not depend on any of the tools.

## Overlap with existing skills

- `copyedit` ends with `writing:copyedit-reviewer` and has `prose-lint.py` with English and German rules.
Nothing external adds a German rule.
- `prose-lint.py --compare` (line 1277) already reports missing and added numbers, changed quotations and missing multi-word terms.
Quirón's `factdiff` idea adds nothing here.
- `copyedit`'s description sends drafting elsewhere.
`multiplai-report:create-report` and `multiplai-slides:create-slides` already turn notes into MULTIPLAI documents.
I read the description of `create-report` only, not its body.
- A `writing:write` skill is therefore a duplicate trigger unless it covers something those do not.
Candidates are documents that are not MULTIPLAI reports or decks, emails and memos, and editing an existing document in place.

## Where each idea could go

1. Eval gate for `prose-lint.py`.
Adapt de-slop's idea of three labelled sets (slop, clean, overcorrection) with recall and specificity thresholds.
Today the lint has no such eval.
[Likely] the English corpus mostly measures agreement with de-slop's own rules and not with human judgement.
A German set must be synthetic or public-domain, because your own documents are client data.
2. Overshoot check.
Quirón flags a rewrite that moves a metric past the human range as well as toward the AI side.
It needs a human reference corpus, which you do not have for German consulting prose.
Defer it.
3. Structure rules for a drafting skill.
From `antislop-docs`: answer first, prose over lists unless there are three to seven parallel items, one claim per sentence.
Most of this is already in your CLAUDE.md, so the gain is marginal.
4. Pattern catalogue.
The memory "Copyedit: keep all slop patterns" already sets the rule: merge patterns and drop only conflicts and consulting terms.
de-slop's catalogue and myvoice's 23 patterns can be mined that way, and both are English.

## Voice and writing style

Your style already exists in `~/.claude/CLAUDE.md`, and `dreaming:dream` already promotes lessons into it.
A MYVOICE-style file would be a second source of truth.
Two real gaps remain.
`dreaming:note` does not mark a lesson as being about writing, so `dream` cannot route it to a style section.
The writing skills do not read a style source explicitly, because `copyedit` carries its own register tables.

Options:

1. Tag and promote.
`note` adds a new frontmatter field `topic: writing`.
It cannot reuse `scope`, which `note/SKILL.md` already defines as `global`, `project` or a directory path and which `dreamer.md:89-93` routes on.
`dream` promotes recurring lessons with that topic into the Register, Tone or Formatting section of the global CLAUDE.md, with its own question as today, and the `writing:*` skills read that section.
There is one source of truth and no new file.
2. Separate style file.
`dream` maintains `~/.claude/writing-style.md` and the writing skills read it.
It loads only for writing work, but it needs a rule for which source wins on a conflict with CLAUDE.md.

Constraints from myvoice:

- Its Edit examples and Samples sections store text from your edits.
For client deliverables that is client data, which your CLAUDE.md forbids storing and which raises DSGVO questions once the file goes to a model API.
Any learning step must store the rule only and never the text.
- myvoice learns only after you say a piece is final.
It compares the first output with the final version, rates a rule High at three recurrences and writes only after approval.
Recurrence counts and the approval gate already exist in `note` and `dream`.
The new part is the diff of draft against final.
- The desktop app probably has no plugin hooks (unverified), so the diff step would have to be user-triggered there.
`desktop-dreamer:note` writes under `/notes/` and never touches `/preferences.md`.

## Unverified

- No external script was run.
Star counts, dates and repository contents come from subagent reports.
- No plugin install of de-slop, Quirón or anti-slop-design-skills was tested.
I did not check whether de-slop's root carries a `plugin.json`.
- The graph for this repository is stale (1087 files changed since sync), so the local map comes from Glob, Grep and Read.
- `create-report` was read at description level only.

## Decisions needed

- [ ] 1. What should a `writing:write` skill cover that `create-report` and `create-slides` do not: non-MULTIPLAI documents, emails and memos, in-place editing of an existing document, or none of these (then drop it)?
- [ ] 2. Voice: option 1 (tag and promote into CLAUDE.md) or option 2 (separate style file)?
- [ ] 3. Should the learning step compare a draft with your final version and store rules only, or stay with the current `note` triggers (corrections and stated preferences)?
- [ ] 4. Do you want an eval corpus for `prose-lint.py`, and if so a synthetic German set alongside de-slop's English one?
- [ ] 5. Should the desktop app get the voice feature, given that it has no hooks and note-taking there is skill-only?
