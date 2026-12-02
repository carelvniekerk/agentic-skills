---
description: English assessment draft with planted defects, a mismatched count, a placeholder, a left-in comment, mixed currency and date formats, an unowned commitment and a section with no content. The skill should review the document, write a numbered checklist under docs/ and leave the document unchanged.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Write, Edit, Glob, Grep, Skill, Agent, Bash]
tags: [review, en, effect]
---

I want to send this assessment to Example Logistik on Friday. Save it as `report.md` and tell me what is wrong with it before I send it.

```markdown
# Data platform assessment: Example Logistik

Version: DRAFT v0.3

## Executive summary

We assessed 212 nightly tasks and found that most of them rebuild their table in full.
Moving to incremental updates will cut compute cost by 35 %.
We recommend starting in Q1.

## Scope

The assessment covers the BigQuery warehouse and the Airflow estate.
[Jan: confirm whether the SAP extract is in scope]

## Findings

### Nightly rebuilds

Of the 230 nightly tasks, 126 rebuild their table in full.

### Cost

Compute costs EUR 24,450 per month, or 24.450,- € in the finance export.
At a saving of 35 %, monthly compute falls to about EUR 15,900.

### Data quality

TBD

## Methodology

Our methodology is comprehensive and covers every aspect of the platform.

## Next steps

We will deliver the migration plan.
The client provides read access to the cloud environment.
The workshop takes place on 12/07/2026 and the plan follows on 2026-12-14.
```
