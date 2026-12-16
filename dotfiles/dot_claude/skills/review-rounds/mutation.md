# Mutation

Use targeted mutations to check whether tests catch plausible regressions
with meaningful production consequences. Apply the
[review-rounds severity criteria](SKILL.md#severity) to survivors.

## Pick mutations that matter

Write the chosen mutants and the production failure each represents to
`<scratchpad>/review/mutants-<stack>.md`. Draw them from the changed paths
or directly affected invariants. Useful mutations include:

- remove a changed role check, module switch, or tenant filter;
- invert a guard on a critical workflow or drop a meaningful status;
- drop or swap a field whose absence or mix-up would corrupt data;
- weaken a lock that prevents a credible production race;
- try known samples from adjacent classes where a changed classifier can
  misroute an important operation.

Run the relevant tests per mutant. Mark each as red, survived, or equivalent
with a short explanation. A survivor identifies a coverage gap for the
proposed regression. Check the current behavior before calling it a defect.

## Making red mean something

- A test only counts as red when it fails for the reason it exists.
  `[build failed]` and Go's "no tests to run" both mean the check never ran.
- Fixtures must tell mutants apart: distinct counts per category (not 1 held,
  1 cancelled, 1 complete), and ids that differ across tables so a join on the
  wrong id can't pass by coincidence.
- Run the suite before dispatch. A suite already red at dispatch gets fixed
  first, or every reviewer reports it.

## Keeping the tree safe

- Spawn mutation reviewers with `isolation: "worktree"`, and commit first,
  because the worktree is built from HEAD. A mutation reviewer that shares
  your tree can restore over your edits.
- Undo a mutation by copying the file aside and back. `git checkout` and
  `git stash` on a file also discard the uncommitted work it holds.
