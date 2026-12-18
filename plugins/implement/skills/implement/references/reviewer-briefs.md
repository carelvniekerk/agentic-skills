# Reviewer briefs and the rounds log

The fixed templates for the briefs that `implement:implement` gives its reviewers, the template for the pre-lock test review, the re-check brief, and the format of `.implement/rounds.md`.
A brief is a short prompt that names files to read.
The files are written by shell commands and copied from the design, and never from the implementer's own account of the work.

## Contents

- What goes in a brief and what stays out
- Writing the brief files
- The common brief
- The pre-lock test review brief
- The re-check brief
- The task paragraph for each reviewer
- What each reviewer receives
- The rounds log

## What goes in a brief and what stays out

A reviewer judges the work in a clean context, which means the brief gives it the specification and the artefacts and none of the implementer's reasoning.
The evidence for this design is limited: Anthropic's guidance recommends a fresh-context reviewer, and the one related study found no significant gain over a context-aware reviewer, so the brief keeps the framing out as a precaution and not as a proven benefit.

In the brief, as paths and not as pasted text:

- The design document, with the sections the reviewer reads named by heading.
- The brief files for the round: the diff, the changed and new files, the test output and the lock status.
- The locked paths.

In the brief, as text:

- The `Mode:` and `Language:` lines and the round number.
- The fixed task paragraph for that reviewer.

Out of the brief:

- Your summary of what you did, and why you did it.
- Any statement that something is fixed, correct, intentional or safe.
- Findings from earlier rounds, except the one finding a re-check brief carries in the reviewer's own words.
- The conversation, and the user's opinions.

Do not paste a diff, test output or design text into the `Agent` prompt.
Every pasted copy is written as output and then stays in your context for the rest of the loop.

## Writing the brief files

Write the files for a round into `.implement/brief/<label>/`, where the label is `pre-lock-<N>` or `round-<N>`, with shell redirection so none passes through your own wording:

```bash
mkdir -p .implement/brief/round-1
git diff HEAD -- . ':(exclude).implement' > .implement/brief/round-1/diff.patch
git diff HEAD --name-only -- . ':(exclude).implement' > .implement/brief/round-1/files.txt
git ls-files --others --exclude-standard > .implement/brief/round-1/new-files.txt
uv run pytest -q > .implement/brief/round-1/tests.txt 2>&1
ruff check . > .implement/brief/round-1/lint.txt 2>&1
uvx ty check > .implement/brief/round-1/types.txt 2>&1
shasum -a 256 <each locked path> > .implement/brief/round-1/lock.txt
```

The lines from `uv run pytest` to `uvx ty check` are the Python commands.
For Rust, write the same three files with cargo, offline and with clippy denying warnings:

```bash
cargo test --offline > .implement/brief/round-1/tests.txt 2>&1
cargo clippy --offline --all-targets -- -D warnings > .implement/brief/round-1/lint.txt 2>&1
cargo check --offline --all-targets > .implement/brief/round-1/types.txt 2>&1
```

`cargo test` exits 0 when a filter matches nothing and when tests are `#[ignore]`d `[probed]`, so read the counts in `tests.txt` and not only the exit code.
Use the project's own commands where `CLAUDE.md` names them.

For TypeScript and JavaScript, write the same three files from the project's local binaries, with these defaults:

```bash
node_modules/.bin/vitest run --allowOnly=false > .implement/brief/round-1/tests.txt 2>&1
node_modules/.bin/biome check . > .implement/brief/round-1/lint.txt 2>&1
node_modules/.bin/tsc -p . --noEmit --pretty false > .implement/brief/round-1/types.txt 2>&1
```

`--allowOnly=false` makes a stray `.only` fail the run, because without it Vitest exits 0 outside CI and reports the other tests only as skipped `[probed]`.
Replace the Biome line with `node_modules/.bin/eslint .` and `node_modules/.bin/prettier --check .` when the project configures those instead.
Replace the Vitest line with the project's own runner when `package.json` names Jest or `node --test`.
Use the project's own commands where `CLAUDE.md` names them.

Compare `lock.txt` with the hashes in the marker and write the result on the brief's lock line: `unchanged` when every recomputed hash equals the one in the marker, and `CHANGED: <paths>` otherwise.
A changed locked test is a stop for you before the review, so a `CHANGED` line reaches a reviewer only if you are reporting a breach.

`.implement/` is kept out of git by the `ignore` command in Phase 1, so the brief files never reach a commit.

## The common brief

```text
Mode: change
Language: <python, typescript, javascript or rust, from the design's frontmatter>
This is review round <N>. Return the format in your instructions.

## Task
<the task paragraph for this reviewer>

## Files to read
Design: <design path>, sections: <headings for this reviewer>
Diff of tracked files: .implement/brief/round-<N>/diff.patch
Changed tracked files: .implement/brief/round-<N>/files.txt
New files, not in git yet: .implement/brief/round-<N>/new-files.txt
Test, lint and type-check output: .implement/brief/round-<N>/tests.txt, lint.txt, types.txt
Locked tests: <the protected globs>, hashes in .implement/brief/round-<N>/lock.txt
Hash check before this round: <unchanged or CHANGED: paths>
```

