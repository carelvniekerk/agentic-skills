# Review of the implement plugin against the five design concepts

Date: 2026-12-05.
Scope: `plugins/implement`, with most weight on `skills/architecture-design` and `agents/architecture-reviewer.md`.
Tick an item to accept it, strike it to dismiss it, or answer by number.

## Source and how far to trust it

The five concepts come from the knowledge-base article "Five design concepts for reviewing AI-generated code" in `~/Knowledge Base/wiki/software-design/`.
It was compiled by Claude from one ArjanCodes video, "5 Software Design Concepts Every (Vibe) Coder Needs to Know", and I read the article and not the raw transcript.
The concepts are coupling, cohesion, abstraction, encapsulation and separation of concerns.
The article's own first open question says nothing shows that these questions improve agent output.
Every recommendation below that rests on the video is tagged `[Likely]` and should be treated as untested.

## What is already covered

- Coupling at module level: `architecture-reviewer.md` change mode flags a concrete low-level class built inside a high-level module and a framework object entering the core, and the design must record import contracts a tool can run.
- Separation of concerns: layers, ports, one composition root and boundary checks in `architecture-design` Phase 3, plus MVC in `typescript.md`.
- Encapsulation at module level: change mode flags "a public name that now exposes an internal detail".
- The video's advice to give the agent boundaries and the reasons for them: the design's decisions section follows the ADR shape, and `implement:implement` reads the structure and boundary checks.

## Gaps against the five concepts

1. [x] **Cohesion has no check anywhere.**
The only mention is the ban on numeric limits (`architecture-checks.md`, "Coupling and cohesion", and both reviewer files).
Change-mode check 2 compares new files and imports with the package-to-layer assignment, so a method appended to an existing class in an existing module passes it.
`code-reviewer.md` check 3 looks for unnecessary abstraction, not for misplaced responsibility.
The video's main failure mode, an agent adding the next feature to whatever class already exists, therefore passes every reviewer in the loop.
Proposed change, with no new agent, round or threshold:
   - `design-template.md`, Structure: one sentence of responsibility per module.
   - `architecture-reviewer.md`, design mode: a module with no responsibility sentence is MINOR.
   - `architecture-reviewer.md`, change mode check 2: a new public function or method in a module whose stated responsibility does not include it is BLOCKING.
   [Likely] this catches the case, because the reviewer reads the diff and the design. Untested.

2. [x] **Invariants have no owner.**
`design-template.md` has no section for rules that must always hold, and acceptance criteria are behaviours with a test level.
`test-reviewer.md` maps criteria to tests and weak assertions, and nothing asks what enforces a rule across all callers.
Proposed change:
   - New template section "Invariants": the rule, the module that owns it and the ways a caller could bypass it, deleted when none apply.
   - Each invariant gets an acceptance criterion whose When attempts the violation through the public interface.
   - `architecture-reviewer.md`, design mode: an invariant with no owner or no criterion is BLOCKING, in line with the existing rule for untestable criteria.
   - Change mode: mutable public state on the module that owns an invariant is BLOCKING.
   [Likely] useful. The cost is one more template section.

3. [x] **The implement loop has no rule for where new behaviour goes.**
`skills/implement/SKILL.md` Phase 3 says "add nothing the criteria do not ask for" and is silent on placement.
Proposed change: one line in Phase 3 saying that before adding a method or branch to an existing class or module, check it against that module's responsibility in the design, and otherwise create a new unit and name it in the report.
It depends on item 1.
[Guessing] whether the implementer behaves differently, because the claim that agents append by default is one speaker's and has no measurement behind it.

4. [x] **Enforce encapsulation with a tool, as the design already requires for boundaries.**
Python: ruff rule `SLF001` (private-member-access) exists in ruff 0.17.6, and your global `~/.config/ruff/ruff.toml` selects `ALL` with no `SLF` entry in its ignore list, so it is already active.
A project `ruff.toml` replaces the global file, so a design should record `SLF001` under Boundary checks and say the project file must keep it.
Add `# noqa: SLF001` on a boundary to the "weakening the checks" list in change-mode check 3, next to `type: ignore`.
TypeScript: name only the language features (`private`, `#` fields, `readonly`) in the design, because I have not checked a lint rule for them.
Not checked: whether `SLF001` fires on tests that read private state, which the project's per-file ignores would decide.

5. [ ] **Abstraction in the video's sense (which attributes of the domain to model) has no home. Left out by decision on 2026-12-05.**
The plugin treats abstraction as the pattern and base-class question, which Phase 4 and `code-reviewer.md` check 3 cover well.
A separate "model and omissions" section would add ceremony for a point I could not tie to a failure the loop misses.
Add it only if a real design shows the need.

## The plugin in general

6. [ ] **There is no valid evidence that `architecture-design` improves a design.**
`evals/results/` holds two runs, both from 2026-11-20.
The first has 10 of 19 cases passed and a mean delta of 0, which matches the dependency-unsatisfied failure that `CLAUDE.md` records for that day.
The second reran one case, `design-fires-new-feature`, and passed 0 of 1.
All eight `design-*` cases check triggering or a near miss, and none checks the quality of a design.
Your memory notes a later dependency-free run that passed the ticket cases, and I found no record of a design run.
Proposed: one effect eval, a requirement with a cohesion trap where the natural move is to extend an existing class, comparing designs with and without the skill, with `invariants` as a second probe.
It needs a run count and a `--max-cost-usd` from you, and I have run nothing.

7. [ ] **A `CLEAR` design review checks form and not substance.**
Design-mode checks are a named force per pattern, a measurable target per attribute, an ID and test level per criterion and consistency with the code.
The skill already says a `CLEAR` verdict does not show the design is sound and that the reviewer shares the author's model.
I agree with that wording, and with keeping one round at medium effort per `implement-cost-review`.
No change proposed.

8. [ ] **The evidence base is thinner for TypeScript than for Python.**
`SKILL.md` Gotchas already say `typescript.md` has no research brief behind it and that several primary sources were never read (Martin on dependency inversion, ISO/IEC 25010, ATAM).
The consequence is that a TypeScript design rests on `[inferred]` rows.
No change proposed, but do not rely on a TypeScript design as established.

9. [ ] **The `effort-allocation-decisions` memory is stale.**
It records reviewers at `effort: high`, while all four reviewer files say `effort: medium` and `implement-cost-review` records medium.
The files win.
I have not edited the memory.
The dreamer pass staged a proposal that flags the same conflict.

10. [ ] **Check run.**
`bash plugins/implement/tests/acceptance.sh` ran with 191 passed and 0 failed.
It is deterministic and free, and it covers the test-lock hook and plugin structure, not model behaviour.

## Out of scope, not read

- `skills/ticket`, `skills/drift-check` and `scripts/drift-scan.py`.
- `hooks/test-lock.py` beyond its test results.
- The bodies of `patterns.md` and `typescript.md`, and `skills/implement/references/reviewer-briefs.md`.
- The raw video transcript, and `state-pattern-python.md`, the neighbouring article in the same knowledge base.
