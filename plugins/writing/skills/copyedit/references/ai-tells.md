# AI tells in English

A catalogue of wording and sentence patterns that make a client document read as machine-written, each with the reason it is a tell, a replacement and a before and after.
Read it in passes 2 and 3 of the copyedit, and whenever a lint hit needs a second opinion.
It extends [english.md](english.md), which keeps the register, the calibration table and the locale rules.
The lint rule that finds each pattern is named in brackets where one exists.

Every example is illustrative and was written for this file.
Names, figures and dates in them are invented.
A word in the lists below is a candidate, never a verdict: "robust" in statistics and "key" in "primary key" stay.

## Contents

- 1. Vocabulary, with the reason each word is a tell
- 2. Phrases
- 3. Sentence openers and closers
- 4. Patterns with before and after
- 5. Plain-word substitutions
- 6. Worked examples
- 7. Extra questions for the sentence diagnosis
- 8. Sources
- 9. Further sentence-level tells

## 1. Vocabulary, with the reason each word is a tell

The words already listed in section 4 of english.md (delve, leverage, seamless, holistic and the rest) stay there.
This table adds the words that file does not have, and gives the reason, because a reason lets you judge the borderline case.
[banned-en, watch-en]

| Word | Why it reads as a tell | Use instead |
| --- | --- | --- |
| utilise, utilize | A longer form of "use" with the same meaning | use |
| facilitate | Names no action: who does what to whom? | help, enable, or the action itself |
| innovative | Claims novelty and does not say what is new | what is new, in one clause |
| sophisticated | Claims quality or complexity and states neither | what is complex, or cut |
| groundbreaking, revolutionary | Asserts a size of change that the evidence has to show | the measured change |
| bombshell | Newsroom drama in a business document | the finding, stated plainly |
| rich (before a noun) | Pads the noun: "rich ecosystem", "rich history" | cut, or the specific property |
| comprehensive | Asserts completeness the text rarely proves | what it covers: "covers all 14 source systems" |
| paradigm | In business prose it seldom describes a change in the underlying model | model, approach, or the change itself |
| substantial, critical | Size words with no figure or consequence behind them | the figure, or what depends on it |

Keep "critical" in "critical path", "substantial" in a legal sense, and "comprehensive" only where a list of what it covers follows.

## 2. Phrases

### Throat-clearing

Delete these and start with the content.
[filler-en, signpost-en, stock-en]

- "It's important to note that", "it is worth mentioning that", "it goes without saying"
- "In today's [anything] landscape"
- "Let's dive into", "let's delve into", "without further ado"
- "In this article we will", "in this document we will", "as we all know"

### Empty hedges and framing

[empty-transition-en, filler-en]

- "To be fair", "to be honest"
- "At the end of the day"
- "When it comes to", "in terms of", "with respect to"

### AI enthusiasm

[stock-en]

- "This is a game-changer"
- "And that's a good thing", "and that's okay"
- "Here's the thing"
- "That makes a lot of sense", "there are several ways to look at this"
- "I'm here for it"

### Corporate padding

[filler-en]

- "Moving forward", "going forward"
- "At this point in time", "due to the fact that", "in order to"

## 3. Sentence openers and closers

A sentence that opens with one of these has not started yet.
[opener-en, closer-en]

| Opener | Before | After |
| --- | --- | --- |
| So, | "So, the migration finished on schedule." | "The migration finished on schedule." |
| Well, | "Well, the estimate is rough." | "The estimate is rough." |
| Now, | "Now, the second option costs more." | "The second option costs more." |
| Look, / Listen, | "Look, the data does not support that." | "The data does not support that." |
| Basically, | "Basically, the table is rebuilt every night." | "The table is rebuilt every night." |
| Essentially, | "Essentially, two teams own one process." | "Two teams own one process." |

"Now" is correct when it is about time: "Now the contract is signed, the work starts."

A closing tag turns a statement into a bid for agreement.
Cut "right?", "you know?" and "if you will": "This is the better option, right?" becomes "This is the better option."

## 4. Patterns with before and after

### Antithesis