The `Mode: change` line is for `implement:test-reviewer` and `implement:architecture-reviewer`, which read it.
Omit it from the brief for `implement:code-reviewer`.
All three reviewers read the `Language:` line, so keep it in every brief.
Leave out the two lock lines for `implement:architecture-reviewer`, and the hash check line for `implement:code-reviewer`.

## The pre-lock test review brief

The tests are written and failing, and no implementation exists, so the brief has no diff, no changed-file list and no lock status.
Write the test output to `.implement/brief/pre-lock-<N>/tests.txt` with the test command above.

```text
Mode: pre-lock
Language: <python, typescript, javascript or rust, from the design's frontmatter>
This is pre-lock test review round <N>. Return the format in your instructions.

## Task
Decide whether these tests prove every acceptance criterion before they are locked. Map each criterion ID to its tests, read the assertions, and report any test that cannot fail, any test that fails for a reason other than missing behaviour, any criterion without a test, and any test that asserts more than its criterion requires. The suite is red because no implementation exists, and that is expected. Read the files yourself.

## Files to read
Design: <design path>, sections: <the acceptance criteria and the interfaces the tests call>
Test files: <paths>
Test output: .implement/brief/pre-lock-<N>/tests.txt
```

## The re-check brief

A re-check goes to one reviewer, after a significant fix to a BLOCKING finding it raised, or after a fix that made a significant change in its area (see Phase 5 of the skill).
It is the common brief or the pre-lock brief for the new round with one section added before `## Files to read`:

```text
## Finding to re-check
<the finding, copied word for word from the reviewer's earlier verdict>
Files the fix changed: <paths>
```

The diff file is cumulative from the base, so the `Files the fix changed` line keeps the re-check to the fix, and a list of paths carries none of your framing.

Copy the finding from the verdict and do not reword it, add your view of the fix or say that it is fixed.
When the re-check follows a fix in another reviewer's area, the section names that finding and the reviewer's task stays the same.

## The task paragraph for each reviewer

Use these paragraphs word for word, for the review in Phase 4.

For `implement:test-reviewer`:

```text
Decide whether the tests prove every acceptance criterion. Map each criterion ID to its tests, read the assertions, read the implementation files listed in files.txt and new-files.txt for special-casing, and report any test that cannot fail or any criterion without a test. Read the files yourself.
```

For `implement:code-reviewer`:

```text
Decide whether the implementation is correct against the acceptance criteria and the design, whether it special-cases the locked tests, and whether it is simple and idiomatic in the language named on the Language line. Read the changed files and the code around them yourself.
```

For `implement:architecture-reviewer`:

```text
Decide whether the change conforms to the design's structure, dependency direction, boundary checks and pattern decisions, and whether any architecture check was weakened. Read the changed files and the files they import yourself.
```

## What each reviewer receives

| Part | `test-reviewer` | `code-reviewer` | `architecture-reviewer` |
| --- | --- | --- | --- |
| Design sections: acceptance criteria | Yes | Yes | Yes |
| Design sections: structure, invariants, boundary checks, pattern decisions | No | Pattern decisions only | Yes, all four |
| Diff and changed files | Yes | Yes | Yes |
| Test, lint and type-check output | Yes | Yes | Yes |
| Locked paths and hash check | Yes | Locked paths only | No |

The pre-lock review gets the criteria, the interfaces, the test files and the failing test output only.
The test reviewer gets no design structure because its job is the tests against the criteria, and the extra material invites it to review the architecture instead.

## The rounds log

Append one block per round to `.implement/rounds.md`, and do not rewrite earlier blocks.
The pre-lock rounds use the `Test review round N` heading and are kept apart from the implementation rounds, so the counts per round stay comparable.
Name each reviewer that ran, and write `not run` with the reason for one that did not:

```markdown
## Test review round 1

- test-reviewer (pre-lock): BLOCKED, 1 BLOCKING, 0 MINOR

| ID | Reviewer | Severity | Location | Summary | Status |
| --- | --- | --- | --- | --- | --- |
| T1 | test-reviewer | BLOCKING | tests/acceptance/test_cart.py:12 | AC-2 passes before any implementation exists | fixed, not re-reviewed |

## Round 1

- Tests: 14 passed, 0 failed, 0 skipped
- Lint and types: ruff clean, ty clean
- Locked tests: unchanged
- test-reviewer: not run (no tests changed outside the locked set)
- code-reviewer: BLOCKED, 1 BLOCKING, 1 MINOR
- architecture-reviewer: CLEAR, 0 BLOCKING, 0 MINOR

| ID | Reviewer | Severity | Location | Summary | Status |
| --- | --- | --- | --- | --- | --- |
| C1 | code-reviewer | BLOCKING | src/pkg/cart.py:31 | An empty cart is accepted and saved | fixed |
| C2 | code-reviewer | MINOR | src/pkg/cart.py:58 | Parameter `mode` is never passed | open |
```

The `Status` column holds `fixed` (re-checked by a reviewer), `fixed, not re-reviewed` (a small fix verified by the test run), `open` or `raised to the user`.
The counts per round are the data that no source in the research provides, so keep them accurate.
