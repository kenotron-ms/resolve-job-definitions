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
    project_name: "Gemini Provider"
    test_policy: "requires no paid model calls or live Gemini credentials."
    ci_notes: "Read the current README.md, AGENTS.md, CONTRIBUTING.md and applicable subtree guidance before changes. Follow the repository's existing non-live CI workflow and test selection. Refresh this observation against current main at execution time. This context does not request a Digital Twin Universe deployment, live model call, application release or infrastructure change."
    workspace_notes: "Work, test and publish only the selected target repository. Before finalization retain its declared head_ref, checkout ancestry and clean status. If the workspace uses a coordination root with a single child submodule, source_commit records the coordination-root HEAD while delivery-manifest.json separately records the exact tested child, PR head and merge SHA."
  params:
    pipeline: goal
    delivery_mode: handback
    repo_url: https://github.com/microsoft/amplifier-module-provider-gemini
    goal_condition: |
      # {{vars.project_name}} GitHub Actions SHA Pinning

      ## Outcome
      For `{{builtin.repos | csv}}` only, confirm a {{vars.cooldown_hours}}-hour-cooled GitHub Actions SHA-pinning PR is `MERGED` when repository rules permit verified merge, OR confirm `READY_PR` when merge permission, required reviews or branch protection prevent merging an otherwise ready PR, OR confirm `NO_ACTION` for this repository, OR conclusively report `BLOCKED` with the exact blocker and next owner.

      ## Repository and release eligibility
      1. Read open action-update PR metadata for `{{builtin.repos | csv}}` first. An open action-update PR carrying `resolve:handled` is already handed off: report `NO_ACTION` with its URL and marker, then exit without refreshing, retesting, relabeling, retrying merge or creating another action-update PR. This observation does not claim a fresh readiness verification. Otherwise fetch current `main`, record its commit SHA, the UTC eligibility check time and the exact cutoff (`check_time - {{vars.cooldown_hours}} hours`). This is the sole repository for this job and this run; retain it through implementation, verification and recovery.
      2. Inspect `.github/workflows/*.yml` and `.github/workflows/*.yaml`, plus open action-pinning and Dependabot `github-actions` PRs. Reconcile existing work before publication; do not create a competing PR or race an active writer.
      3. Prioritize unpinned remote action `uses:` references, then refresh already-pinned remote actions to newer compatible stable releases or tracked internal-action commits published at or before the cutoff.
      4. Resolve each candidate's authentic 40-character lowercase hexadecimal commit SHA, commit/tag timestamp and target `action.yml`. Use `git ls-remote` and shallow Git fetches for external upstream metadata; use authenticated `gh api` for the target repository. Do not depend on unauthenticated `api.github.com` REST calls or guess a SHA.
      5. Record one disposition per candidate: `UPDATE` for a compatible authentic SHA at or before the cutoff; `DEFER_COOLDOWN` with earliest reconsideration UTC time for a newer release inside {{vars.cooldown_hours}} hours; `DEFER_HIGH_RISK` with the specific incompatibility for a breaking change requiring workflow redesign; or `SKIP_UNKNOWN` with the missing metadata. If missing metadata prevents a conclusive audit, report `BLOCKED` rather than inventing a no-work result.

      ## Prepare and verify
      - Change an `UPDATE` action reference to `<action>@<40-char-sha> # <tag-or-ref>`. Leave local `./` and `docker://` actions unchanged.
      - Preserve YAML validity, normalized workflow structure, triggers, permissions, matrix definitions, step inputs, run scripts and non-action bundle URLs.
      - Limit changes to `.github/workflows/*.yml`, `.github/workflows/*.yaml` and directly affected workflow-inspection tests. Update hardcoded action-SHA assertions when needed. Confirm the published GitHub PR file list has that same allowed scope against the observed current main before readiness or handled labels are applied.
      - Run the repository's applicable affected tests and compare suspected failures with unchanged current `main` before attributing a regression. Use its existing non-live CI test selection; this pin-only task {{vars.test_policy}}
      - Retain actual command results, exact tested commit, eligibility times, per-action dispositions and diff evidence. An independent verifier must check the claimed outcome and exact candidate or PR head.

      ## Delivery and terminal outcomes
      - Maintain one non-draft action-pinning PR for this repository. Qualify or update an existing suitable PR when permitted; otherwise use `codex/action-sha-pinning` for authorized new work after resolving overlap. An inaccessible or actively owned competing PR is an explicit blocker, not permission to duplicate it.
      - Apply `dependencies` and `github_actions`. Ensure the repository labels `ready-to-merge` and `resolve:handled` exist, creating them through authorized repository operations if needed. Wait for applicable required GitHub checks on the exact tested head to settle. For a manual merge handoff, apply `ready-to-merge` only after the published PR head, applicable checks and independent verification are confirmed. Apply `resolve:handled` to a successfully verified MERGED or READY_PR handoff so subsequent runs exclude that PR. A failed or incomplete candidate is not marked handled. Remove `ready-to-merge` before changing a PR head or when its readiness is invalidated; a stale label is not verification evidence.
      - `MERGED`: Required checks pass on the exact tested head, GitHub permits the ordinary merge, and independent readback confirms the PR merged and records the actual merge commit. Verify the resulting tree against the tested candidate and apply `resolve:handled` to the completed PR.
      - `READY_PR`: A single published, open, non-draft PR is current with `main`, its exact head passes applicable checks and independent verification, and it carries `dependencies`, `github_actions`, `ready-to-merge` and `resolve:handled`. When merge permission, required reviews or branch protection prevent the ordinary merge, this ready PR is a successful outcome. Do not retry a refused merge or attempt self-approval. Report its URL, head SHA, labels, check evidence and the remaining manual merge action, then exit.
      - `NO_ACTION`: Either an open action-update PR is already labeled `resolve:handled` and is left for its human owner without repeated processing, OR this repository has no unpinned remote action references, no eligible `UPDATE` items and no unhandled open action-pinning PR requiring refresh or labeling. Retain the observed handoff URL/marker for the first case, or the completed audit and deferred dispositions for the second. Do not claim an old handoff was freshly tested.
      - `BLOCKED`: A demonstrated refusal prevents publication or qualification of a ready PR, or an explicit hold, competing writer, inconclusive required metadata or unresolved check failure prevents completion. Preserve work and evidence and name the exact error and responsible owner. Missing merge permission alone is handled by `READY_PR` when its stated PR, verification and label requirements are satisfied.
      - Before exiting, clean up temporary local containers or runtime resources created by this occurrence, or identify their exact IDs and owner if cleanup is refused.

      ## Scope-outs
      - No work in another repository and no repository selection or batch processing.
      - No application source edits, dependency lockfile changes, checked-in `dist/` rebuilds, releases or deployments.
      - No `.github/dependabot.yml` creation or modification.
      - No bypassing the cooldown, fabricated SHAs, duplicate PRs, retries of refused merges or branch-protection overrides.
      - No modifying recurring job definitions or creating follow-up jobs from inside a run.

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

      Relevant CI and repository guidance
      {{vars.ci_notes}}

      Workspace preparation
      {{vars.workspace_notes}}

      Canonical PR handoff labels
      Use `resolve:handled` as the processed-PR marker. At run start inspect open
      action-update PR metadata for {{builtin.repos | csv}}. If one is labeled
      `resolve:handled`, report the existing handoff as `NO_ACTION` and stop
      without further processing or another action-update PR. For new successful
      work, use `ready-to-merge` to identify a verified passing PR awaiting manual
      merge because merge rights or repository rules prevent automatic merge, and
      apply `resolve:handled` at the successful handoff. Keep the two meanings
      distinct. Do not mark a failed or incomplete candidate handled. Remove
      `ready-to-merge` before a head change or if checks stop passing. Keep
      uncertain publication operations separate from a confirmed refusal:
      reconcile the original effect before a dependent mutation and never replay
      a push, PR creation or merge just to obtain logs.

      Existing PR base-reference reconciliation
      When qualifying an unhandled existing PR, compare the actual GitHub PR file
      list with the allowed workflow/test scope and the candidate diff against
      independently observed current `main`. An existing PR can retain an older
      recorded base SHA after its head integrates current `main`. If that stale
      base makes its file list include unrelated changes while the
      current-main-to-tested-head comparison is correctly scoped, refresh the
      already-selected base reference using the supported update-PR API and the
      observed `base.ref` (`main`), preserving the exact tested head.
      Independently read back the base SHA, unchanged head and PR file list before
      applying readiness or handled labels. Do not retarget to another branch,
      force-push history or claim a broad PR is scoped merely because a local
      comparison is narrow.

      Proof and delivery reporting
      Retain useful nonempty verification evidence under `.ai/goal_proof` using
      the existing Goal proof collector (structured JSON records per command with
      actual command, UTC observation time, exit status, stdout and stderr, plus
      `delivery-manifest.json` and programmatically hashed `selection.json`).
      Lead the report with the observed result and next action. Include affected
      workflows, old and new versions, upstream links, tested commit and checks.
      Put timestamps, full hashes and matching JSON in a collapsed evidence
      section. For authorized publication, update one status comment in place
      as results arrive. Keep private run IDs and proof paths out of public PR
      text and clean up owned resources.
---
# Single repository GitHub Actions SHA pinning

Create one binding per repository. A previously handled PR belongs to
its human reviewer until the marker is removed.
