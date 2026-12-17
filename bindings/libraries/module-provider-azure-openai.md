---
version: 1
job:
  id: module-provider-azure-openai-library-dependencies
  trigger:
    type: schedule
    cron: "30 12 * * *"
    timezone: America/Los_Angeles
  fixed_params: [pipeline, delivery_mode, actor_delivery_policy, repo_url, workspace]
  variables:
    repos: [microsoft/amplifier-module-provider-azure-openai]
    package_root: "."
    package_scope: "the root Python library project"
    repo_notes: "microsoft/amplifier-module-provider-azure-openai has a root pyproject.toml/uv.lock with Python >=3.11. Preserve its documented offline provider and authentication unit tests without live Azure OpenAI calls."
  params:
    repo_url: https://github.com/microsoft/amplifier-module-provider-azure-openai
  definition_source:
    repository: https://github.com/kenotron-ms/resolve-job-definitions
    path: jobs/amplifier-library-dependency-maintenance.md
---
Check library dependencies in `microsoft/amplifier-module-provider-azure-openai` and return the proposed changes for review.
