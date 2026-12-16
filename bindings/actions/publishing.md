---
version: 1
job:
  id: publishing-action-pinning
  trigger:
    type: schedule
    cron: "0 6 * * *"
    timezone: America/Los_Angeles
  fixed_params: [pipeline, delivery_mode, actor_delivery_policy, repo_url, workspace]
  variables:
    repos: [microsoft/amplifier-publishing]
    project_name: "Publishing"
    test_policy: "uses the existing offline checks and requires no live provider credentials."
  params:
    repo_url: https://github.com/microsoft/amplifier-publishing
  definition_source:
    repository: https://github.com/kenotron-ms/resolve-job-definitions
    path: jobs/repository-action-pinning.md
---
Check GitHub Actions pins in `microsoft/amplifier-publishing` and return the proposed changes for review.