Covered in the main skill and in english.md.
Both forms below are the same tell.
[antithesis-en]

| Before | After |
| --- | --- |
| "This is not just a migration, it is a rethink of how data is owned." | "The migration moves ownership of 40 datasets from IT to the business domains." |
| "It's not about the tool, it's about the people." | "The tool works. Adoption stalls because no team owns the metric definitions." |

Keep the contrast only where it is the point, such as a scope boundary.

### Fundamental change

[fundamental-en]

| Before | After |
| --- | --- |
| "This fundamentally transforms how analysts work." | "Analysts query one certified table and no longer reconcile three exports by hand." |
| "This represents a fundamental shift in how we plan." | "Planning moves from a yearly cycle to a quarterly one." |

State what changes, for whom, and from what to what.

### Inflated claims

[inflated-claim-en, banned-en]

| Before | After |
| --- | --- |
| "A groundbreaking assessment and a major milestone for the client." | "The assessment covers 14 source systems and delivered its roadmap on 2026-11-02." |
| "A bombshell finding." | "Retained previous versions make up 41.2 % of the physical footprint." |
| "A real turning point for the platform." | "The platform ran without an unplanned outage for the first time in 14 months." |

Let the facts carry the weight.
The reader decides how large the finding is.

### Empty transitions and framing openers

[empty-transition-en]

| Before | After |
| --- | --- |
| "With that in mind, we turn to costs." | "Compute is the largest cost item." |
| "Building on this foundation, the next step is the semantic layer." | "The semantic layer comes next." |
| "Taking this a step further, we also looked at retention." | "Retention adds a second saving." |
| "The reality is that most teams cannot staff a platform group." | "Most teams cannot staff a platform group." |
| "The truth is, the estimate is rough." | "The estimate is rough: it rests on one week of billing data." |
| "To be honest, the sample was small." | "The sample was 30 runs." |
| "When it comes to security, the tool is weak." | "The tool has no audit log." |

"The reality is" and "the truth is" imply that the surrounding text is not, and the claim needs no opener.

### Reflexive triples

Three items read as complete, so a model reaches for three whether or not three exist.
The density figure in the lint output counts "a, b and c" lists per 1,000 words.
The marker is provisional, because no client document has been measured yet.
[three-item density]

| Before | After |
| --- | --- |
| "The programme delivers speed, quality and savings." | "The programme cuts nightly runtime from six hours to two." |
| "Trust is built through accuracy, transparency and consistency." | "Trust depends on figures that match the source, and we show the reconciliation." |

A real three-item list is fine: a scope with three deliverables, three named systems.
The test is whether you could drop one item, or add a fourth, without loss.
If you could, the number was chosen for rhythm.

### Near-synonym lists

[synonym-list-en]

| Before | After |
| --- | --- |
| "a comprehensive, sophisticated and robust platform" | "a platform that has run for 14 months without an unplanned outage" |
| "clear, concise and compelling reporting" | "reports of one page, each with its source" |

Pick the one adjective that is true and give the evidence for it.

### Circular definitions and noun stacks

| Before | After |
| --- | --- |
| "The system enables users to use its functionality." | "Analysts can export any report to CSV." |
| "a production-ready deployment system infrastructure" | "the infrastructure that deploys to production" |
| "The tool provides a solution for the management of the processing of requests." | "The tool queues and processes requests." |

If the sentence defines a thing with its own name, say what the thing does.

### Fragments for emphasis

[fragment-run, short-paragraph, punchline]

| Before | After |
| --- | --- |
| "Costs fell. Quality rose. Every time. Without fail." | "Costs fell in each of the six quarters, and quality rose in five of them." |
| "One platform. One team. One truth." | "One team runs the platform and owns its metric definitions." |

Two or three very short sentences in a row are a drum beat.
Replace the beat with the claim and its figure.

### Scare-quote labels and so-called

[scare-label-en]

| Before | After |
| --- | --- |
| "the so-called 'flat load curve'" | "a flat load curve, meaning compute spread evenly across the day" |
| "our 'north star' metric" | "the metric we rank by: orders delivered on time" |

