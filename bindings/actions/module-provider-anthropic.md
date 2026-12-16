---
version: 1
job:
  id: module-provider-anthropic-action-pinning
  trigger:
    type: schedule
    cron: "0 6 * * *"
    timezone: America/Los_Angeles
  fixed_params: [pipeline, delivery_mode, actor_delivery_policy, repo_url, workspace]
  variables:
    repos: [microsoft/amplifier-module-provider-anthropic]
    project_name: "Anthropic Provider"
    test_policy: "uses the existing non-live CI selection and requires no genuine provider credentials or live model calls."
  params:
    repo_url: https://github.com/microsoft/amplifier-module-provider-anthropic
  definition_source:
    repository: https://github.com/kenotron-ms/resolve-job-definitions
    path: jobs/repository-action-pinning.md
---
Check GitHub Actions pins in `microsoft/amplifier-module-provider-anthropic` and return the proposed changes for review.
