---
version: 1
job:
  id: repository-summary
  name: Summarize the public job definitions
  resolver: orchestrator
  trigger:
    type: manual
  params:
    workspace_repo: kenotron-ms/resolve-job-definitions
    branch: main
    task: |
      Read README.md and the files in jobs/ and instructions/.
      Write a concise Markdown report listing each reusable definition,
      its trigger, its resolver and the inputs that select its work.
      Cite file paths for each entry and flag missing documentation.
      Return the report as an artifact. Leave the repository unchanged.
---
# Repository summary

Run manually to inventory this public collection. The task in the YAML
frontmatter supplies the resolver instructions. This description explains
the example to readers.
