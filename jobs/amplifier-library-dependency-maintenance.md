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
    package_root: "."
    package_scope: the root library and its maintained modules
  params:
    pipeline: goal
    delivery_mode: handback
    repo_url: https://github.com/microsoft/amplifier-foundation
    goal_condition: |
      For {{builtin.job_id}}, maintain one library in {{builtin.repos | csv}}.
      Require exactly one repository. Inspect the package at {{vars.package_root}}
      and its supported consumers. Limit edits to {{vars.package_scope}}.
      Skip PRs marked resolve:handled before selecting
      work. Do not duplicate those updates or disturb overlapping changes.

      Take one snapshot of the current default branches, open dependency PRs,
      manifests and lockfiles. Compare changed paths before relying on PR titles
      or authors. Respect holds and active writers. Prefer a useful existing PR
      to a duplicate. Select at most one eligible change or inseparable group.
      Keep that item through correction and verification, even if blocked.

      Record the UTC check time. Use the repository's package manager and its
      approved registry for metadata, resolution, downloads and installs. Before
      fetching newly selected direct and transitive versions, verify that each
      was published upstream at least {{vars.cooldown_hours}} hours earlier. Keep a minimum age of 72 hours.
      Record deferred releases and their earliest eligibility. Continue screening
      other candidates until one qualifies. Missing dates, registry errors or
      an incomplete audit cannot establish that no work remains.

      Keep supported minimum versions. If the newest compatible release already
      fits the declared range, update the lock alone. Otherwise widen the upper
      bound in the repository's style and update the lock together. A higher
      minimum needs a separate maintainer decision. Check the resulting package
      and consumer compatibility. Document the exact versions and range changes.
      Distinguish NO_CHANGE, a justified IGNORED decision and BLOCKED with evidence.

      With handback delivery, return the candidate and a review report. Leave
      remote branches, PRs, labels and reviews unchanged. Never claim a remote
      outcome from a local result. Do not release, deploy, alter schedules or
      launch follow-up jobs.

      Even with authorized actor delivery, leave merging to maintainers. Confirm
      PR_READY only for a verified open PR at the tested head. For an eligible
      Dependabot PR, APPROVED requires a retained formal approval at that head.
      A comment is insufficient. Where authorized, apply ready-to-merge followed
      by resolve:handled to the verified handoff and read back both labels.
      For a justified closure apply only resolve:handled. Leave incomplete work
      unmarked. Identify the next human action.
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
