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
    batch_limit: three
  params:
    pipeline: goal
    delivery_mode: handback
    repo_url: https://github.com/microsoft/amplifier-smart-tools
    goal_condition: |
      # Smart Tool Resolve dependency maintenance

      Outcome: Advance a finite batch of up to {{vars.batch_limit}} dependency updates for {{builtin.repos | csv}}.
      For each actionable item, return a ready-to-review pull request with passing applicable automated checks
      and clear compatibility evidence, or a verified no-change, blocked, or deferred disposition.
      A verified ready PR is success. The occurrence ends at PR handoff.

      ## Invariants
      Read the repository's current contribution and branch requirements. Freeze the batch before making changes.
      Check existing dependency PRs first, including Dependabot and existing maintenance branches. Prefer qualifying
      the existing PR and recording the exact head and base to avoid duplicate PRs or concurrent branch edits.
      Prioritize vulnerabilities and actionable updates; use current upstream release notes and security evidence.
      For selected changes verify the relevant locked install, test/lint/build checks, affected CLI or public library
      behavior, and exact-head CI required by the repo. Use bounded isolated integration when an affected contract
      requires it; distinguish existing baseline failures from regressions. Verify final PR readback independently.
      Open or update a dependency-only PR through the supported repository authority only when needed. Use clean,
      human-readable PR titles such as `chore(deps): update <package> to <version>` (avoid internal feed wording like
      `to saved <version>`). If a current base, branch grant, or required check cannot be verified, record the exact
      blocker rather than working around it.

      ## Done when
      For each selected item report package/version, disposition, exact PR link and head/base when applicable,
      applicable check evidence, and the owner/next action. READY means the PR is open, non-draft, its dependency
      diff and relevant evidence are reviewed, applicable queued or running checks have settled successfully,
      and the package is ready for PR handoff. Report open failures, conflicts, unresolved required
      checks, or qualified access failures explicitly as blocked. NO_CHANGE requires verified current inventory.
      Preserve evidence, hand back the report, and settle and clean up only resources owned by this occurrence.

      ## Scope-outs
      Stop at the ready PR or the verified disposition. Preserve branch protections, existing holds, and original operations.
      No releases, deployments, unrelated repositories, or replay of uncertain effects.

      Dependency artifact verification
      Apply the artifact-preservation and committed-candidate verification policy in dtu_context before READY. Retain this repository's own release-age/source policy, support declarations and check budgets; record exact manifest/lock bytes and relevant artifact target-selection evidence with the existing PR handoff.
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
