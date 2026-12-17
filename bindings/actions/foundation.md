---
version: 1
job:
  id: foundation-action-pinning
  trigger:
    type: schedule
    cron: "30 6 * * *"
    timezone: America/Los_Angeles
  fixed_params: [pipeline, delivery_mode, actor_delivery_policy, repo_url, workspace]
  variables:
    repos: [microsoft/amplifier-foundation]
    project_name: "Amplifier Foundation"
    test_policy: "uses the existing non-live CI selection and requires no paid model calls or live provider credentials."
    ci_notes: "Read the current README.md, AGENTS.md and CI workflows (.github/workflows/*.yml) before changes. Preserve the Python 3.11/3.12/3.13 Linux/Windows/macOS workflows and consumer checks."
  params:
    repo_url: https://github.com/microsoft/amplifier-foundation
  definition_source:
    repository: https://github.com/kenotron-ms/resolve-job-definitions
    path: jobs/repository-action-pinning.md
---
Check GitHub Actions pins in `microsoft/amplifier-foundation` and return the proposed changes for review.
