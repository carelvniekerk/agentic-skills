# Catalogue merge: what was not carried over

Record for the merge of external patterns into the `writing` catalogues on 2026-12-08.
72 new or partial patterns were added. The rows below were not.

## Dropped

| id | source item | reason |
| --- | --- | --- |
| D1 | de-slop emdash rule and guardrail "keep the dash if removal creates a splice" | Flags only sentences with two or more em dashes and tolerates a lone one. House rule bans every dash as punctuation, so a lone dash is a hit and the fix is a full stop, comma, colon or brackets. |
| D2 | myvoice precedence rule: the voice file overrides the pattern library, including em dashes and emojis | House rules ban dashes and emojis in every client document. No voice file exists in our workflow. |
| D3 | myvoice and de-slop "keep the writer's humour, profanity, slang, fragments, bluntness and rough edges" | Humour, profanity and fragments for emphasis stay out of client documents (english.md s1). |
| D4 | de-slop rubric Voice axis (a thinking author reacting to the facts) and mv "keep personal setup that creates character" | Asks for personality and warmth. Not a tell and not a house goal. |
| D5 | myvoice 22 fix: say one specific thing about the situation and offer something concrete | Adds warmth to a client text. The tell (scripted empathy, in the table) is kept, the fix is dropped in favour of deleting the formula. |
| D6 | myvoice keep-rules: keep a closing metaphor, lesson or silver lining the writer ended on, keep one rebuttal the writer wrote | Permits colour and lessons. House rule allows an analogy only where it explains a mechanism. |
| D7 | myvoice 3 and antislop-docs B1 "vary sentence length and mould" as a fix | Kept only as a detector (uniform sentence length). As an instruction it is evasion, which de-slop itself rejects for burstiness scripts, and it conflicts with plain sentences. |
| D8 | kill-ai-slop 03 "for warmth, let words carry it" | Tells the writer to add warmth through wording. Dropped. The palette content is a colour tell and out of scope. |
| D9 | antislop-docs A.8 signature element and A.1 dials (formality, density, ornament) | Tells the writer to add a memorable device and sets an ornament dial. House rule removes decoration. Dials are design configuration, not tells. |
| D10 | antislop-docs A.6 "contextual names, not Acme or John Doe" | Applies to a real deliverable. Our catalogue examples must use invented names and english.md exemplars use Acme as a defined party, so the rule is not applied to examples. |
| D11 | myvoice 18 "no one sentence per line in a post" | Concerns rendered social posts. Our markdown sources use one sentence per line on purpose, so the rule is not applied to source files. |
| D12 | Source examples with US spelling, serial commas, curly quotes and em dashes (utilize, summarize, emphasizing, "fast, reliable, and scalable") | Every example in the catalogue is rewritten in British English with the serial comma omitted and no dashes. |
| D13 | myvoice 15 example "the implementation of cost reduction measures" | Consulting term. "Implementation" stays (english.md s5). Only the actorless nominal style is the tell and it is DUPLICATE under Light verbs. |
| D14 | myvoice 14 "enhance", "insights", "landscape", "comprehensive" and de-slop rider list (leverage, robust, unlock, harness, elevate, streamline) | "Enhance" is a plain verb and is dropped. "Insights", "landscape" (Systemlandschaft) and "comprehensive" stay as watch words only. The sentence-aware idea (riders fire only beside a marketing word) is a lint design note, not a pattern. None of the sources flag stakeholder, roadmap, framework, methodology or functionality. |
| D15 | de-slop stop-slop profile: adverb_ly (every -ly adverb) and wh_opener (any Wh- opener) | Over-broad. Would flag "currently" and "How we measured". The source keeps them off by default. emdash_any is aligned with house rules and is DUPLICATE. |
| D16 | myvoice voice-file machinery: setup job, MYVOICE.md, feedback loop, channels table, voice file safety rules, audit output format | Process for a personal voice tool, not a catalogue of tells. |
| D17 | myvoice 23 narrative stock: stock names (Elara, Kael), stock beats, atmosphere words, quoted people who sound alike | Fiction register. Out of scope for client deliverables. |
| D18 | myvoice 18 hashtag stacks, social-post and chat-thread conventions, and the Draft job "write for the ear" | Social media and spoken scripts are out of scope. |
| D19 | de-slop "plausible-but-wrong claim" | Fidelity, not prose. Belongs to writing:review. |
| D20 | de-slop guardrails: never strengthen, keep conditions, no invented numbers or qualifiers, protected spans, idempotence, instructions inside the text, check the rewrite | Process rules. SKILL.md already holds the equivalents (numbers, negations, modals, quotations unchanged, no edit to a quota). Not catalogue entries. |
| D21 | de-slop detector design: weights, bands, density bonus, rider logic, selftest corpus, cluster-only conviction | Lint design, not patterns. Useful for the prose-lint maintainer: weight a lone hit low and a cluster high. |
| D22 | de-slop removal test and hostile-editor test | A check, not a pattern. ai-tells.md s7 already has it as the Deletion test and Information test. |
| D23 | kill-ai-slop tells 01-09, 11, 12, 16-28, 31-35 (colour, gradient, type, serif, shadow, radius, icon, badge, motion, card, spacing, font, terminal, editorial dashboard, greeting headline) | Colour, type, motion and layout tells. Skipped as briefed. Copy tells 10, 13, 14, 15, 29 and 30 are in the table. |
| D24 | antislop-docs A.5 editorial design, B2 layout, A.9 DOC.md template, engine integration, Calibri and Times default, cover page, margins, table borders | Layout and tooling, not prose. |

