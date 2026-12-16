---
version: 1
job:
  id: module-provider-gemini-action-pinning
  trigger:
    type: schedule
    cron: "0 6 * * *"
    timezone: America/Los_Angeles
  fixed_params: [pipeline, delivery_mode, actor_delivery_policy, repo_url, workspace]
  variables:
    repos: [microsoft/amplifier-module-provider-gemini]
    project_name: "Gemini Provider"
    test_policy: "requires no paid model calls or live Gemini credentials."
  params:
    repo_url: https://github.com/microsoft/amplifier-module-provider-gemini
  definition_source:
    repository: https://github.com/kenotron-ms/resolve-job-definitions
    path: jobs/repository-action-pinning.md
---
Check GitHub Actions pins in `microsoft/amplifier-module-provider-gemini` and return the proposed changes for review.
