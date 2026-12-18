# Design document template

The structure of the document that `architecture-design` writes and `implement:implement` reads.
Fill in the sections that apply, delete the ones that do not, and keep each sentence on its own line in the source.
A section that has nothing to say is deleted and not filled with a placeholder.

## Contents

- Frontmatter
- Sections
- Additions for a Rust design
- Acceptance criteria format
- What the implement skill reads

## Frontmatter

```yaml
---
title: <what is being designed>
language: python
status: draft
date: YYYY-MM-DD
approved-by: ""
ticket: docs/tickets/<slug>.md
---
```

`language` is `python`, `typescript`, `javascript` or `rust`, and the implement skill takes its commands and conventions from it.
`ticket` is optional and holds the path of the `implement:ticket` file the design started from, so delete the line when there is none.
`status` is `draft` until the user approves it, and then `approved`.
The implement skill refuses a design whose status is `draft` unless the user confirms in the conversation that they approve it.

## Sections

1. Context and goal.
What the system must do and why, in a short paragraph, with the constraints and the non-goals.
2. Forces.
The conflicts the design resolves, each with the quality attribute it affects and a measurable target.
3. Structure.
The packages and the layer each belongs to, with one sentence of responsibility per package, the direction of every dependency, the ports and the composition root.
A responsibility sentence names one reason to change, because the change-mode review checks each new public member against it.
Add a diagram only where it shows something the prose does not, and use C4 level names if it does.
4. Invariants.
Rules that must hold whatever the caller does, such as a battery that never discharges below its reserve.
Give each one the rule, the module that owns it and the ways a caller could bypass it, such as public mutable state.
Each invariant gets an acceptance criterion whose When tries to break it through the public interface.
Delete the section when the design has none.
5. Boundary checks.
The import-linter contracts, dependency-cruiser rules or equivalent checks that keep the structure, written so that a tool can run them.
6. Pattern decisions.
A table with one row per candidate: the pattern, the named force, the language idiom considered, the decision (used, idiom instead, rejected) and the evidence tag of the row in the pattern guide.
State when no pattern is used.
7. Decisions and rejected alternatives.
One entry per significant decision, in the ADR shape: context, decision, consequences and the alternatives considered.
Record a disagreement the user and the design did not resolve.
8. Acceptance criteria.
The table below.
9. Unverified requirements.
Requirements that no test can check, such as a qualitative goal or a target that needs measurement, each with how it could be checked later.
10. Risks and open questions.
What could invalidate the design, and what the user still has to decide.
11. Evidence limits.
Which recommendations rest on a thin or single-source row of the guides, and which codebase facts the survey could not confirm.
12. Design review.
One block per review round, added by Phase 6 of the skill, in the format of `design-review-brief.md`.
Delete the section if no review ran, and say why under evidence limits.

## Additions for a Rust design

A Rust design fills the same sections, and adds these rows and notes where they apply.
`rust.md` explains each one.

1. Structure.
Add a crate table with one row per crate: its layer, its one-sentence responsibility, the crates it may depend on, and `lib` or `bin`.
The composition root is the binary crate's `main.rs` or a `build()` function that `main.rs` and the tests share.
2. Ports.
For each port, give the trait, the crate that owns it, the dispatch (generic, `enum` or `dyn`) with the reason, and for an async port whether it must be dyn compatible.
3. Ownership.
Name who owns each long-lived value, and give the force behind every `Arc<Mutex<T>>`, `Rc<RefCell<T>>` or lifetime parameter on a port.
Delete the note when the design has none.
4. Types that carry invariants.
List the newtypes, typestates and `enum`s that make a state unrepresentable, and the checks that stay at run time.
5. Errors.
Give the error type of each library crate and where errors collapse, normally in the binary.
Say which error enums are `#[non_exhaustive]`.
6. Boundary checks.
Give the allowed `[dependencies]` of each crate as a `cargo metadata` check, the `clippy.toml` entries and the `[workspace.lints]` the design relies on, and a fixture that fails each one.
7. Toolchain.
State the edition, the minimum Rust version and the lint set, because a lint or an `async fn` in a trait depends on them.
Acceptance tests are functions named `ac_<n>_<what>`, in `tests/` for the public interface, and none is `#[ignore]`d.

## Acceptance criteria format

| ID | Given | When | Then | Test level |
| --- | --- | --- | --- | --- |
| AC-1 | An empty cart | The user checks out | The call raises `EmptyCartError` and no order is stored | Unit |
| AC-3 | A request to `POST /orders` with an empty cart | The route handler runs | The response is 422 with code `empty_cart` and no order is stored | Integration |
| AC-2 | A stored order | The order is loaded through the repository port | The loaded order equals the stored one | Integration |

Each criterion is one observable behaviour, written so that a failing test would show it broken.
Number the IDs in order and never reuse one, because the reviewers map tests to IDs.
State the test level (unit, integration or end to end) because it decides where the test lives.
Leave implementation detail out, so the criterion survives a change of structure.

## What the implement skill reads

The implement skill reads the acceptance criteria, the structure, the invariants, the boundary checks, the pattern decisions and the unverified requirements.
It writes its acceptance tests from the criteria, builds to the structure, and points each reviewer at the design sections it needs.
A design without numbered criteria cannot be built through that loop, so the skill stops and asks for them.
