---
version: 1
job:
  id: resolve-platform-dependency-maintenance
  name: Resolve Self Care dependency updates
  resolver: dot-graph
  trigger:
    type: schedule
    cron: "0 */4 * * *"
    timezone: America/Los_Angeles
  capabilities: [local-container-engine]
  variables:
    repos: [microsoft/amplifier-core]
    cooldown_hours: 72
    registry: approved
    lock_project: the repository
  params:
    pipeline: git+https://github.com/kenotron-ms/resolve-job-definitions@035c83ef0ed05d79895ee01f3878e7aa9182d5f8#subdirectory=pipelines/dep_maintenance.dot
    delivery_mode: handback
    repo_url: https://github.com/microsoft/amplifier-core
    goal_condition: |
      Outcome
      For a selected action item, deliver the verified committed dependency change with its portable source conventions intact and confirm actual merge (`MERGED`), OR confirm `READY_PR` (a single open, non-draft, passing, labeled PR when branch protection or required reviews refuse ordinary App merge), OR confirm an evidence-backed ignore decision led to actual PR closure (`IGNORED`). If screening rules out the entire snapshot (including when every open candidate PR is already labeled `resolve:handled` or `ready-to-merge` on its current head SHA), report successful `NO_ACTION`. If eligibility remains unknown, continue screening other candidates. If uncertainty or a refused operation other than branch-protection review requirements ultimately prevents selection or delivery, report `BLOCKED` with the evidence and next action.

      Candidate and scope
      Inspect one finite discovery snapshot within {{builtin.repos | csv}}, including their nested dependency projects. Record the snapshot's coverage. Before selecting an action item, inspect existing open dependency PRs and skip any open PR already labeled `resolve:handled` or `ready-to-merge` (or `do-not-merge`) whose head SHA has not changed and whose base is current — do not re-verify, duplicate, or retry refused merges on already-handled PRs. Record the UTC eligibility check time and use the repository’s native package manager against the regular {{vars.registry}} registry. Resolve the newest compatible update and its registry dependencies within the declared ranges, applying a {{vars.cooldown_hours}}-hour cooldown from original upstream publication before fetching a new version. An eligible version can come from a configured upstream and be saved by the normal install.

      If no compatible set meets the cooldown and other package rules, record the prospect, requirement, feed evidence and earliest reconsideration time when known, then continue screening. Recheck when the cooldown expires or the dependency inputs or feed metadata change. Only eligible updates count toward the one-item limit. Missing publication metadata, registry access errors and incomplete resolution are unknown.

      Select at most one coherent eligible dependency update or compatibility group, preferring useful existing PRs. Reconcile changed paths and manifest/lockfile overlap before title, label or bot-author filters; preserve actual competing work and explicit human holds.

      Record the selected repository, dependency, old/new version or range and associated PR. Continue that existing PR as if you created it. Reconcile its current diff, current main, explicit holds, relevant PRs and actual active writers before item-specific work and before publication or merge. An open bot PR or historical FAIL/BLOCKED comment alone does not establish a competing writer, regression or current blocker. Once selected, retain this same candidate through Goal iterations, corrections and retries. A completed delivery with no known uncorrected source-convention failure, justified ignore/closure or concrete external blocker ends this occurrence's candidate work. A defect discovered after merge remains this same selected item; the smallest necessary correction PR is permitted and must complete ordinary exact-head checks, review and merge, or be reported as blocked. It is not a second dependency item or a new hosted Job. Select no second item to replace a difficult, failed, blocked or completed item. Earlier occurrences are history, not current delivery credit. Record actual run and Attempt identities from supplied metadata and .ai/goal_progress_state.json.

      Each scheduled occurrence may select one item. Preserve platform leases, CAS, real competing writers and uncertain effects. This run performs no scheduler or other-run control.

      Prepare and verify
      Default to upgrading the dependency and merging the useful PR. Audit the current intended change and eligible package version using the supplied package-feed policy. Choose an eligible range respecting the existing manifest's range style, and use the repository's normal package manager and specified lockfile. Review the resulting manifest and lockfile together, including necessary companions and unintended changes. Keep approved-feed resolution/install separate from portable committed sources: proven public npm artifacts retain canonical public npm locators; preserve legitimate private/Git/local sources, versions, integrity, graph and ranges. Follow the supplied package-aware authoring procedure when the native install writes feed-specific locators. Verify the actual committed manifest/lock bytes and correct any dirty-only result before delivery. Resolve stale branches and manifest/lockfile conflicts as part of delivering this candidate. Keep changes to dependency declarations, lockfiles and necessary generated assets.

      Use the repository's normal documented install, build and test workflow in a worker-local DTU and relevant consumer checks, including {{vars.lock_project}}'s maintained committed-lock artifact check against the exact committed candidate. Add no additional verification gates. Do not require frozen installation of the old lockfile, custom dependency resolution, new exact pins or manual Git SHA audits. Honor a Git commit reference only when the dependency declaration already contains it. Preserve actual required GitHub checks and substantive review findings.

      Compare a suspected regression with unchanged main using the same supported test configuration. If the bump introduces no new failures, keep it and continue toward merge. Find an existing issue or create a separate actionable issue for reproduced baseline test failures, with reproduction steps, expected/actual results and baseline evidence, and link it. Baseline failures do not justify rejecting the bump or requiring their repair before dependency delivery. Routine supported test configuration may be used consistently to establish the comparison; unrelated test repairs are outside scope. Missing or unrun checks remain explicitly unverified. An unknown result does not establish a dependency regression.

      For a demonstrated new failure introduced by the bump, continue supported dependency-only correction on this candidate before deciding whether adoption is unsuitable. A substantial migration or behavioral risk beyond dependency-only changes may justify an evidence-backed ignore decision. A version label, bot author, stale branch, merge conflict, historical failure or temporary execution error alone is not a reason to ignore the candidate.

      Delivery operations
      Use the supplied GitHub App credentials and broker for ordinary PR operations. Do not precheck App grants, installation permissions, rulesets or bypass entries. GitHub enforces permissions and protections on the actual operation. Resolve supported failures and continue; reconcile uncertain effects before another mutation. Preserve explicit human holds, actual competing work, protections and identities. GitHub descriptions and comments must be concise, useful to contributors and free of private job IDs, evidence paths and execution bookkeeping.

      Completion and blockers
      MERGED: The candidate was assessed, corrected as needed, verified under the baseline-comparison and committed-source policies above and its PR is actually merged. Inspect the delivered manifest/lock; a known source-convention defect requires the same-item correction PR and verification/merge, or an explicit blocker. A prior merge or edited PR description alone does not deliver that correction.
      READY_PR: When GitHub refuses ordinary exact-head merge due to branch protection or required reviews (for example HTTP 403/405 or `REVIEW_REQUIRED`), do NOT retry the merge, do NOT open a duplicate PR, and do NOT exit BLOCKED; verify the PR is open, non-draft, current with `main`, passing applicable checks, apply `ready-to-merge` and `resolve:handled` labels (when repository permissions allow), and exit immediately as `READY_PR` with the PR URL, head SHA, labels, and check evidence.
      IGNORED: Current evidence supports declining this candidate. Record the specific reason and a reconsideration condition when applicable, and confirm that its associated PR is actually closed without merging. Leaving a PR open for attention is not completion.
      A recoverable test, installation or GitHub operation failure remains work on this same candidate. An actual external refusal, unavailable prerequisite, explicit hold, competing writer or unresolved effect may prevent completion: retain useful work and evidence, identify the responsible owner when known and the exact recovery action, and report the goal blocked rather than MERGED or IGNORED. A refused issue-creation operation may be recorded locally with the intended issue and exact error; that bookkeeping alone does not prevent useful dependency delivery.

      Recording and cleanup
      Retain concise progress and detailed evidence for the selected candidate, package/range and lockfile changes, actual commands/results, baseline issue, PR operations and confirmed final PR state. Separate dependency delivery, an ignore decision, unverified checks and operational blockers. Independent verification confirms the actual merge, justified PR closure, or successful no-action result from the recorded screening evidence. For a merge, independently compare the tested and delivered committed manifest/lock bytes, preserve the approved-feed fetch evidence, and check that no known source-convention failure remains. A tested but uncommitted correction cannot pass. If a post-merge correction is needed, continue the same selected item through its ordinary correction PR; preserve holds, actual writers, protections and uncertain-effect reconciliation. If verification is blocked, report the reason. A baseline test failure alone does not establish a dependency-specific failure.

      Before returning any outcome, remove owned DTU/runtime resources with observed settlement, or explicitly hand off their exact identities, observed or unknown state, named owner and cleanup action. Preserve published work, useful candidates and unrelated data.

      SCOPE-OUTS
      - No second selected action item or expansion beyond the recorded discovery scope.
      - No unrelated source changes, application migrations, platform repairs, baseline test cleanup, shared deployments or permission changes.
      - No additional verification gates beyond the maintained normal repository checks, App-authority probes or manual package/Git SHA tracking.
      - No recurring-definition changes, additional hosted Job submissions or follow-up jobs. The smallest source-convention correction PR for the same selected item is explicitly permitted, including after its original PR merged.
    dtu_context: |
      Match the target list to the supplied checkout or workspace before editing.
      Stop on a missing or mismatched target. The list grants no access.
      Scope for this occurrence is limited to {{builtin.repos | csv}}.
      Exclude read-only support repositories from candidate selection.
      Use an isolated worker-local environment. Follow the repository's install,
      build and test instructions. Keep its trust configuration and registry
      policy intact. Check the actual committed candidate with a frozen install
      where supported. Record the base, candidate commit, commands and results.

      Preserve portable manifest and lockfile sources. Keep private feed locations
      and machine settings out of committed files. Compare hashes, source identity,
      markers, wheels and source distributions with the baseline for unchanged
      packages. Preserve coverage across supported platforms and Python versions.
      Keep native npm integrity values and verified public artifact URLs. Explain
      any lost artifact or changed source. Recheck the committed result after edits.

      Reproduce suspected regressions on the unchanged base with the same setup.
      Correct a new regression within this dependency change. Record pre-existing
      failures separately with reproduction steps and any existing issue. Preserve
      required checks. Report missing evidence honestly. Retain the candidate,
      evidence and cleanup result, then remove only resources owned by this run.
---
# Resolve Self Care dependency updates

Each occurrence considers one dependency change across the selected projects.
The example uses a public repository. Supply the eligible targets separately
from any additional repositories needed to test consumers.
