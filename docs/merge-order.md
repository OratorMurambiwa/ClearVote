# Pull request merge order

This review uses the open PRs against main at `be45511`. Henry’s setup
guide #57 has merged. Henry’s compatibility PR #58 is independent and can
go through review at any point. Its original commits remain intact.

| Order | PRs | Dependency or review notes |
| --- | --- | --- |
| 1 | #58, #59, #60, #62, #63, #68, #77, #79 | Independent foundations. #58/#77 reference review or benchmark findings without importing code. #60 has a backend README conflict against current main. Keep the merged startup guide and reconcile the endpoint description. |
| 2 | #61 after #60; #64 after #62; #69, #71, #72, #76 after #63; #78 after #68 | Retarget after the named prerequisite is on main and inspect changed files. #61 inherits the backend documentation overlap. |
| 3 | #65 after #64; #70 after #69 and #68; #73 after #71; #74 and #75 after #76; #80 after #78 and #79 | #70 runs Google collection only when the adapter is present. #80 contains the two retrieval branches. Wait for both before retargeting. |
| 4 | #66 after #65; #67 after #66; #81 after #80; #82 after #81 and #61 | #66 has an extension README conflict against #57, inherited by #67. Keep the package build and reload steps. #82 already reconciles the backend README in its combined stack. |
| 5 | [Deployment #85](https://github.com/OratorMurambiwa/ClearVote/pull/85) after #82; [environment #87](https://github.com/OratorMurambiwa/ClearVote/pull/87) after #67 | #46 already incorporates current main and replaces the stale shell-only load instructions. Verify both release build modes and API endpoint injection. |
| 6 | [Integration #86](https://github.com/OratorMurambiwa/ClearVote/pull/86) after #85 and #87; the final audit after #86 and #59 | These PRs pull both predecessor branches into their ancestry. Do not retarget early or merge a combined leaf to skip prerequisite review. |

Direct-to-main `git merge-tree --write-tree` checks found content conflicts
on #60/#61 and #66/#67 in the two README files listed above. Other inspected
open heads had no direct content conflicts at that base. Earlier leaf PRs
show prerequisite commits if retargeted early. Stale examples include the
old shell-only extension setup and the prior assumption that mock analysis
was the default. Deployment docs and the final Getting Started guide describe
the active configuration. Production builds now require an explicit HTTPS URL;
the final CI jobs use controlled testing and production modes.

## Retarget verification

Prefer ancestry-preserving merges for these stacks so review commits remain
visible and prerequisite diffs disappear. Before moving a dependent PR to
main, fetch the current refs and check both primary and secondary parents
with `git merge-base --is-ancestor <prerequisite-head> origin/main`.
Inspect `git diff --stat origin/main...<dependent-head>` and run the relevant
tests. If the team used a squash merge, compare the reviewed patch, then
coordinate a clean rebase or reconstruction from updated main that preserves
attribution. Do not force-update Henry’s branches. Keep `Refs` for acceptance
criteria that remain blocked by live services, independent quality review,
or deployment confirmation.

The integration tests use a disposable combined worktree. These local
merges do not approve or merge any GitHub PR.
