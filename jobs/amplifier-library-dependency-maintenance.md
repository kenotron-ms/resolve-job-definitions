---
version: 1
job:
  id: amplifier-library-dependency-maintenance
  name: Amplifier library dependency updates
  resolver: dot-graph
  trigger:
    type: schedule
    cron: "0 8 * * *"
    timezone: America/Los_Angeles
  capabilities: [local-container-engine]
  variables:
    repos: [microsoft/amplifier-foundation]
    cooldown_hours: 72
    registry: approved
    package_root: "."
    package_scope: "the root Python library and its maintained Python library/module projects, with one coherent selected dependency group for the entire repository"
  params:
    pipeline: goal
    delivery_mode: handback
    repo_url: https://github.com/microsoft/amplifier-foundation
    goal_condition: |
      Outcome
      For a selected action item, deliver the verified committed library dependency change with its portable source conventions intact as a published current-head PR, or confirm an eligible Dependabot PR has an actual retained formal approval. An evidence-backed ignore decision ends with actual closure of the selected dependency PR. If screening rules out the entire snapshot, report successful no action. If eligibility remains unknown, continue screening other candidates. If uncertainty or a refused operation ultimately prevents selection or delivery, report blocked with the evidence and next action.

      During this temporary trial, humans merge after worker completion. The worker delivers the PR or eligible formal approval, without GitHub PR merge/auto-merge or self-approval. Normal branch reconciliation remains permitted.

      Candidate and scope
      Inspect one finite discovery snapshot within {{builtin.repos | csv}}: {{vars.package_scope}}. Record the snapshot's coverage. Before selecting an action item, record the UTC eligibility check time and use the repository’s native package manager against the regular {{vars.registry}} registry. Resolve the newest eligible compatible update and its registry dependencies under the library range policy below, applying a {{vars.cooldown_hours}}-hour cooldown from original upstream publication before fetching a new version. An eligible version can come from a configured upstream and be saved by the normal install.

      If no compatible set meets the cooldown and other package rules, record the prospect, requirement, feed evidence and earliest reconsideration time when known, then continue screening. Recheck when the cooldown expires or the dependency inputs or feed metadata change. Only eligible updates count toward the one-item limit. Missing publication metadata, registry access errors and incomplete resolution are unknown.

      Select at most one coherent eligible dependency update or compatibility group, preferring useful existing PRs. Reconcile changed paths and manifest/lockfile overlap before title, label or bot-author filters; preserve actual competing work and explicit human holds.

      Record the selected repository, dependency, old/new version or range and associated PR. Continue that existing PR as if you created it. Reconcile its current diff, current main, explicit holds, relevant PRs and actual active writers before item-specific work and before publication or review. An open bot PR or historical FAIL/BLOCKED comment alone does not establish a competing writer, regression or current blocker. Once selected, retain this same candidate through Goal iterations, corrections and retries. A completed delivery with no known uncorrected source-convention failure, justified ignore/closure or concrete external blocker ends this occurrence's candidate work. A source-convention defect discovered after publication remains this same selected item; correct that PR or deliver the smallest necessary correction PR through ordinary exact-head checks and review, or report the concrete blocker. Human maintainers merge later during the trial. It is not a second dependency item or a new hosted Job. Select no second item to replace a difficult, failed, blocked or completed item. Earlier occurrences are history, not current delivery credit. Record actual run and Attempt identities from supplied metadata and .ai/goal_progress_state.json.

      Each scheduled occurrence may select one item. The configured schedule allows distinct occurrences under existing project capacity policy; it is not an exclusive claim or a promise of immediate start. Preserve platform leases, CAS, real competing writers and uncertain effects. This run performs no scheduler or other-run control.

      Prepare and verify
      Default to upgrading the dependency and delivering the useful PR or eligible Dependabot approval for human merging during the trial. Audit the current intended change and eligible package version using the supplied package-feed policy. Choose an eligible range respecting the existing manifest's range style, and use the repository's normal package manager and specified lockfile.

      Library range policy: preserve supported minimums and enlarge upper bounds when needed to admit newer compatible releases, keeping the repository's range style. Use its native package manager to update the lockfile to the upper/latest eligible end of that range. If the range already admits that release, only the lockfile needs updating. Raising a minimum for security or a required feature is a separate evidenced maintainer decision. Review the resulting manifest and lockfile together, including necessary companions and unintended changes. Keep approved-feed resolution/install separate from portable committed sources: proven public npm artifacts retain canonical public npm locators; preserve legitimate private/Git/local sources, versions, integrity, graph and ranges. Follow the supplied package-aware authoring procedure when the native install writes feed-specific locators. Verify the actual committed manifest/lock bytes and correct any dirty-only result before delivery. Resolve stale branches and manifest/lockfile conflicts as part of delivering this candidate. Keep changes to dependency declarations, lockfiles and necessary generated assets.

      Every registry lookup, resolution, download and install, including consumer-host and tool setup, uses only the regular approved feed; direct public-registry fallback is not authorized.

      Use the repository's normal documented install, build and test workflow in a worker-local DTU and relevant consumer checks. Include the candidate artifact-preservation and verification policy in dtu_context within normal dependency assessment; add no unrelated verification gates. Use the digital-twin-universe and reality-check skills to exercise the candidate library through a real Amplifier consumer in the owned DTU. Inspect model-backed Reality Check findings and raw evidence under the baseline-comparison policy below; reuse valid immutable results. Do not require frozen installation of the old lockfile, custom dependency resolution, new exact pins or manual Git SHA audits. Honor a Git commit reference only when the dependency declaration already contains it. Preserve actual required GitHub checks and substantive review findings.

      Compare a suspected regression with unchanged main using the same supported test configuration. If the bump introduces no new failures, keep it and continue toward PR delivery or eligible Dependabot approval for human merging. Find an existing issue or create a separate actionable issue for reproduced baseline test failures, with reproduction steps, expected/actual results and baseline evidence, and link it. Baseline failures do not justify rejecting the bump or requiring their repair before dependency delivery. Routine supported test configuration may be used consistently to establish the comparison; unrelated test repairs are outside scope. Missing or unrun checks remain explicitly unverified. An unknown result does not establish a dependency regression.

      For a demonstrated new failure introduced by the bump, continue supported dependency-only correction on this candidate before deciding whether adoption is unsuitable. A substantial migration or behavioral risk beyond dependency-only changes may justify an evidence-backed ignore decision. A version label, bot author, stale branch, merge conflict, historical failure or temporary execution error alone is not a reason to ignore the candidate.

      Delivery operations
      Use the supplied GitHub App credentials and broker for ordinary PR operations. Do not precheck App grants, installation permissions, rulesets or bypass entries. GitHub enforces permissions and protections on the actual operation. Resolve supported failures and continue; reconcile uncertain effects before another mutation. Preserve explicit human holds, actual competing work, protections and identities. GitHub descriptions and comments must be concise, useful to contributors and free of private job IDs, evidence paths and execution bookkeeping.

      Use PR labels as queue state. Skip resolve:handled PRs before item-specific assessment; retain only metadata needed to avoid duplicate updates and preserve overlapping work. Reprocess only when that label was removed or the user explicitly selected reprocessing. For a verified candidate left for human merging because merge is not authorized, including this trial, add ready-to-merge, then resolve:handled. For justified ignore/closure, add only resolve:handled. Create missing labels through ordinary repository operations. Read back head, final review state and labels. Do not mark blocked or incomplete work handled; if readiness is lost before completion, remove only completion labels added by this run.

      Completion and blockers
      PR_READY or APPROVED: The candidate was assessed, corrected as needed and verified under the baseline-comparison and committed-source policies above. Confirm its actual open current-head PR or retained formal Dependabot approval; a comment or dismissed approval is not APPROVED. Inspect the committed manifest/lock; correct any known source-convention defect before delivery. Record actual checks, review findings and baseline issue links. GitHub protections and explicit human holds remain. Human merging follows worker completion during the trial.
      IGNORED: Current evidence supports declining this candidate. Record the specific reason and a reconsideration condition when applicable, and confirm that its associated PR is actually closed without merging. Leaving a PR open for attention is not completion.
      A recoverable test, installation or GitHub operation failure remains work on this same candidate. An actual external refusal, unavailable prerequisite, explicit hold, competing writer or unresolved effect may prevent completion: retain useful work and evidence, identify the responsible owner when known and the exact recovery action, and report the goal blocked rather than PR_READY, APPROVED or IGNORED. A refused issue-creation operation may be recorded locally with the intended issue and exact error; that bookkeeping alone does not prevent useful dependency delivery.

      Recording and cleanup
      Retain concise progress and detailed evidence for the selected candidate, package/range and lockfile changes, actual commands/results, baseline issue, PR operations and confirmed final PR state. Separate dependency delivery, an ignore decision, unverified checks and operational blockers. Independent verification confirms actual current-head PR delivery, a retained formal approval, justified PR closure, or successful no-action result from the recorded screening evidence. For delivered changes, independently compare the tested and delivered committed manifest/lock bytes, preserve approved-feed fetch evidence and check that no known source-convention failure remains. A tested but uncommitted correction cannot pass. If a post-publication correction is needed, continue the same selected item through the ordinary correction of its PR; preserve holds, actual writers, protections and uncertain-effect reconciliation. Reuse valid immutable evidence; do not launch a second unchanged DTU merely for independent verification. If verification is blocked, report the reason. A baseline test failure alone does not establish a dependency-specific failure.

      Before returning any outcome, remove owned DTU/runtime resources with observed settlement, or explicitly hand off their exact identities, observed or unknown state, named owner and cleanup action. Preserve published work, useful candidates and unrelated data.

      SCOPE-OUTS
      - No second selected action item or expansion beyond the recorded discovery scope.
      - No unrelated source changes, application migrations, platform repairs, baseline test cleanup, shared deployments or permission changes.
      - No unrelated verification gates, App-authority probes or manual package/Git SHA tracking.
      - No recurring-definition changes, additional hosted Job submissions or follow-up jobs. The smallest source-convention correction PR for the same selected item is explicitly permitted. This worker leaves GitHub PR merging to human maintainers during the trial.
    dtu_context: |
      Match the target list to the supplied checkout or workspace before editing.
      Stop on a missing or mismatched target. The list grants no access.
      Resolve dependencies from {{vars.package_root}} in {{builtin.repos | csv}}.
      Respect the repository's module layout, extras and root checks. Never
      create a root lockfile for a nested package. Keep supporting checkouts
      outside the update scope. Test the package as
      installed by a consumer, including its supported dependency ranges.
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
# Amplifier library dependency updates

Use one binding per library. Set its package root, target and local start
time. Human maintainers decide when to merge.
