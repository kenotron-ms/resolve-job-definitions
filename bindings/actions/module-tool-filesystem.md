---
version: 1
job:
  id: module-tool-filesystem-action-pinning
  trigger:
    type: schedule
    cron: "0 6 * * *"
    timezone: America/Los_Angeles
  fixed_params: [pipeline, delivery_mode, actor_delivery_policy, repo_url, workspace]
  variables:
    repos: [microsoft/amplifier-module-tool-filesystem]
    project_name: "Filesystem Tool"
    test_policy: "uses the existing non-live CI selection and requires no genuine provider credentials or live model calls."
  params:
    repo_url: https://github.com/microsoft/amplifier-module-tool-filesystem
  definition_source:
    repository: https://github.com/kenotron-ms/resolve-job-definitions
    path: jobs/repository-action-pinning.md
---
Check GitHub Actions pins in `microsoft/amplifier-module-tool-filesystem` and return the proposed changes for review.
