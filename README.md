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
  fixed_params: [delivery_mode, actor_delivery_policy, repo_url]
  definition_source:
    repository: https://github.com/kenotron-ms/resolve-job-definitions
    path: jobs/repository-summary.md
```

The Smart Tool requires these three `fixed_params` names so a source edit
cannot change delivery or repository selection, even when a field starts absent.

Use a second ID such as `summary-b` to share the same file. Preview the
binding through `job-definition-validate` before saving. Each new occurrence
reads the file on `main` and keeps its selected commit, exact document and
effective inputs. Earlier runs continue with their original selection.
The trigger is imported when the binding revision is saved. Change the
binding explicitly to change timing or execution scope. The service checks
project permissions separately.

## Bind shared instructions to a parameter

The files in [instructions](instructions/) are plain instruction text.
They can be shared independently of a complete job definition.

On a Resolve service supporting `job.instruction_sources`, each local job binding
selects its resolver and an existing string parameter from that resolver's schema.
Bind that parameter to the same public file. This fragment is not a complete or
importable definition:

```yaml
instruction_sources:
  goal_condition:
    repository: https://github.com/kenotron-ms/resolve-job-definitions
    path: instructions/repository-summary.md
```

`ref` defaults to `main`; no manual commit pin is required. The named parameter is
replaced with the entire literal file. The local job definition retains resolver,
trigger/schedule, identities, access and enabled/archive state. The text grants no
publication or repository authority. Variable rendering is a separate capability.

Validate the complete local document with the selected service's
`POST /api/projects/{project_id}/job-definitions/validate` or Smart Tool
`job-definition-validate`, then use the resolver's supported preparation/preflight.
Inspect the effective parameters and `instruction_source_snapshots` in the service
response. Validation is separate from saving, enabling and execution.

New occurrences refresh `main` and retain its resolved commit, path, exact content
and SHA-256. Editing this file updates future occurrences of both bindings.
Existing occurrences and retries keep the earlier selected content. Occurrence
history exposes the selection; definition revision reads retain the reference.
An unavailable or invalid source rejects a new occurrence rather than executing
an inline placeholder or silently using an old copy. Old inline definitions keep
their maintained interfaces. Source support requires the corresponding platform
release; publication of this template alone does not establish deployed support.

## Contributing

Publish only material deliberately written for public reuse. Keep instructions
independent of private projects. Review changes as executable input selected by
operators; do not add credentials or project-specific permissions. Use pull requests
for changes after the initial publication.
