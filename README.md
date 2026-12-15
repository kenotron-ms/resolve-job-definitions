# Resolve job definitions

[Repository summary](jobs/repository-summary.md) is a complete job definition
with YAML frontmatter and a Markdown description. It uses the orchestrator
resolver and a manual trigger. Its explicit `task` input describes the report.

## Link a complete definition

On a service supporting `job.definition_source`, use a project job ID and
the public file location. This fragment shows the binding fields only.

```yaml
job:
  id: summary-a
  fixed_params: [delivery_mode, actor_delivery_policy, repo_url, workspace_repo]
  params:
    branch: main
  definition_source:
    repository: https://github.com/kenotron-ms/resolve-job-definitions
    path: jobs/repository-summary.md
```

The Smart Tool requires `delivery_mode`, `actor_delivery_policy` and `repo_url`
in `fixed_params` to keep delivery and publication choices stable. This
example also fixes `workspace_repo` so a source edit cannot switch the
orchestrator's workspace to another repository.

Use a second ID such as `summary-b` to share the same file. Preview the
binding through `job-definition-validate` before saving. Each new occurrence
reads the file on `main` and keeps its selected commit, exact document and
effective inputs. Earlier runs continue with their original selection.
The trigger is imported when the binding revision is saved. Change the
binding explicitly to change timing or execution scope. The service checks
project permissions separately.

## Customize a job

Keep the task in the shared file. In the example above, `branch: main`
selects the workspace branch for this job. Another job can supply a
different branch. Omit the key to follow the shared value. Each binding
parameter replaces one whole value, including a list or an object.
The file can omit the ID, trigger or inputs supplied by the binding.

Check the combined job with `job-definition-validate` and the resolver's
preparation interface. Inspect `configuration.params` and
`configuration.definition_source_snapshot` before saving. An invalid or
unavailable source rejects new work. The service must support the binding
fields you use.

## Contributing

Publish only material deliberately written for public reuse. Keep instructions
independent of private projects. Review changes as executable input selected by
operators; do not add credentials or project-specific permissions. Use pull requests
for changes after the initial publication.