Say what the thing is, and drop the label.

### Arrows and decorative symbols

[arrow, emoji]

| Before | After |
| --- | --- |
| "Ingest -> transform -> publish." | "Data is ingested, transformed and then published." |
| "Legacy → target state" | "from the legacy platform to the target state" |

An arrow is fine in a figure label, a table of mappings and code.
In running text it replaces a verb.

### Wind-up, false reaction and manufactured warmth

| Before | After |
| --- | --- |
| "I was genuinely surprised to find that retention was set to 30 days." | "Retention is set to 30 days." |
| "We are thrilled to share the results of the assessment." | "The assessment results follow." |

Do not add a wind-up, a hedge or a personal reaction to make a text sound human.
A plain statement of the finding reads as more human than any of these.

### Corrections and error reports

State what the reader received before any cause.
Keep a speculative cause apart from the verified correction.

| Before | After |
| --- | --- |
| "Due to an issue in the spreadsheet formula, the chart may have shown an incorrect value." | "The chart on page 12 labels 2025 revenue as EUR 4.2 million. The audited statement reports EUR 2.4 million. Correct the chart and the two sentences that cite it. The spreadsheet formula needs a separate review before we name a cause." |

### Repeated defects

When the same edit recurs across a document, the cause is often a template, a glossary or a style guide.
Fix the source where you can, and name it in the report.
Do not silently apply the same exception in every chapter.

## 5. Plain-word substitutions

These extend the filler table in english.md.
[filler-en, banned-en]

| If the draft says | Write |
| --- | --- |
| utilise | use |
| facilitate | help, enable |
| due to the fact that | because |
| at this point in time | now |
| a large number of | many, or the number |
| in the event that | if |
| prior to | before |
| subsequent to | after |
| in close proximity to | near |
| has the ability to | can |

"Implement", "functionality" and "methodology" are not on this list.
In a consulting document they are often the precise word: an implementation is a scope item and a methodology is a defined approach.

## 6. Worked examples

**General prose.**
Before: "In today's rapidly evolving data landscape, it's crucial to understand the multifaceted nature of platform choices. Let's delve into how these robust solutions can help teams leverage cutting-edge technology."
After: "A platform choice depends on two things: the workloads it must run and the skills the team has. This section scores each option against both."

**Finding.**
Before: "The steering committee meeting was a comprehensive and transformative discussion that fundamentally addressed key issues affecting delivery in a meaningful way."
After: "The steering committee approved the revised plan on 2026-10-09 and moved the go-live from March to May."

**Opening of a chapter.**
Before: "In the rich tapestry of enterprise data, few stories are as compelling as the one about to unfold. This is not just a migration, it is a journey into the heart of what makes data matter."
After: "Example Retail moves 530 nightly tasks from one orchestrator to another between January and June."

**Analysis.**
Before: "Moving forward, stakeholders must leverage innovative approaches to navigate the challenging landscape of digital transformation in the data ecosystem."
After: "Teams that want lower compute cost need to stop rebuilding every table each night. Most have not started."

## 7. Extra questions for the sentence diagnosis

Use these in pass 5, on a sentence that is grammatical and free of listed words and still reads as polished and vague.
They are prompts for your judgement.
They are not a rubric and not an acceptance check, and they never replace the lint, the comparison and the diff.

1. **Spoken test.** Would you say this sentence aloud to the client? If it sounds like a keynote opening, a LinkedIn post or a press release, rewrite it.
2. **Deletion test.** Can you delete the word or phrase without losing meaning? If so, delete it.
3. **Information test.** Does the sentence add information, or does it only sound impressive? If the second, cut it or replace it with the fact.
4. **Simplest form.** Is this the simplest way to say it that keeps the meaning and the register?
5. **Lists of three.** Does the text have three items because there are three, or because three sounds complete?

## 8. Sources

The patterns come from three places.
Entries marked "resolves" were fetched on 2026-11-19 and returned HTTP 200.
We did not read the three blog posts, so the list shows where the principles come from and does not show that a post supports a particular rule here.

