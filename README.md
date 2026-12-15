# Resolve job instruction templates

Intentionally public, reusable instruction text for Amplifier Resolve job definitions.
These files are instruction templates, not importable job-definition Markdown.
They contain no private production instructions, credentials, project identities,
repository grants or live schedules.

## Bind one shared source to multiple jobs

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
