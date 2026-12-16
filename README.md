# Resolve job definitions

[Repository summary](jobs/repository-summary.md) is a complete job definition
with YAML frontmatter and a Markdown description. It uses the orchestrator
resolver and a manual trigger. Its explicit `task` input describes the report.

## Recurring maintenance jobs

Choose a definition by the decision the job needs to make. Each file contains
a complete scheduled `dot-graph` Goal job. Its instructions are the resolver
inputs `goal_condition` and `dtu_context`. The examples use public checkouts.
All times below are in `America/Los_Angeles`.

| Definition | Default schedule | Work per occurrence |
| --- | --- | --- |
| [Resolve Self Care dependency updates](jobs/resolve-platform-dependency-maintenance.md) | Every 20 minutes | Select one compatible change across eligible projects, including nested projects. |
| [Resolve Smart Tool dependency updates](jobs/resolve-smart-tool-dependency-maintenance.md) | Odd hours, on the hour | Prepare up to three updates for PR review. |
| [Amplifier library dependency updates](jobs/amplifier-library-dependency-maintenance.md) | Daily at 08:00 | Update one library, preserve supported minimums and leave merging to a maintainer. |
| [Resolve Actions SHA pinning](jobs/resolve-action-pinning-maintenance.md) | Daily at 06:00 | Audit the entire target list, prioritize unpinned actions and select at most one repository. |
| [Single-repository Actions SHA pinning](jobs/repository-action-pinning.md) | Daily at 06:00 | Maintain one repository and skip an open PR already marked `resolve:handled`. |

Browse the [per-repository bindings](bindings/README.md) for library updates
and single-repository SHA pinning. Each uses a shared file from this table.

**Delivery defaults to handback.** A run returns the proposed changes and
evidence to the caller. These examples supply no publication grants. The
instructions for PRs, reviews, labels and merges apply only to a separately
authorized actor configuration. A Git binding can set a trigger, variables
and resolver parameters. It cannot add repository grants, a worker bundle
or service connections. Keep project-specific configuration in a separately
reviewed job document when those settings are required.

### Customize a recurring job

For a single checkout, set the literal `repo_url` and the one-item `repos`
list together. For a group, use the group definition as the starting point for
a project-specific job document. Replace the example `repo_url` with the
Goal workspace and supply the service-granted access for each checkout.
List only eligible targets in `variables.repos`. A supporting read-only
checkout does not become a target. The list itself grants no access.
Keep workspace and delivery selectors in `fixed_params` for Git bindings.

For example, the following binding fields select a nested package. The
schedule stays with the binding. The source defaults to `main`.

```yaml
job:
  id: skills-library-updates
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
```

Preview with `job-definition-validate` and check the source commit, trigger,
checkout and both expanded inputs before saving. For this example,
`{{builtin.job_id}}` becomes `skills-library-updates` and
`{{vars.package_root}}` becomes `modules/tool-skills`. The service formats
`{{builtin.repos | bullets}}` as a list and `{{builtin.repos | csv}}` as a
line of text. Run the resolver preflight using the resulting parameters.
Validation and preflight do not enable a schedule or prove execution.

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

## Expand a repository list in the task

The [repository report](jobs/repository-report.md)
keeps instructions in `job.params.task`. This excerpt shows the template before expansion.

```yaml
task: |
  Prepare a short Markdown report for {{vars.audience}}.
  Job {{builtin.job_id}} covers these repositories:
  {{builtin.repos | bullets}}
```

Point two bindings at that file and the [shared repository list](variables.json).
Change the ID and audience for the second job. This fragment shows the binding fields.

```yaml
job:
  id: weekly-report
  variables:
    audience: release managers
  fixed_params: [delivery_mode, actor_delivery_policy, repo_url, workspace_repo]
  definition_source:
    repository: https://github.com/kenotron-ms/resolve-job-definitions
    path: jobs/repository-report.md
    variables_path: variables.json
```

Edit `repos` in the JSON file to update both jobs on their next runs.
To give one job a different list, set `job.variables.repos` on that binding.
The service reads both files from one commit and records it in
`definition_source_snapshot` and `variables_snapshot`. Check the expanded
task in `configuration.params.task` with `job-definition-validate`.
Keep the original template in the write request.

- `{{vars.name}}` uses a binding value or the shared job's default.
  `{{shared.name}}` reads a value directly from the JSON file.
- `{{builtin.repos}}` uses the binding list, then the JSON list, then the
  job's default list. Without a list, it uses named repository accesses
  and reads, falling back to configured trigger repositories. This grants
  no access.
- For a resolver that accepts a list, write `repos: "{{builtin.repos}}"`.
  A whole reference preserves the JSON type. In prose, use `| bullets`
  for Markdown or `| csv` for a comma-separated line.
- Other built-ins include `project_id`, `job_id`, `occurrence_id`,
  `trigger_type`, `trigger_repositories` and the matched GitHub issue or
  pull request's `trigger_repository`. Check `variable_render.preview_fields`
  in the configuration for preview samples. Each run gets its actual values.

Use built-ins directly in any job. For example, `Report for {{builtin.job_id}}`
works without a `variables` section. Use `job.variables` for custom values
such as `audience` or to override a default.

Only resolver input values expand. Keep delivery, publication, fixed and
event inputs literal. Missing names, cycles and unsupported formats fail
validation.

## Contributing

Publish only material deliberately written for public reuse. Keep instructions
independent of private projects. Review changes as executable input selected by
operators; do not add credentials or project-specific permissions. Use pull requests
for changes after the initial publication.
