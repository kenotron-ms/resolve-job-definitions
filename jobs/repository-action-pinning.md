---
version: 1
job:
  id: repository-action-pinning
  name: Single repository GitHub Actions SHA pinning
  resolver: dot-graph
  trigger:
    type: schedule
    cron: "0 6 * * *"
    timezone: America/Los_Angeles
  variables:
    repos: [microsoft/amplifier-module-provider-gemini]
    cooldown_hours: 72
  params:
    pipeline: goal
    delivery_mode: handback
    repo_url: https://github.com/microsoft/amplifier-module-provider-gemini
    goal_condition: |
      For {{builtin.job_id}}, require exactly one repository.
      {{builtin.repos | bullets}}

      Check open action-update PRs first. If an open PR carries resolve:handled,
      return NO_ACTION with its URL and label. This records a previous handoff.
      Do not reverify it, change it or create a competing PR.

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

      Otherwise NO_ACTION requires a complete audit showing no unpinned remote
      actions, eligible refreshes or outstanding PR work. Include deferred items
      and their reconsideration dates. Keep all work in this one repository.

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
      Use dependencies and github_actions labels. For a verified human handoff,
      add ready-to-merge followed by resolve:handled. Mark confirmed merges
      resolve:handled too. Read back the labels, PR state and head. Never mark
      an incomplete or blocked PR handled.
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
# Single repository GitHub Actions SHA pinning

Create one binding per repository. A previously handled PR belongs to
its human reviewer until the marker is removed.
