---
version: 1
job:
  id: resolve-smart-tool-dependency-maintenance
  name: Resolve Smart Tool dependency updates
  resolver: dot-graph
  trigger:
    type: schedule
    cron: "0 1-23/2 * * *"
    timezone: America/Los_Angeles
  capabilities: [local-container-engine]
  variables:
    repos: [microsoft/amplifier-smart-tools]
    batch_limit: 3
  params:
    pipeline: goal
    delivery_mode: handback
    repo_url: https://github.com/microsoft/amplifier-smart-tools
    goal_condition: |
      For {{builtin.job_id}}, maintain one Smart Tool repository.
      {{builtin.repos | bullets}}

      Freeze a batch of at most {{vars.batch_limit}} dependency updates, with
      a hard limit of three. Prioritize security fixes and actionable updates. Review
      upstream compatibility notes and existing PRs first. Reuse existing work
      and avoid overlapping writers. Record each selected item, base and head
      before editing. Keep the batch fixed through verification.

      For each item, return the exact versions, change, test evidence, disposition
      and next action. NO_CHANGE requires evidence. For deferred or blocked items
      give the reason and the condition for resuming. Never merge.

      With handback delivery, return the candidate and a review report. Leave
      remote branches, PRs, labels and reviews unchanged. Never claim a remote
      outcome from a local result. Do not release, deploy, alter schedules or
      launch follow-up jobs.

      For separately authorized PR delivery, create or update a dependency-only
      PR. READY requires an open, non-draft PR current with the base, independent
      review of its diff and evidence, and applicable checks settled successfully
      on its current head. Return the link and tested commit for human review.
    dtu_context: |
      Match the target list to the supplied checkout or workspace before editing.
      Stop on a missing or mismatched target. The list grants no access.
      Use the selected checkout of {{builtin.repos | csv}}. Verify the installed
      CLI and public library, including the affected package and integration paths.
      Use the maintained isolated test configuration. Follow the repository's
      release eligibility and package manager rules.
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
# Resolve Smart Tool dependency updates

This smaller batch follows the Smart Tool PR handoff policy. The example
uses the public Smart Tools repository. Replace the target and repository
list together for a specific tool.
