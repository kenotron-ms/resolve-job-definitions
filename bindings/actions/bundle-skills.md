---
version: 1
job:
  id: bundle-skills-action-pinning
  trigger:
    type: schedule
    cron: "45 6 * * *"
    timezone: America/Los_Angeles
  fixed_params: [pipeline, delivery_mode, actor_delivery_policy, repo_url, workspace]
  variables:
    repos: [microsoft/amplifier-bundle-skills]
    project_name: "Skills Bundle"
    test_policy: "uses the existing non-live CI selection and requires no paid model calls or live provider credentials."
    ci_notes: "Read the current README.md, AGENTS.md and CI workflows before changes. Preserve tests for modules/tool-skills and any root bundle validation steps."
  params:
    repo_url: https://github.com/microsoft/amplifier-bundle-skills
  definition_source:
    repository: https://github.com/kenotron-ms/resolve-job-definitions
    path: jobs/repository-action-pinning.md
---
Check GitHub Actions pins in `microsoft/amplifier-bundle-skills` and return the proposed changes for review.
