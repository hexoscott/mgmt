---
name: review-rounds
description: "Use when the user asks for a deep or thorough code review, review rounds, a review that runs until clean or until nothing new turns up, a multi-agent review, or a pre-merge audit of a feature, diff, branch, PR or recent commits. Not for a quick sanity read of a small diff; one pass before a commit is `pre-commit-review`."
user-invocable: true
---

Run a first round and confirm that the change is ready for production.
Use [my-review's production relevance criteria](../my-review/SKILL.md#production-relevance)
when briefing reviewers, triaging findings, and judging fixes. Check the
affected paths for a verified defect in one batch. Continue after confirmation
only for blocking findings. Start with what is likely to go wrong during real
use of the requested workflow. Apply that filter before adding cases to the
ledger, writing tests, or proposing fixes.

## The ledger

Keep `<scratchpad>/review/ledger.md` from the start. Its top block is
overwritten every round: scope range, current round, gate state, next step.
Below it: invariants, changed terms, and every finding fixed, deferred or
rejected, then a one-line log per round. After a context compaction, re-read
this skill and the ledger before the next dispatch.

## Severity

- **Blocking** means a verified defect with a credible production trigger and
  material consequences, or a verified breach of an explicit behavioural
  requirement.
  Examples include a tenant leak, lost update, stuck critical workflow, and
  a migration that fails on existing data. A false claim blocks only when
  someone could reasonably rely on it and suffer a material consequence.
- **Test gap** means missing coverage for a plausible regression. It blocks
  only when the regression would bypass a role check, module switch, or tenant
  filter affected by the change, or could cause data loss. A surviving mutant
  by itself does not block.
- **Minor** means a production-relevant issue with limited impact or a
  concrete standards or maintenance concern. Fix it in the current batch only
  when the benefit justifies the change. Otherwise defer it with a brief reason.

## First pass: my-review

Before round 1's dispatch, resolve the scope and write the invariants and
changed terms into the ledger as described in step 1 below. Then read and run
[my-review](../my-review/SKILL.md) once over that exact scope. This is the first
review pass, before specialist reviewers or mutation work.

Record its findings and coverage limits in the ledger, triage them using step
3, and carry their dispositions into every reviewer brief. Apply authorized
fixes through step 4; unresolved findings stay open for round 1. Do not repeat
this pass for fixes, drains, or confirmation rounds. A new scope mid-run gets
its own first pass. A clean first pass does not satisfy the gate.

## A round

Round 1 uses the five steps below across the scope. Later rounds use the
confirmation procedure in [The gate](#the-gate).

### 1. Dispatch

Before round 1, write two lists into the ledger:

- **Invariants**, written as things to verify ("X must never reach Y").
- **Changed terms**: every word whose meaning the scope changes (a unit, a
  cap, "item", "per box", a status name).

Commit, run the suite (fix it first if red), then dispatch the applicable
reviewers in parallel. Combine related slices on smaller changes.

- **Slice reviewers** (`Code Reviewer` agent type where available): one per
  affected area. Group screens and handlers that share the changed path or
  invariant so one reviewer can trace them together.
- **Mutation reviewers**, for changed high-impact behavior where a targeted
  mutation can verify coverage, following [mutation.md](mutation.md). Use
  `isolation: "worktree"`.
- **Claims reviewer**, when the change affects claims someone relies on:
  trace changed domain terms to related docs, UI copy, and comments. Check
  claims about the changed behaviour against the code.
- **Spec reviewer**, when an originating spec or issue exists (issue refs in
  commit messages, a path the user gave, a spec under `docs/` or `specs/`):
  what the spec asked for that is missing or partial, what the code does that
  wasn't asked for, and what looks implemented but wrong. Quote the spec line
  for each.
- **Standards reviewer**: every file in the repo that documents how code is
  written (`CLAUDE.md`, `AGENTS.md`, `CODING_STANDARDS.md`, `CONTRIBUTING.md`),
  plus the Fowler smell baseline in [my-review](../my-review/SKILL.md),
  step 3. The repo's standard overrides the baseline; smells are
  judgement calls and always minor; skip what tooling enforces.
- **Codex adversarial reviewer**, round 1 only, when the codex plugin is
  installed: a challenge to the approach itself (design choices, assumptions,
  where it fails under real conditions), from a different model. Launch it
  with Bash `run_in_background: true` alongside the agents, passing the
  invariants and production relevance criteria as focus text:

  ```bash
  node "$(ls -d ~/.claude/plugins/cache/*/codex/*/ | tail -1)scripts/codex-companion.mjs" \
    adversarial-review --wait --base <scope-start> "<invariants and production relevance criteria>" \
    > <scratchpad>/review/round-1-codex.md 2>&1
  ```

  It follows its own format. Handle any product decisions in [Triage](#3-triage).

### 2. Brief

Each brief carries:

- the exact diff range and the files in scope; read the current files, not
  just the diff;
- the invariants, changed terms, and the ledger's fixed, deferred and rejected
  items, so they aren't re-reported;
- the severity definitions above and my-review's production relevance criteria;
- use [finding-classes.md](finding-classes.md) to choose checks that fit the
  changed paths and their production risks, including class 12 when a
  rewritten check could affect supported behavior;
- **write every finding to `<scratchpad>/review/round-<N>-<slice>.md`**: one
  entry each with severity, `file:line`, the production trigger and impact
  (or the explicit requirement breached), the simplest fix, and any other
  affected paths. "Nothing found" is valid;
- **self-verify** each finding and briefly record the paths checked and any
  material coverage limits;
- for a regression introduced by a review fix, identify the commit or diff
  that introduced it and the invariant it broke;
- the final message gives the path and the blocking / test gap / minor counts;
- read-only: write nothing outside the scratchpad (mutation reviewers work in
  their own worktree).

A reviewer who goes idle without writing the report needs a follow-up.

### 3. Triage

Start on each reviewer's file as it lands. Merge duplicates.

1. **Verify** each claim against the current code and the production relevance
   criteria. Reject unsupported claims with the evidence. Drop scenarios that
   fail the production relevance filter even when reproducible. Defer
   real but limited-impact issues when the fix would cost more than the
   problem warrants.
2. **Revisit the design when fixes cause regressions.** Flag each regression
   from a review fix as soon as triage verifies it, before another patch.
   Record the fix, failure, and affected invariant in the ledger. At the first
   regression, check whether the underlying design contributed. If the same
   invariant keeps breaking or another patch would add branches, state, or
   lock-order rules, pause fixes in that area and compare ways to enforce the
   invariant in one place. Use the simplest approach within scope, such as
   changing the workflow or serializing a short operation at the right resource
   boundary. Remove patches the new design supersedes and verify it resolves
   both failures. An isolated mistake can still take a small fix.
3. **Ask before broadening scope.** If a fix needs an unrequested feature,
   product rule, or edits outside the agreed scope, explain why and propose
   the smallest option. Ask about those decisions together and wait for
   approval before making those changes. Continue independent in-scope fixes.

### 4. Fix

1. Fix the verified defect in the affected paths. Check for the same failure
   in the paths that share the relevant code or invariant. Ask before
   expanding the fix into a separate workflow:
   - for a stale claim, check related docs or UI copy that states the same rule;
   - for a failure in a flow, form, or query, check the other callers, fields,
     or projections that share the same faulty logic.
2. **Test-first.** For a defect, write a test that fails for the right reason,
   then fix the code and see it pass. For a coverage-only change, verify the
   test passes on the current code and fails under the targeted mutation.
3. **Self-check** the batch:
   - use a targeted mutation per [mutation.md](mutation.md) if the test's
     ability to catch a meaningful regression is still unclear;
   - check every comment in each function the fix touched, not only the lines
     it changed, and grep every term the fix changed;
   - re-check each invariant against the fix (a new constraint or lock can
     break one), and run `pre-commit-review` step 2 on any lock change;
   - before the drain, check what could fail in production because of the fix.
     Use classes 10 and 11 of `finding-classes.md` if the fix changes a
     classifier or introduces state;
   - when a rewritten check could change supported behavior, compare it with
     the scope's base. Use class 12's table if the differences are non-obvious;
4. **Commit** each coherent fix with a message saying what the defect was and
   how it would have bitten. Fixes that share a test file and can't be split
   without a commit failing its own tests go in one commit that describes all
   of it.

### 5. Drain

Dispatch one fresh **drain verifier** with `isolation: "worktree"` over
`git diff <round-start>..HEAD` plus the callers of every symbol it touches.
Use the step 2 brief for that diff. Include any relevant mutation results,
production failure modes, and behavior differences from step 4.

Triage its findings inside the same round. Send further fixes for blocking
findings through the drain. Defer remaining non-blocking findings. Skip the
drain for a batch with no production-code change.

### Closing the round

The round is closed when every box is ticked in the ledger:

- [ ] every reviewer reported the paths checked and material coverage limits;
- [ ] blockers are resolved and other findings are fixed, deferred with a
      reason, or rejected with evidence;
- [ ] fixes cover the in-scope paths with the same verified failure;
- [ ] every new test was seen red for its own reason;
- [ ] every self-check mutant is red or argued equivalent;
- [ ] the last drain verifier reported no blocking finding, or no drain was needed;
- [ ] every fix is committed.

## The gate

The gate is met when one fresh reviewer confirms there are no blocking
findings after a closed round. Focus confirmation on the fixes, affected
critical paths, and any material coverage gaps from the first round.

Triage confirmation findings with step 3. If a blocker is verified, fix and
drain it with steps 4–5, then confirm again. Otherwise record non-blocking
test gaps and minors and close the review. If a blocker cannot be resolved
within the authorized scope, report it and leave the gate open.

To save a wait, dispatch the confirmation alongside a round's last drain
verifier. It counts for the gate only if that drain needed no further
production change.

## New work mid-run

When the user adds work (a feature, a sweep, a follow-up), it is a new
**scope**, not a fix. Add its invariants and changed terms to the ledger and
run round 1 on it in full. The gate resets and closes over the combined scope.

## Convergence check

At round 5, and every 5 rounds after, with the gate not met, stop and ask the
user whether to continue. Report the blocking count per round, split between
original work and your own fixes, with the diagnosis:

- **Fix defects dominate**: revisit the affected design as in step 3. Check
  why the selected approach still leaves room for the regression.
- **New defects in the original work after round 3**: check the reported
  coverage limits and target the checks at the recurring failure.
- **The same class keeps recurring**: revisit where the invariant is enforced
  before dispatching another round.

## Reporting

Per round: blocking, test gap and minor counts; what you fixed, rejected (and
why) and deferred (and the reason); drain verifiers run; gate state. Separate
defects in the original work from defects in your own fixes. If you stop
before the gate is met, say so plainly and why.
