---
version: 1
job:
  id: resolve-action-pinning-maintenance
  name: Resolve GitHub Actions SHA pinning
  resolver: dot-graph
  trigger:
    type: schedule
    cron: "0 6 * * *"
    timezone: America/Los_Angeles
  variables:
    repos: [microsoft/amplifier-core]
    cooldown_hours: 72
  params:
    pipeline: goal
    delivery_mode: handback
    repo_url: https://github.com/microsoft/amplifier-core
    goal_condition: |
      For {{builtin.job_id}}, audit this complete set of repositories.
      {{builtin.repos | bullets}}

      Record current main, the UTC check time and the cutoff {{vars.cooldown_hours}}
      hours earlier. Keep a minimum age of 72 hours. Inspect both .yml and .yaml files in .github/workflows and
      reconcile open action-update PRs including Dependabot. Respect active writers.
      Prioritize remote action references without a full commit pin. Then consider
      refreshing stale pins to compatible stable releases or tracked commits.

      Verify the upstream tag or ref, peeled commit, publication time and action
      metadata at the correct subdirectory. Use authenticated repository reads or
      upstream Git metadata. Record UPDATE for eligible changes, DEFER_COOLDOWN
      with the first eligible UTC time for newer releases, DEFER_HIGH_RISK with
      the compatibility issue for breaking changes, or SKIP_UNKNOWN with the
      missing evidence. If the missing facts prevent a decision, report BLOCKED
      with the operation, reason and next owner.

      Select at most one repository with eligible work or a PR needing attention
      across the entire set. Prefer initial pins over stale pins across repositories.
      Do not switch after a blocker. Report NO_ACTION only after accounting for
      every repository, with no unpinned remote actions, eligible updates or PRs
      needing attention. Record any deferred items and reconsideration times.

      With handback delivery, return the candidate and a review report. Leave
      remote branches, PRs, labels and reviews unchanged. Never claim a remote
      outcome from a local result. Do not release, deploy, alter schedules or
      launch follow-up jobs.

      For separately authorized actor delivery, maintain one current non-draft PR.
      Reconcile the published diff, tested head, current base and independent
      verification. Wait for applicable checks. Merge only with explicit permission
      and satisfied reviews and protections. Confirm MERGED from GitHub and match
      the actual merged tree to the candidate. If required reviews, permissions
      or branch rules prevent merge, report READY_PR only for a verified open,
      passing, current and labeled PR. State who must review or merge it. Never
      self-approve or retry a refused merge. Report incomplete verification as
      BLOCKED. Leave previously handed-off work alone.
      For new work use the approved branch for this repository. Reuse an
      existing action PR when its head and ownership permit updates.
      Use supported dependencies and github_actions labels where available.
      For a human handoff use the repository's ready-for-review or selfcare:handled
      label where supported. Verify the observed labels and include the PR link.
    dtu_context: |
      Match the target list to the supplied checkout or workspace before editing.
      Stop on a missing or mismatched target. The list grants no access.
      Work only in {{builtin.repos | csv}}. Keep the selected repository through
      verification and recovery. Follow its contribution rules. Preserve action
      owner, path and input semantics. Write each eligible reference as
      owner/repository[/path]@<40 lowercase hex digits> # <tag or ref>.
      Keep local actions, container references and unrelated lines intact.

      Parse the resulting YAML. Compare triggers, jobs, permissions, inputs,
      matrices, expressions and conditions to the base. Check compatibility with
      the target action and runner runtime. Run applicable repository checks
      and compare suspected regressions on unchanged main. Limit edits to the
      affected workflow files and directly required workflow tests. Leave package
      locks, release configuration, application code and Dependabot settings alone.

      Lead the report with the observed result and next action. Include affected
      workflows, old and new versions, upstream links, tested commit and checks.
      Put timestamps, full hashes and matching JSON in a collapsed evidence
      section. For authorized publication, update one status comment in place
      as results arrive. Keep local evidence private and clean up owned resources.
---
# Resolve GitHub Actions SHA pinning

Audit a group of repositories and select at most one per occurrence.
Bind the eligible list and provide a workspace covering that same set.
