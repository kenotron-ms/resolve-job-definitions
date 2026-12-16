---
version: 1
job:
  id: resolve-platform-dependency-maintenance
  name: Resolve Self Care dependency updates
  resolver: dot-graph
  trigger:
    type: schedule
    cron: "*/20 * * * *"
    timezone: America/Los_Angeles
  capabilities: [local-container-engine]
  variables:
    repos: [microsoft/amplifier-core]
    cooldown_hours: 72
  params:
    pipeline: goal
    delivery_mode: handback
    repo_url: https://github.com/microsoft/amplifier-core
    goal_condition: |
      For {{builtin.job_id}}, maintain the following platform repositories,
      including their nested dependency projects.
      {{builtin.repos | bullets}}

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

      Choose the newest eligible compatible resolution inside existing constraints.
      Limit edits to the dependency and required companions. Account for affected
      consumers. Report NO_CHANGE only with complete coverage and no eligible work.
      Report BLOCKED with the failed operation, evidence and owner if necessary.

      With handback delivery, return the candidate and a review report. Leave
      remote branches, PRs, labels and reviews unchanged. Never claim a remote
      outcome from a local result. Do not release, deploy, alter schedules or
      launch follow-up jobs.

      For a separately authorized actor with merge permission, update the selected
      PR in place where possible. Reconcile the current base, head, overlapping
      work, explicit holds and required checks before delivery. Respect protection
      and review rules. Confirm MERGED by reading the actual merge commit and
      comparing the resulting tree. Record IGNORED only for a justified decline
      with its associated PR confirmed closed unmerged. Record the reason and
      when to reconsider it. Do not retry a refused or uncertain merge.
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
