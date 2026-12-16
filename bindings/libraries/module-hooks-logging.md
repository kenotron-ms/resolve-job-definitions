---
version: 1
job:
  id: module-hooks-logging-library-dependencies
  trigger:
    type: schedule
    cron: "0 11 * * *"
    timezone: America/Los_Angeles
  fixed_params: [pipeline, delivery_mode, actor_delivery_policy, repo_url, workspace]
  variables:
    repos: [microsoft/amplifier-module-hooks-logging]
    package_root: "."
    package_scope: "the root Python hook library project"
  params:
    repo_url: https://github.com/microsoft/amplifier-module-hooks-logging
  definition_source:
    repository: https://github.com/kenotron-ms/resolve-job-definitions
    path: jobs/amplifier-library-dependency-maintenance.md
---
Check library dependencies in `microsoft/amplifier-module-hooks-logging` and return the proposed changes for review.
