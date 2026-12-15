---
version: 1
job:
  id: repository-report
  name: Prepare a repository report
  resolver: orchestrator
  trigger:
    type: manual
  variables:
    audience: maintainers
    repos: [kenotron-ms/resolve-job-definitions]
  params:
    workspace_repo: kenotron-ms/resolve-job-definitions
    branch: main
    task: |
      Prepare a short Markdown report for {{vars.audience}}.
      Job {{builtin.job_id}} covers these repositories:
      {{builtin.repos | bullets}}
      Use only available, authorized sources. Cite the files you read.
      Mark repositories you cannot inspect as unavailable.
      Return the report as an artifact. Leave all repositories unchanged.
---
# Repository report

The task uses a repository list and a per-job audience. When run on its own,
the job covers this example collection. A Git binding can select the shared
list in `variables.json`. Listing a repository grants no access.
