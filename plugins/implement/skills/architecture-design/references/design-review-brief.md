# Design review brief and log

The fixed brief that `architecture-design` gives `implement:architecture-reviewer` in design mode, and the format of the review log in the design document.

## Contents

- What goes in the brief and what stays out
- The brief
- The review log

## What goes in the brief and what stays out

The reviewer judges the document as a reader who was not in the conversation would.
The brief gives it the document and nothing about how the document was reached.

In the brief:

- The path of the design document, which the reviewer reads whole.
Do not paste the document, because every pasted copy stays in your context.
- The path of the repository, so that the reviewer can read the code the design touches.
- The fixed task paragraph below.
- The reporting line as the last line, because the reviewer only reports steps when its brief asks it to, and the line carries no judgement about the design.

Out of the brief:

- Your summary of the design, and why you chose it.
- Any statement that a decision is settled, correct or intentional.
- Findings from earlier rounds, except the one finding a re-check carries word for word from the earlier verdict.
- The conversation, the user's opinions and the survey agents' reports.

The survey findings that matter are already in the document, under context and evidence limits.
If a claim in the document can only be checked against the survey, the reviewer reports it under `Not judged`, and that is acceptable.
The design file holds no review log while the review runs, because the skill writes the log only when the review ends, so the reviewer never reads an earlier round's findings in it.

## The brief

Use the task paragraph word for word.

```text
Mode: design
This is design review round <N>. Return the format in your instructions.

## Task
Decide whether this design is complete, testable and justified: dependency direction, boundary checks a tool can run, pattern decisions with a named force, measurable quality targets, and acceptance criteria that a test could check. Read the code the design touches yourself, and say what you could not check.

## Repository
<path>

## Design document
<path of the design document>

Progress reporting: call mcp__savvy-progress__step twice, with total: 1 and done: 0 now and done: 1 when you return. It only draws a progress bar.
```

A re-check in the one extra round adds this section before `## Repository`, with the finding copied word for word from the earlier verdict:

```text
## Finding to re-check
<the finding as the reviewer wrote it>
Sections the fix changed: <headings>
```

## The review log

When the review ends, write one block per round to the `Design review` section of the design document:

```markdown
### Round 1

- Verdict: BLOCKED, 2 BLOCKING, 1 MINOR

| ID | Severity | Section | Summary | Status |
| --- | --- | --- | --- | --- |
| A1 | BLOCKING | Boundary checks | The `adapters` to `domain` boundary has no import-linter contract | fixed |
| A2 | BLOCKING | Pattern decisions | Factory has no named force | raised to the user |
| A3 | MINOR | Forces | The latency target has no measurement method | open |
```

The `Status` column holds `fixed` (re-checked by a reviewer), `fixed, not re-reviewed` (a small fix), `open` or `raised to the user`.
When the design keeps a decision a finding disputes, the status is `raised to the user` and the reason sits in the summary.
