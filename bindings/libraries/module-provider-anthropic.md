---
version: 1
job:
  id: module-provider-anthropic-library-dependencies
  trigger:
    type: schedule
    cron: "30 11 * * *"
    timezone: America/Los_Angeles
  fixed_params: [pipeline, delivery_mode, actor_delivery_policy, repo_url, workspace]
  variables:
    repos: [microsoft/amplifier-module-provider-anthropic]
    package_root: "."
    package_scope: "the root Python library project"
    repo_notes: "microsoft/amplifier-module-provider-anthropic has a root pyproject.toml/uv.lock with Python >=3.11 and cross-platform CI (Ubuntu, macOS, Windows). Preserve its offline provider/transport pytest checks without requiring live Anthropic credentials."
  params:
    repo_url: https://github.com/microsoft/amplifier-module-provider-anthropic
  definition_source:
    repository: https://github.com/kenotron-ms/resolve-job-definitions
    path: jobs/amplifier-library-dependency-maintenance.md
---
Check library dependencies in `microsoft/amplifier-module-provider-anthropic` and return the proposed changes for review.
