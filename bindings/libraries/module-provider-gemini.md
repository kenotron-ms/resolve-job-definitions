---
version: 1
job:
  id: module-provider-gemini-library-dependencies
  trigger:
    type: schedule
    cron: "30 9 * * *"
    timezone: America/Los_Angeles
  fixed_params: [pipeline, delivery_mode, actor_delivery_policy, repo_url, workspace]
  variables:
    repos: [microsoft/amplifier-module-provider-gemini]
    package_root: "."
    package_scope: "the root Python provider library project"
  params:
    repo_url: https://github.com/microsoft/amplifier-module-provider-gemini
  definition_source:
    repository: https://github.com/kenotron-ms/resolve-job-definitions
    path: jobs/amplifier-library-dependency-maintenance.md
---
Check library dependencies in `microsoft/amplifier-module-provider-gemini` and return the proposed changes for review.
