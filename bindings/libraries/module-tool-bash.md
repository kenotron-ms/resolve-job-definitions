---
version: 1
job:
  id: module-tool-bash-library-dependencies
  trigger:
    type: schedule
    cron: "0 13 * * *"
    timezone: America/Los_Angeles
  fixed_params: [pipeline, delivery_mode, actor_delivery_policy, repo_url, workspace]
  variables:
    repos: [microsoft/amplifier-module-tool-bash]
    package_root: "."
    package_scope: "the root Python library project"
    repo_notes: "microsoft/amplifier-module-tool-bash has a root pyproject.toml/uv.lock with Python >=3.11 and cross-platform CI (Ubuntu, macOS, Windows). Preserve its frozen all-extras/dev install and pytest checks."
  params:
    repo_url: https://github.com/microsoft/amplifier-module-tool-bash
  definition_source:
    repository: https://github.com/kenotron-ms/resolve-job-definitions
    path: jobs/amplifier-library-dependency-maintenance.md
---
Check library dependencies in `microsoft/amplifier-module-tool-bash` and return the proposed changes for review.
