---
version: 1
job:
  id: foundation-library-dependencies
  trigger:
    type: schedule
    cron: "0 9 * * *"
    timezone: America/Los_Angeles
  fixed_params: [pipeline, delivery_mode, actor_delivery_policy, repo_url, workspace]
  variables:
    repos: [microsoft/amplifier-foundation]
    package_root: "."
    package_scope: "the root Python library and its maintained Python library/module projects, with one coherent selected dependency group for the entire repository"
  params:
    repo_url: https://github.com/microsoft/amplifier-foundation
  definition_source:
    repository: https://github.com/kenotron-ms/resolve-job-definitions
    path: jobs/amplifier-library-dependency-maintenance.md
---
Check library dependencies in `microsoft/amplifier-foundation` and return the proposed changes for review.
