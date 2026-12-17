---
version: 1
job:
  id: app-cli-action-pinning
  trigger:
    type: schedule
    cron: "30 7 * * *"
    timezone: America/Los_Angeles
  fixed_params: [pipeline, delivery_mode, actor_delivery_policy, repo_url, workspace]
  variables:
    repos: [microsoft/amplifier-app-cli]
    project_name: "Amplifier App CLI"
    test_policy: "uses the existing non-live CI selection and requires no paid model calls or live provider credentials."
    ci_notes: "Read the current README.md, AGENTS.md and CI workflows before changes. Preserve the existing Python test and lint workflows."
  params:
    repo_url: https://github.com/microsoft/amplifier-app-cli
  definition_source:
    repository: https://github.com/kenotron-ms/resolve-job-definitions
    path: jobs/repository-action-pinning.md
---
Check GitHub Actions pins in `microsoft/amplifier-app-cli` and return the proposed changes for review.
