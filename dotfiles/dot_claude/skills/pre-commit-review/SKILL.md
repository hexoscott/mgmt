---
name: pre-commit-review
description: "Use before proposing or making a commit of a non-trivial batch of work, or when the user asks for a pre-commit check. One focused pass over the uncommitted changes. Lighter than review-rounds."
user-invocable: true
---

One pass over the batch before it is committed, aimed at the defect classes
that review rounds keep finding after the fact: tests that cannot fail, lock
changes checked in only one direction, rewritten checks that quietly accept or
refuse different inputs from the base, and comments that describe code that
isn't there. It is a single pass with no gate; a pre-merge audit or "review
until clean" is `review-rounds`.

The batch is everything uncommitted: `git diff`, `git diff --cached` and
untracked files. A batch with no behaviour change and no new claim about
behaviour (a typo, a rename) is trivial: say so and skip to committing.

Apply [production relevance](../my-review/SKILL.md#production-relevance) before
investigating a finding, writing a test, or making a fix. Start with the
requested workflow and ask whether a real user is likely to hit the failure.
Keep the checks proportional to the change and the impact.

## 1. Check that important tests can fail

Use the red run from test-first development when it shows the test catches
the intended failure. Where coverage of a meaningful regression is unclear,
break the relevant code (invert the guard, drop the filter, skip the call)
and run the focused test. Use mutations that represent plausible mistakes
with meaningful consequences.

- Undo a mutation by copying the file aside to the scratchpad first and
  copying it back. Leave `git checkout` and `git stash` alone on any file that
  holds uncommitted work: they discard the batch along with the mutation.
- `[build failed]` is not red. Make the mutation compile (`_ = unused`) and
  rerun.

## 2. Check every lock change both ways

For each lock the batch adds, removes or changes in strength (row locks,
advisory locks, transaction boundaries, the order locks are taken in), list
every other path that touches the same rows or takes the same lock, and give
each path two verdicts:

- **Deadlock**: can that path hold something this one waits for while it
  waits for something this one holds? Foreign-key checks take `FOR KEY SHARE`
  on the referenced row, so an insert counts as a lock on its parent.
- **Stale read**: does a writer that used to wait now go ahead and read data
  that is uncommitted or about to change?

A weakened lock usually reopens a stale read; a stronger or reordered one
usually risks a deadlock. Done when every path has both verdicts written down.
Where a consequential interleaving between real callers is in doubt, prove it
with transactions sequenced on
`pg_stat_activity` (hold one side open, wait until the other is blocked,
continue), in a scratch test file that is deleted afterwards.

## 3. Compare relevant behavior with the base

When a rewritten guard, filter, validation, predicate, or status list could
affect supported behavior, compare it with the base. Use the
[accept-set table](../review-rounds/finding-classes.md#12-a-changed-checks-accept-set)
when the comparison is non-obvious. Check that meaningful differences are
intentional and that important gaps have focused coverage.

## 4. Check every claim

For each new or changed comment, doc line and commit-message sentence that
says what code does, read the code it describes and confirm it is true now.
Weigh absolute words hardest: _every_, _never_, _only_, _all_, _always_. They
are the claims most often false by one exception. When the batch changes
what a term means (a unit, a cap, a status), grep the term repo-wide (README,
docs, migrations, UI copy) and check every sentence stating the old meaning.
Done when each claim is confirmed or corrected and each changed term is
grepped.

## 5. One fresh-context reviewer

Dispatch one reviewer agent on the batch's diff. Its brief carries:

- the diff command and the files in scope;
- the domain invariants, written as things to verify ("X must never reach Y");
- relevant behavior differences from step 3;
- read the current files, not just the diff;
- apply the production relevance criteria and trace each finding to a
  concrete trigger in real use and a specific wrong result, or to an
  explicit requirement;
- "nothing found" is the expected and most useful answer;
- findings only in the final message, under 2000 characters.

Re-check each finding against the current code before acting on it; reviewers
are sometimes wrong. Skip this step for a batch under about 50 changed lines
with no behaviour change.

## 6. Fix and report

Fix verified issues with the smallest authorized change. If a fix needs an
unrequested feature, product rule, or edits outside the agreed scope, ask
before making it. Recheck the affected workflow and important invariants.
Briefly report findings, fixes, and material limits.

The batch is ready to commit when every step is done and every finding is
fixed or deferred with a reason the user can overrule.
