---
version: 1
job:
  id: core-action-pinning
  trigger:
    type: schedule
    cron: "15 6 * * *"
    timezone: America/Los_Angeles
  fixed_params: [pipeline, delivery_mode, actor_delivery_policy, repo_url, workspace]
  variables:
    repos: [microsoft/amplifier-core]
    project_name: "Amplifier Core"
    test_policy: "uses the existing non-live CI selection and requires no paid model calls or live provider credentials."
    ci_notes: "Read the current README.md, AGENTS.md and CI workflows (.github/workflows/*.yml) before changes. Preserve the existing Python/Rust build and test matrices, fail-fast settings and platform coverage."
  params:
    repo_url: https://github.com/microsoft/amplifier-core
  definition_source:
    repository: https://github.com/kenotron-ms/resolve-job-definitions
    path: jobs/repository-action-pinning.md
---
Check GitHub Actions pins in `microsoft/amplifier-core` and return the proposed changes for review.
