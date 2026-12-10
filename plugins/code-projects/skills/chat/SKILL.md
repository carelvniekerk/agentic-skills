---
name: chat
description: >-
  Answer questions about the user's Claude Code projects on this Mac from their usage statistics: tokens and dollar cost per project, per model, per day and per session.
  Make sure to use this skill whenever the user asks what a project cost, how much they spent on Claude Code this week or month, which project uses the most tokens, how their usage split between models, subagents and the advisor, or says "chat to my project stats", even if they do not say "stats".
  Not for the cost of a single API call in code, for Claude pricing questions or for reading what was said in a session.
allowed-tools: Bash(uv run -q --no-project --script ${CLAUDE_PLUGIN_ROOT}/scripts/report.py *)
---

# Chat to your project statistics

Answer from the report this one command prints, and from nothing else.
Do not open, search or list transcripts or memory files: they hold client material, and the report already counts them.

## Get the figures

Start with the totals of every project:

```bash
uv run -q --no-project --script ${CLAUDE_PLUGIN_ROOT}/scripts/report.py --summary
```

For the days, sessions and models of one project, use its `name` from that output:

```bash
uv run -q --no-project --script ${CLAUDE_PLUGIN_ROOT}/scripts/report.py --project "<name>"
```

The window is the transcript retention period.
Add `--days N` for a shorter one.
A window longer than the retention period cannot show more, because Claude Code has deleted the older transcripts.

## Answer

- Give the number first, then the window it covers, such as "$41.20 in the last 30 days".
- Say that dollar figures are estimates at API list prices dated `prices_as_of`, once per conversation. A subscription is not billed per token.
- Name any model in `unpriced_models`, because its tokens are missing from every dollar total.
- `cost_usd` includes `subagent_cost_usd` and `advisor_cost_usd`, so do not add them to it.
- If the question needs something the report does not hold, say so.

## Prohibitions

| Prohibited | Reason |
| --- | --- |
| Reading or searching a transcript or memory file | The report is the only source, and the files hold client material |
| Guessing a figure the report does not give | A made-up cost looks like a measured one |