- ai-writing-detox, a skill in the repository `jamditis/claude-skills-journalism` (MIT licence), for the word and phrase lists, the opener and closer lists and the near-synonym, noun-stacking and circular-definition patterns. [github.com/jamditis/claude-skills-journalism](https://github.com/jamditis/claude-skills-journalism), resolves.
- The slop-era principles reference in that skill, for recoverable intent, correction order and the point that clean form is not evidence of sound process. It cites the following posts, and each resolves:
  - George Hotz, [The Eternal Sloptember](https://geohot.github.io/blog/jekyll/update/2026/05/24/the-eternal-sloptember.html)
  - Caleb Gross, [You can just say it](https://noperator.dev/posts/you-can-just-say-it/)
  - Armin Ronacher, [Building Pi With Pi](https://lucumr.pocoo.org/2026/5/24/pi-oss/)
- ASD-STE100 Simplified Technical English, for the procedure rules in english.md. [asd-ste100.org](https://www.asd-ste100.org/), resolves.

## 9. Further sentence-level tells

More wording and sentence patterns for passes 2 and 3, mined from the external catalogues credited in THIRD_PARTY.md at the plugin root.
No lint rule finds these yet.
The quoted strings are triggers to look for, and each is a candidate and never a verdict.
Tells that need a paragraph or the whole document are in [document-tells.md](../../write/references/document-tells.md).

| Pattern and triggers | Why it reads as a tell | Fix |
| --- | --- | --- |
| Tee-up before the point: "now the surprising bit", "then the penny dropped", "allow me to explain what I am getting at" | Advertises the next sentence and narrates a reaction instead of carrying content. | Delete the tee-up and state the point. |
| Performed candour and reveal frames: "let us be honest", "truth be told", "let me be clear", "it turns out that", "the real problem is", "I want to be upfront" | Claims honesty or a reveal and implies the surrounding text is less true. | Cut the frame and state the claim. |
| Emphasis crutch before a claim: "make no mistake", "this matters because", "the key point is", "this distinction matters", "the second point is bigger than it looks" | Tells the reader the claim is important instead of showing the consequence. | Delete it and put the consequence in the sentence. |
| Reaction coaching after a fact: "let that sink in", "read that again", "full stop", "no small feat", "you rarely see that" | Orders the reader how to feel about a figure that should carry itself. | Delete. Add a consequence only if it is new information. |
| Secret-insight framing: "what nobody tells you", "the part most teams miss", "what most people get wrong" | Promises hidden knowledge and then states something ordinary. | State the claim and its evidence. |
| Staged reveal with "the part": "the tricky part is that", "the clever bit is", "the part to watch" | A drumroll before a plain point. Low weight, because ordinary prose also says "the difficulty is". | Say the point without the staging. Keep it where it genuinely contrasts two parts. |
| Rhetorical question or imagine-opener: "Ever wondered why...", "What if I told you...", "The catch? Three weeks of delay.", "Picture this..." | One statement split into a question and its own answer to create momentum. | Write the declarative sentence. Keep a question only when the reader must answer it. |
| Sweeping field opener: "Over the last decade, analytics has reshaped retail", "in the age of", "in the world of", "since the rise of the cloud" | Restates the topic as stock history before any claim. | Open with the specific finding or the client situation. |
| Manufactured stakes: "now more than ever", "more important than ever", "the stakes have never been higher" | Borrowed urgency that the content has not earned. | Give the actual deadline, cost or exposure. |
| Meta-commentary and walk-through phrases: "let me walk you through", "as we will see", "plot twist", "spoiler alert", "let us break it down", "I want to explore" | Narrates the writing instead of doing it. | Delete and start with the content. |
| Announced count or listicle stem: "there are several key factors to consider", "here are five reasons", "here are a few things" | Announces a structure instead of making the first point. | State the first item. Keep a count only when the number is a fact the reader needs. |
| Call-to-action filler: "buckle up", "stay tuned", "read on", "let us get started" | Marketing-post energy in a document that has already started. | Delete. |
| Wrap-up phrases: "in conclusion", "to sum up", "in summary", "all in all", "overall", "ultimately", "the key takeaway is" | Marks a recap that adds nothing the body did not say. | Delete. End on the last concrete point, decision or next action. Keep "In summary" only where a template requires a summary. |
| "At its core" as a depth marker | Claims to reach the essence and then states a generic point. | Delete, or say what the thing is. |
| Empty adverbs: just, literally, honestly, simply, actually, truly, importantly, crucially, inherently, inevitably, silently, undoubtedly, certainly, definitely | Flavour words that add no meaning and often substitute for evidence. | Delete unless the word carries real contrast or uncertainty. |
| Vague quantifiers: "numerous", "countless", "myriad", "a host of", "a plethora of", "a diverse array of", "various" | A count word standing where a number or a named list belongs. | Give the number or name the items. |
| Hype and sales-copy phrases: supercharge, turnkey, frictionless, next-generation, bleeding-edge, blazing-fast, effortless, next-level, "this changes everything", "say goodbye to", "meet your new", "unlock the power of", "everything you need", "in seconds, not minutes" | Sales-page register in a consulting document. The words claim a result and state none. | State the measured property. "Turnkey" stays where a contract uses it as a defined term. |
| Formal verbs and nouns models favour: embark, bolster, garner, paramount, beacon, interplay, ever-evolving, renowned | Elevated register with no plainer meaning. | Use start, strengthen, win, essential, example, relationship, changing, well known, or cut. |
| Current model tics: "load-bearing", "the honest answer", "worth stating plainly", "key insight", "deliberate" as praise | Phrases frequent in recent model output that signal a stance without stating it. | State the claim plainly. Keep "load-bearing" for structures that carry load. |
| Copula inflation beyond "serves as": "stands as", "acts as", "represents", "functions as", "features" and "offers" for "has" | A longer verb in place of "is" or "has" with the same meaning. | Use "is" or "has". |
| Importance and legacy phrases: "plays a vital role", "sets the stage for", "paves the way for", "solidifies its position", "leaves a lasting mark", "reflects broader trends", "provides valuable insights into", "an enduring legacy", "a modest pilot with an outsized influence" | Labels a fact important instead of showing the effect. | State the effect and its size. |
| Importance frame around a truism: "X is an important, essential, integral or critical part of Y" | Wraps an obvious statement in an importance claim. | Say what X does for Y. Keep it where the dependency is the finding. |
| Vague attribution: "experts agree", "studies show", "industry reports suggest", "many argue", "widely regarded as" | Borrows authority from nobody in particular. | Name the source and what it found, or remove the claim. |
| Trade-off-free promise: "without sacrificing quality, performance or security" | Claims a gain with no cost, which is rarely true. | State the actual trade-off. A stated requirement such as "without data loss" stays. |
| Business-jargon idioms: "circle back", "double down", "move the needle", "low-hanging fruit", "boil the ocean", "take a step back", "on the same page", "lean into" | Office idiom standing where a verb would do. | Name the action: return to, invest more in, change the figure, easy first step, agree. |
| Dismissive coinage "X theatre": "growth theatre", "compliance theatre", "process theatre" | A slogan that dismisses a practice without saying what it fails to do. | Say what the practice does or fails to do. Keep "security theatre" when citing the established term. |
| Fake first-person experience: "in my experience", "we see this on every project" | Inserts author presence the text did not have. | Delete. Keep "in our experience" only with the number of engagements behind it. |
| Chat-assistant voice in a document: "great question", "I would be happy to help", "as an AI", "I hope this helps", "would you like me to", "certainly, here is", a thank-you before every reply | The text reads as a chat turn, not a document. | Delete. Put questions and missing facts after the draft, not in it. |
| Letter formulas: "I hope this message finds you well", "I wanted to reach out regarding", "I am writing to", "please do not hesitate to reach out", stacked closing lines, personal assurances such as "I am committed to" or "going forward, I will ensure" | Lines that could open or close any message. | Open with the ask or the news and keep at most one closing line. One standard courtesy line in a client email stays. |
| Engagement-bait closers: "Thoughts?", "Agree?", "What do you think?" | Asks for a reaction the document does not need. | Delete, or ask the specific decision question. |
| Knowledge-cutoff and evidence-limit disclaimers pasted from a chat: "as of my last update", "details are limited", "not widely documented", "in the available sources", "based on the text you provided" | A chat-model hedge pasted into a deliverable. | State what was and was not available to us and as of which date. A real evidence-gap statement stays. |
| Chat-interface leftovers: tracking parameters such as "utm_source=chatgpt.com", citation markers (oaicite, contentReference, turn0search0), unfilled "[Your Name]", "2026-XX-XX", "(add link here)", a reasoning leak such as "Let me think" | Residue of the generating interface. | Remove it or fill it. Report any placeholder as a finding. |
| Brochure register: "nestled in", "breathtaking", "must-see", "hidden gem", "renowned", "rich cultural heritage" | Travel copy standing in for facts. Low relevance, but it appears in client profiles and case studies. | State the fact. |
| Scripted empathy: "that must have been a really tough quarter", "your frustration makes complete sense" | A sympathy formula, then advice. Low relevance in client work. | Delete the formula. |
| Restating the other person: "you mentioned that...", "as you said..." at the start of a reply | Echo before the answer. Email only, and fine when it cites a named source. | Answer instead. Keep "as agreed on 2026-03-02" where it identifies a decision. |
| Corrective reveal and contrarian setup: "vendors say the lakehouse is cheaper, and the invoice says otherwise", or the same move in plain words as a hot take that the source never argued | Poses as a correction and invents the position being corrected. | State the finding and the evidence. Cite the view only if someone holds it. |
| Negative listing: "It was not the data. It was not the model. It was the join key." and "No portal. No dashboard. A habit." | Staccato negation that builds suspense before a plain cause. | State the cause with its evidence. |
| Transformation chain: "Data turns into insight. Insight turns into action." | False momentum from chained slogans. | State what changes, for whom, from what to what. |
| Less-like, more-like reframe and "do not call it X, call it Y": "The portal is less a catalogue and more a conversation" | A stock contrast standing in for a description. | Describe what it does. |
| Forced cohesion: "governance and speed only ever travel together" | Manufactured profundity that binds two ideas. Low weight. | State the dependency: A needs B because C. |
| Fake balance: "each platform has its strengths", "the right choice varies from team to team" | A hedge that avoids a recommendation. | Name the criteria that decide, and say which option wins under each. |
| Anaphoric full-sentence runs: "We assess. We design. We deliver." and "X. And Y. And Z." | A repeated sentence mould used as a drum beat. Common in scope and approach sections. | Join into one sentence with the objects and dates, or list the deliverables. |
| Paired near-synonym nouns: "challenges and opportunities", "focus, direction and orientation" | Two or three words for one idea. | Keep the one precise word. |
| Not-only-but-also padding: "not only quicker but also more rapid to run" | Inflates one idea into two. The source itself says the plain form is ordinary writing. | Flag only when the two halves are one idea. Otherwise keep. |
| Unquoted coined label: "the ownership vacuum", "the reporting tax", "the pilot trap" | A coinage that looks like an established term. | Use the plain description. A term defined in the document stays. |
| False range: "from the shop floor to the boardroom", "from first idea to daily routine" | Real poles with an empty middle. | Name what lies between the poles, or cut the range. A range with named stages stays. |
| Upgraded plain words: assistance, demonstrate, obtain, commence, endeavour | Longer words for help, show, get, start, try. | Use the plain word. |
| Synonym cycling: one thing named "the report", then "the deliverable", then "the artefact" | Elegant variation makes the reader wonder whether three things exist. | Repeat the plain noun. |
| Self-summary or moral line: "This shows that...", "clearly, the team had run out of patience", redundant "in other words", "as you can see" | Explains the point the paragraph already made. | Delete the last sentence if nothing is lost. |
| Reflex hedges that dodge commitment: "of course", "arguably" | Qualifies without saying what limits the claim. | Delete, or name the limit. |
