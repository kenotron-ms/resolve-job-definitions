---
version: 1
job:
  id: module-tool-mcp-action-pinning
  trigger:
    type: schedule
    cron: "15 7 * * *"
    timezone: America/Los_Angeles
  fixed_params: [pipeline, delivery_mode, actor_delivery_policy, repo_url, workspace]
  variables:
    repos: [microsoft/amplifier-module-tool-mcp]
    project_name: "MCP Tool"
    test_policy: "uses the existing non-live CI selection and requires no paid model calls or live MCP credentials."
    ci_notes: "Read the current README.md, AGENTS.md and CI workflows before changes. Preserve the existing offline pytest suite and workflow structure."
  params:
    repo_url: https://github.com/microsoft/amplifier-module-tool-mcp
  definition_source:
    repository: https://github.com/kenotron-ms/resolve-job-definitions
    path: jobs/repository-action-pinning.md
---
Check GitHub Actions pins in `microsoft/amplifier-module-tool-mcp` and return the proposed changes for review.
