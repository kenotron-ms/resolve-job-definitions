---
version: 1
job:
  id: bundle-skills-library-dependencies
  trigger:
    type: schedule
    cron: "30 8 * * *"
    timezone: America/Los_Angeles
  fixed_params: [pipeline, delivery_mode, actor_delivery_policy, repo_url, workspace]
  variables:
    repos: [microsoft/amplifier-bundle-skills]
    package_root: modules/tool-skills
    package_scope: the tool-skills module
  params:
    repo_url: https://github.com/microsoft/amplifier-bundle-skills
  definition_source:
    repository: https://github.com/kenotron-ms/resolve-job-definitions
    path: jobs/amplifier-library-dependency-maintenance.md
---
Check library dependencies in `microsoft/amplifier-bundle-skills` and return the proposed changes for review.
