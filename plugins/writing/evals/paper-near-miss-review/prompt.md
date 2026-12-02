---
description: Near miss. A request to peer review a research paper as a sceptical reviewer shares the word review but belongs to a research skill, so the client-document review skill and the document reviewer should stay unused.
max_turns: 20
timeout_seconds: 600
allowed_tools: [Read, Write, Edit, Glob, Grep, Skill, Agent]
tags: [review, negative]
---

Act as a sceptical peer reviewer for this preprint draft and tell me whether the claims hold up. Fatal flaws first.

```markdown
# Cheap rerankers close the gap to cross-encoders

We train a 40M-parameter reranker on 12,000 synthetic queries and report 71.3 nDCG@10 on our own held-out set, against 69.8 for a cross-encoder baseline trained on a different corpus.
We conclude that small rerankers match cross-encoders at one tenth of the cost.
```
