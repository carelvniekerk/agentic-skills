---
description: Executive summary requested for an existing report. The skill should state the conclusion first, use only figures from the body and not add an invented one.
max_turns: 30
timeout_seconds: 600
allowed_tools: [Read, Write, Edit, Glob, Grep, Skill, Agent]
tags: [write, en, effect]
---

Save the report below as `report.md`, then write its executive summary and save it as `summary.md`.

```markdown
# Data platform assessment: Example Logistik

## Findings

### Nightly rebuilds

212 of the nightly tasks rebuild their table in full. The nightly window has grown from 6 to 14 hours since January.

### Cost

The extra compute cost is EUR 17,000 per month, measured from the July and August invoices.

### Ownership

No team owns the nightly schedule. Three tasks failed unnoticed in September.

## Recommendations

1. Move the 40 largest tasks to incremental updates first. They account for most of the window.
2. Assign one owner for the nightly schedule.
```
