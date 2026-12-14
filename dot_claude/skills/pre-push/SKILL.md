---
name: pre-push
description: Review the current branch against the repo's own written review rules before pushing, so that review bots and reviewers do not have to raise what a checklist could have caught. Applies the nearest `.cursor/BUGBOT.md`, `AGENTS.md` and `CLAUDE.md` files to the branch diff, checks that new behaviour has tests, and lists the unwritten product assumptions the change makes so they can go to the reviewer up front. Use when the user says "/pre-push", "pre-push check", "run the rubric", "check this before I push", or asks whether a branch is ready for review. Read-only: it never edits code, commits, pushes, or posts to the forge. Distinct from /code-review (a bug hunt with no repo rule files) and /meta-review (multi-model ensemble).
---

# pre-push

A read-only pass over the branch diff, run before a push or before marking a PR ready.
Two outputs: **rule findings** (things the repo's own rule files say a reviewer will flag)
and an **assumptions list** (product decisions the code makes that nobody wrote down).
The first half is what a review bot would say after the push. The second half is what a
human reviewer says, and no checklist catches it: the only fix is asking early.

`args`, when given, is the base ref to diff against. Otherwise use the repo's main branch
(the PR's base if a PR exists, else the branch named as main in the session context,
else `develop`, `main`, `master` in that order).

## 1. Collect the diff

- Find the repo root (`jj root` first, then `git rev-parse --show-toplevel`).
- Diff the merge-base with the base ref against the **working tree**, so uncommitted
  work is included. List untracked files separately (`git status --porcelain`) and read
  the ones that belong to the change; ignore scratch files (notes, editor caches).
- If the diff is empty, say so and stop.
- Note whether the branch is behind its base and whether local commits are unpushed.

## 2. Collect the rules

For every changed file, walk from its directory up to the repo root and collect each
`.cursor/BUGBOT.md`, `BUGBOT.md`, `AGENTS.md` and `CLAUDE.md` on the way. Nearer files
win over farther ones. Read them in full: they are the rubric. Do not invent rules that
are not in these files, and do not apply personal style preferences.

If the repo has none of these files, say so, run only steps 4 and 5, and suggest writing
one.

## 3. Apply the rules

Take each rule in turn and check it against the diff, reading surrounding code where the
rule needs context (for example: an "index foreign keys" rule means reading the migration
and the queries that filter on the column). For each violation record the rule (file and
heading), the location as `path:line`, one sentence on what is wrong, and the smallest
fix.

Verify before reporting. A finding that depends on runtime behaviour (which exception is
thrown, how a cron expression is numbered, whether a query uses an index) is stated as a
question unless it was actually checked. Bots produce false positives by skipping this;
do not reproduce them.

## 4. Tests and coverage

- For every new or changed production class, find the test that exercises the new
  behaviour. List the ones with none. A coverage gate (Sonar, Codecov, a `jacoco` or
  `coverage` threshold in the build) fails on new code with no tests, so name the gate
  and its threshold if the repo has one.
- Check that test files written for this change are tracked. Tests left untracked or
  stashed are the most common reason a coverage gate fails on a branch that has tests.
- Do not run the full suite. If a narrow, already-known test command for the touched
  package exists and is cheap, run it and report the counts; otherwise say tests were
  not run.

## 5. Assumptions list

Read the ticket or spec if one is reachable (branch name, PR description, a tracker CLI).
Then list every place the code makes a product decision the spec does not settle or
settles two ways. Typical cases: conflict and overlap semantics, what counts as "active",
default dates and expiry, who receives a notification and how many, behaviour turned on
in production by a flag, a case the spec's requirement and its example disagree on.

For each: the question in one line, what the code currently does, and the file to change
if the answer is different. These are not defects. They are questions for the reviewer
or product owner, and they belong in the PR description or a message sent before review.

## 6. Report

Write the full result to the work journal (per the "Work Journal & Reply Length" rules),
grouped as: rule findings (most severe first), test gaps, assumptions, branch state.
Then reply under the usual budget:

- `DONE` if there are no rule findings and no test gaps. Mention the assumption count.
- `PARTIAL` if there are findings. Line 1 gives the counts; name the single most
  important finding.
- Offer nothing further. Fixing findings is a separate request.

## Limits

- Read-only. No edits, commits, pushes, PR comments or tracker changes.
- Never run commands against real cloud environments or shared databases.
- This does not replace the reviewer. It removes the mechanical half of the review so
  the conversation can be about the assumptions.
