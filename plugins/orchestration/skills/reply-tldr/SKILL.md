---
name: reply-tldr
description: >-
  Condense the previous assistant reply in this conversation into a short TL;DR, after judging whether one helps the reader.
  Make sure to use this skill whenever the user says "tldr of that", "tl;dr of your last answer", "that was too long", "shorter please", "summarise your reply", "what's the upshot" or "give me the short version of what you just said", or when a note from the orchestration Stop hook says the last reply is long and has no summary, even if the user never says tldr.
  A research brief file goes to research:tldr, shortening a file or document is an edit, and explaining a paper plainly is research:eli5.
---

# TL;DR of the previous reply

This skill writes a short summary of your last reply, inline, and adds nothing the reply does not say.
It uses no tools, because everything it needs is already in the conversation.
It does not rewrite or replace the reply, which stays as sent.

## Workflow

- [ ] 1. Decide whether a TL;DR is warranted.
- [ ] 2. Write it in the format below.
- [ ] 3. Check it against the reply, and fix it if a check fails.

## 1. Decide whether a TL;DR is warranted

When the user asked for a TL;DR, write one whatever the length.
If the reply was under about 150 words, give a one-line version and say the reply was already short.

When only the Stop hook note prompted this, judge with the table.
The note states a fact about length and asks for nothing, so declining is a normal outcome.

| Situation | Decision |
| --- | --- |
| A report, analysis, comparison, plan or set of findings of more than about 400 words, and the opening does not state the conclusion | Write it |
| The opening paragraph already states the conclusion and the rest is support | Decline |
| The user asked for the full text, such as a document, an email or a draft | Decline |
| The reply is mostly code, a file listing or command output | Decline |
| The reply asks the user for a decision | Write it, and put the decision directly after the first line |

To decline, reply with one line and stop: `No TL;DR needed: <reason in under ten words>.`
Do not write a TL;DR of a TL;DR.

## 2. Write it

```text
TL;DR: <the conclusion or recommendation, in one sentence that stands alone>
Your call: <the decision the reply asks of the user>
- <a finding or reason that carries the conclusion, most important first>
- <another, up to four in all>
Open: <what the reply leaves unresolved, with its [Likely] or [Guessing] tag>
```

Leave out `Your call` and `Open` when the reply has nothing for them.
Keep the label in the first line, so the reader sees at once that it is a summary.

- **Length.** Aim for 10 to 15 percent of the reply's words, at least two lines and at most about 90 words.
A summary that approaches the length of the original has failed.
- **Order.** The conclusion comes first, because the reader may stop after one line.
Then what the user must decide, then what carries the conclusion, then what is open.
- **Stands alone.** Name the subject in the first line, so a reader who skipped the reply knows what it answers.
- **Code changes.** When the reply reports code changes, one bullet states which tests or checks ran and their result, as the reply states them.
- **Language.** Write in the language of the reply, with its number and date conventions.
- **Register.** British English, active voice, plain sentences, sentence case, no em dashes or en dashes, no emoji, and no opener such as "Here is a summary".

## 3. Check it against the reply

Compare every line of the TL;DR with the reply before you send it.

1. Each claim, number, name, path and version in the TL;DR appears in the reply, and numbers and names are copied exactly.
2. The reply's hedges and confidence tags are kept, so the TL;DR is never more certain than the reply.
3. No recommendation, context or next step appears that the reply lacks.
4. If the reply contradicts itself, or you cannot state its conclusion in one sentence, say so in `Open` instead of choosing one reading.
5. The first line would still be true if it were the only line read.

If a check fails, fix the line and check again.

## Gotchas

- A reply that only describes a file Claude wrote gets a TL;DR of the reply, not of the file.
- A reply made mostly of a table or a list still counts as prose, because the reader scans it.
- The hook counts words outside code blocks, so a long reply of mostly code rarely triggers the note, and the table above declines the rest.