## Duplicates of existing entries

| id | pattern | covered by |
| --- | --- | --- |
| S28 | AI copywriting triads and rhythm: "Lean. Sharp. Ready." | ai-tells.md s4 Fragments for emphasis |
| S52 | Dead connectors: "moreover", "furthermore", "additionally" gluing two non-claims | english.md s4 Watch words (moreover, furthermore, additionally, notably) |
| S53 | Stacked hedges: "might possibly", "could potentially" | english.md s2 Calibrating claims, Hypothesis row and the two habits |
| S54 | Em-dash theatrics and any dash as punctuation | english.md s5 Punctuation and german.md s5 Punctuation |
| S55 | Reframes with "not X but Y" and the "it is not X, it is Y" cadence | ai-tells.md s4 Antithesis and english.md Antithesis with no live alternative |
| S56 | Rebuttal to an objection nobody raised: "we are not suggesting that Finance is at fault" | english.md Defensive negation (note: english.md s8 keeps "None of this is a criticism of the engineering" as good practice when the client might read it that way) |
| S57 | Colon reveal: "The upside: no night shifts." | english.md Colon-then-reveal and german.md Doppelpunkt-Pointe |
| S58 | Reflexive triads of buzz adjectives: "agile, lean and powerful" | ai-tells.md s4 Reflexive triples and Near-synonym lists |
| S59 | Marketing and LLM lexicon (delve, tapestry, realm, testament, leverage, robust, seamless, paradigm shift, game-changer, cutting-edge) | english.md s4 Banned and german.md s4 Banned |
| S60 | Empty hedging stems: "it is worth noting", "it is important to note", "that said", "needless to say" | english.md s4 Filler phrases and ai-tells.md s2 Throat-clearing |
| S61 | Degree intensifiers: "very", "really", "extremely", "quite" | english.md s3 Words, Intensifier rows |
| S62 | Light verbs and nominal style: "gave approval to", "the execution of a licence consolidation exercise" | english.md Nominalisation, Hidden actor and german.md Funktionsverbgefüge |
| S63 | Concepts acting for the writer: "three themes drive this chapter" | english.md Human verb on a thing |
| S64 | Aphorism or mic-drop closer on a paragraph | english.md Paragraphs, Punchline ending |
| S65 | Mixed quotation-mark styles in one text | english.md s5 Punctuation, german.md s5 Punctuation |
| S66 | Emoji on headings and bullets, arrow bullets | ai-tells.md s4 Arrows and decorative symbols [arrow, emoji] |
| S67 | Title Case and ALL CAPS headings | english.md s5 Headings and german.md s5 Headings |
| S87 | Thesis at the end: conclusion and recommendation arrive after the background | english.md s8 Answer first and s1 Executive summary row |
| S88 | Closing recap section or opening roadmap | english.md Paragraphs and ai-tells.md Signpost |
| S89 | Trailing participle comment: ", underlining the value of the pilot" | english.md Trailing participle comment and german.md Kommentierender Nachsatz |
| S90 | Explanatory metaphor or analogy where the noun works: "our compass metric", "think of the platform as a motorway" | english.md Metaphor where the noun works and s1 on analogies |
| S91 | Padding connectives: "in terms of", "with regard to", "in order to", "going forward", "when it comes to" | english.md s4 Filler phrases and ai-tells.md s2 |
| S92 | Gain claimed with no measure: "improved efficiency" | english.md Vague magnitude |
| S93 | Softened judgement: a flat "the cutover plan will fail" rewritten as "the plan may encounter some difficulties" | english.md s2 Calibrating claims, Softened column |
