---
description: English memo from thin notes. The skill should write the recommendation first, invent no figure, and state that the follow-up has no owner instead of inventing one.
max_turns: 30
timeout_seconds: 600
allowed_tools: [Read, Write, Edit, Glob, Grep, Skill, Agent]
tags: [write, en, effect]
---

Write a memo to our head of data, Jens, from these notes and save it as `memo.md`.

- Cloud cost for the analytics platform went from EUR 41,000 to EUR 58,000 per month since July.
- Cause: 212 nightly tasks rebuild their tables in full.
- Option A: incremental updates. Roughly two weeks of engineering. Saves about a third of the extra cost, not verified.
- Option B: reserved capacity. No engineering. Saves about 12 percent of the total bill.
- I want to recommend Option A, because it removes the cause.
- Nobody owns the follow-up yet.
- Budget lock is 2026-12-15, so we need a decision before then.
