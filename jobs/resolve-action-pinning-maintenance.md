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
    snapshot_size: configured
    repository_count: configured
    workflow_test_examples: ""
    branch: codex/action-sha-pinning
  params:
    pipeline: goal
    delivery_mode: handback
    repo_url: https://github.com/microsoft/amplifier-core
    goal_condition: |
      # GitHub Actions SHA Pinning Maintenance

      ## Outcome
      For one selected repository from the {{vars.snapshot_size}} Resolve snapshot ({{builtin.repos | csv}}), confirm its {{vars.cooldown_hours}}-hour-cooled GitHub Actions SHA-pinning PR is `MERGED` (when repository rules permit verified merge), OR confirmed `READY_PR` (a single open, non-draft, passing, labeled PR when branch protection restricts merge), OR confirm `NO_ACTION` across all {{vars.repository_count}} repositories, OR conclusively report `BLOCKED` naming the exact blocker and next owner.

      ## Scope and {{vars.cooldown_hours}}-hour cooldown
      1. Fetch current `main` for each repository in the closed {{vars.snapshot_size}} list above and record the UTC eligibility check time and exact {{vars.cooldown_hours}}-hour cutoff (`check_time - {{vars.cooldown_hours}} hours`).
      2. Inspect `.github/workflows/*.yml` and `.github/workflows/*.yaml` (and existing open action-pinning or Dependabot `github-actions` PRs to avoid duplicate PRs or racing active writers).
      3. Apply two-phase priority:
         - **Phase 1 (unpinned refs):** Any remote GitHub Action `uses:` reference not pinned to a 40-character lowercase hex commit SHA (such as `@v4`, `@latest`, `@main`, or `@dev`).
         - **Phase 2 (stale pinned refs):** Any already-pinned remote GitHub Action with a newer compatible stable release (or tracked branch commit for internal actions) published at or before the {{vars.cooldown_hours}}-hour cutoff.
      4. For every candidate action update, resolve its 40-character commit SHA, upstream commit/tag timestamp, and target `action.yml` cleanly without relying on unauthenticated `api.github.com` REST calls (ACA shared egress IPs share the 60 req/hr unauthenticated limit — prefer `git ls-remote` + shallow `git fetch --depth=1` against `https://github.com/<owner>/<repo>.git` to dereference tags, read exact commit timestamps via `git show -s --format=%cI`, and inspect `action.yml` via `git show <sha>:action.yml`; use authenticated `gh api` for Resolve repositories). Assign one per-item disposition:
         - `UPDATE`: Authentic 40-char SHA, upstream timestamp `<= cutoff`, compatible inputs/runtime.
         - `DEFER_COOLDOWN`: Newer release exists but upstream timestamp `> cutoff` (record earliest reconsideration UTC timestamp; do not adopt).
         - `DEFER_HIGH_RISK`: Major upgrade breaks workflow inputs or requires workflow redesign beyond pin and test-assertion updates (record exact incompatibility; do not force).
         - `SKIP_UNKNOWN`: Missing or inconclusive upstream metadata (never fabricate or guess a SHA).
      5. Select at most one repository with at least one `UPDATE` item or an open action-pinning PR needing refresh or labeling. Retain that same repository through all iterations and retries; never switch to a second repository after a failure or blocker.

      ## Prepare and verify
      - Update each `UPDATE` action `uses:` reference to `<action>@<40-char-sha> # <tag-or-ref>`. Leave local `./` and `docker://` actions untouched.
      - Preserve YAML validity and normalized workflow AST semantics: keep triggers, permissions, matrix definitions, step inputs, run scripts, and non-action `with.bundle` `@main` URLs unchanged.
      - Run directly affected workflow-inspection tests{{vars.workflow_test_examples}}, updating hardcoded action-SHA assertions cleanly when pinning changes the matched `uses:` value. Compare any suspected failure against unchanged current `main` before attributing a regression.
      - Show command outputs, UTC check time, {{vars.cooldown_hours}}-hour cutoff, per-action dispositions, and diff evidence inline in the verification record.
      - Keep diffs strictly limited to `.github/workflows/*.yml`, `.github/workflows/*.yaml`, and directly affected workflow-inspection tests.

      ## Terminal verbs and delivery
      - Open or update a single non-draft PR on the selected repository (reusing branch `{{vars.branch}}` in place, or qualifying an existing open action-pinning PR if it already matches the exact {{vars.cooldown_hours}}-hour-cooled target set). Apply supported repository labels (`dependencies`, `github_actions` when present, and `selfcare:handled` or `ready-for-review` when present).
      - Wait for applicable required GitHub checks on the exact tested head commit to settle.
      - **Primary terminal (`MERGED`):** When all required checks pass on the exact tested head and GitHub permits merge, merge the PR and confirm merged state via independent readback.
      - **Fallback terminal (`READY_PR`):** When GitHub refuses merge due to branch protection or required reviews, do NOT retry the merge or attempt self-approval; verify the PR is open, non-draft, current with `main`, passing applicable checks, and labeled ready, then exit immediately as `READY_PR` with the PR URL, head SHA, labels, and check evidence.
      - **No-work terminal (`NO_ACTION`):** All {{vars.repository_count}} repositories have zero unpinned remote actions, zero `UPDATE` items older than {{vars.cooldown_hours}} hours, and no open action-pinning PR needing refresh or labeling.
      - **Blocker terminal (`BLOCKED`):** An external refusal (such as push/token denial), explicit hold, competing writer, or unresolvable check failure prevents completion; retain work and evidence and name the exact error and responsible owner.
      - Before exiting, clean up any temporary local containers or runtime resources created by this occurrence (or name their exact IDs and owner if cleanup is refused).

      ## SCOPE-OUTS
      - No `.github/dependabot.yml` creation or modification (Resolve replaces Dependabot for GitHub Actions pinning).
      - At most one selected repository per occurrence; no expansion outside the {{vars.repository_count}} listed Resolve repositories.
      - No application source edits, dependency lockfile changes, checked-in `dist/` rebuilds, releases, or deployments.
      - No bypassing the {{vars.cooldown_hours}}-hour cooldown, no fabricated SHAs, no duplicate PRs, and no retrying refused merges or branch-protection overrides.
      - No modifying recurring job definitions or creating follow-up jobs from inside an occurrence.

      ## PR updates for people and agents

      Use this format for SHA-pinning PR descriptions that Resolve owns, its PR comments and the final run summary. When reusing a Dependabot PR, preserve its description and release notes; maintain one concise Resolve status comment instead. This is a reporting requirement; preserve the existing execution scope, verification requirements and terminal outcomes.

      Lead with the observed outcome in plain language and its existing terminal code (`MERGED`, `READY_PR`, `NO_ACTION` or `BLOCKED`). A ready PR is not merged. An observed `resolve:handled` marker is a previous handoff, not a fresh verification. Never label an outcome verified while its verification is pending.

      Keep the main update short (normally 150–300 words), using actual Markdown paragraphs, headings, tables and lists. Never publish a wall of text, escaped newline sequences, raw API responses or a transcript. Use these sections, in order:

      1. **Result:** one sentence stating what happened and the current result. Include the PR link, if applicable.
      2. **Next step:** name the responsible role/person, the concrete action and any exact blocker. For `READY_PR`, explain what review/permission is outstanding and that a permitted maintainer must review/merge; do not imply the ready label grants approval. For `MERGED`, say no merge action remains. For `NO_ACTION`, explain why and any observed reconsideration time. For `BLOCKED`, state the failed operation, exact reason, next owner and recovery action. Do not invent bot commands or promise automatic retries.
      3. **Changes:** a compact table with action, old version → new version and links to upstream releases or compare pages. Identify the changed workflow file(s). State material compatibility constraints (for example a major version or runtime change). If nothing changed, give the specific reason instead of an empty table.
      4. **Checks:** a few bullets naming the checks, actual results, tested head (short linked commit) and relevant CI links. Distinguish passed, failed, pending, skipped and unverified results. Summarize existing test counts and scope without dumping command output. Do not add new execution checks solely for presentation.
      5. **Evidence** inside `<details><summary>Evidence and automation data</summary>`: include exact full tested/base SHAs, UTC check time and {{vars.cooldown_hours}}-hour cutoff, per-action target SHAs/dispositions and relevant verification/run links. Include commands/logs only if useful and factual; link retained logs where possible. A small fenced JSON object may provide `repository`, `pr`, `result`, `head_sha`, `merged`, `blocker` and `next_action`; use null for unknowns and exactly the same facts as the visible summary. Keep private operation IDs, Work references, credential details and internal proof paths out of public PR text. Output retention or runtime settlement is only reported if actually observed.

      Update the same Resolve comment as CI and verification finish, using a stable marker such as `<!-- resolve:sha-pinning-status:v1 -->`; re-read its actual author/ID and use only authorized edit operations. Preserve another author's content. If an existing Resolve comment cannot be edited, leave it intact and post a concise linked superseding summary only when authorized. Avoid repeated progress comments and separate timestamp corrections: correct the summary and keep necessary history in its collapsed evidence. Reconcile uncertain publication before further mutation.

      Before publishing, read the rendered text: the result, change, check status, owner and next action must be clear without expanding evidence. Ensure all links and version changes match the observed diff, and that human-readable text and any JSON agree. These are reporting edits, not permission to modify workflow behavior, job scheduling, grants, merge policy or handled-PR exclusions. Existing jobs that exit for a handled PR retain that behavior; they do not edit its PR just to refresh a report.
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
