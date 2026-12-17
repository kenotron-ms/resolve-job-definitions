# Recurring job bindings

Each file is a complete binding. Preview it as job Markdown in a Resolve
project that supports Git sources and variables. These examples follow
`main`, use public checkouts and return changes through handback. Publishing
a file here does not activate a schedule. Check the expanded inputs, project
access and trigger before saving. Use a distinct job ID for each binding.

## Library dependencies

[One shared definition](../jobs/amplifier-library-dependency-maintenance.md)
serves all bindings below. Times use `America/Los_Angeles` and are staggered
30 minutes apart. The Skills package lives under `modules/tool-skills`.
Foundation covers its root library and maintained modules.

### Wave 1

| Binding | Daily start |
| --- | --- |
| [microsoft/amplifier-module-tool-filesystem](libraries/module-tool-filesystem.md) | 08:00 |
| [microsoft/amplifier-bundle-skills](libraries/bundle-skills.md) | 08:30 |
| [microsoft/amplifier-foundation](libraries/foundation.md) | 09:00 |
| [microsoft/amplifier-module-provider-gemini](libraries/module-provider-gemini.md) | 09:30 |
| [microsoft/amplifier-module-tool-mcp](libraries/module-tool-mcp.md) | 10:00 |
| [microsoft/amplifier-module-tool-web](libraries/module-tool-web.md) | 10:30 |
| [microsoft/amplifier-module-hooks-logging](libraries/module-hooks-logging.md) | 11:00 |

### Wave 2

| Binding | Daily start |
| --- | --- |
| [microsoft/amplifier-module-provider-anthropic](libraries/module-provider-anthropic.md) | 11:30 |
| [microsoft/amplifier-module-provider-openai](libraries/module-provider-openai.md) | 12:00 |
| [microsoft/amplifier-module-provider-azure-openai](libraries/module-provider-azure-openai.md) | 12:30 |
| [microsoft/amplifier-module-tool-bash](libraries/module-tool-bash.md) | 13:00 |
| [microsoft/amplifier-module-tool-todo](libraries/module-tool-todo.md) | 13:30 |

## GitHub Actions SHA pinning

[One shared definition](../jobs/repository-action-pinning.md) applies the
single-repository policy. Times use `America/Los_Angeles` (staggered across
Wave 2 to avoid simultaneous worker bursts).
For a group that selects one repository per occurrence, use the
[Resolve group definition](../jobs/resolve-action-pinning-maintenance.md).

### Wave 1

- [microsoft/amplifier-ahp-client-kit](actions/ahp-client-kit.md)
- [microsoft/amplifier-module-provider-anthropic](actions/module-provider-anthropic.md)
- [microsoft/amplifier-module-provider-gemini](actions/module-provider-gemini.md)
- [microsoft/amplifier-module-provider-openai](actions/module-provider-openai.md)
- [microsoft/amplifier-module-tool-bash](actions/module-tool-bash.md)
- [microsoft/amplifier-module-tool-filesystem](actions/module-tool-filesystem.md)
- [microsoft/amplifier-module-tool-todo](actions/module-tool-todo.md)
- [microsoft/amplifier-portability](actions/portability.md)
- [microsoft/amplifier-publishing](actions/publishing.md)
- [microsoft/amplifier-unified-host](actions/unified-host.md)

### Wave 2

| Binding | Daily start |
| --- | --- |
| [microsoft/amplifier-core](actions/core.md) | 06:15 |
| [microsoft/amplifier-foundation](actions/foundation.md) | 06:30 |
| [microsoft/amplifier-bundle-skills](actions/bundle-skills.md) | 06:45 |
| [microsoft/amplifier-module-tool-web](actions/module-tool-web.md) | 07:00 |
| [microsoft/amplifier-module-tool-mcp](actions/module-tool-mcp.md) | 07:15 |
| [microsoft/amplifier-app-cli](actions/app-cli.md) | 07:30 |
