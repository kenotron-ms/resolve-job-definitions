# Recurring job bindings

Each file is a complete binding. Preview it as job Markdown in a Resolve
project that supports Git sources and variables. These examples follow
`main`, use public checkouts and return changes through handback. Publishing
a file here does not activate a schedule. Check the expanded inputs, project
access and trigger before saving. Use a distinct job ID for each binding.

## Library dependencies

[One shared definition](../jobs/amplifier-library-dependency-maintenance.md)
serves all seven bindings. Times use `America/Los_Angeles`. The Skills
package lives under `modules/tool-skills`. Foundation covers its root
library and maintained modules.

| Binding | Daily start |
| --- | --- |
| [microsoft/amplifier-module-tool-filesystem](libraries/module-tool-filesystem.md) | 08:00 |
| [microsoft/amplifier-bundle-skills](libraries/bundle-skills.md) | 08:30 |
| [microsoft/amplifier-foundation](libraries/foundation.md) | 09:00 |
| [microsoft/amplifier-module-provider-gemini](libraries/module-provider-gemini.md) | 09:30 |
| [microsoft/amplifier-module-tool-mcp](libraries/module-tool-mcp.md) | 10:00 |
| [microsoft/amplifier-module-tool-web](libraries/module-tool-web.md) | 10:30 |
| [microsoft/amplifier-module-hooks-logging](libraries/module-hooks-logging.md) | 11:00 |

## GitHub Actions SHA pinning

[One shared definition](../jobs/repository-action-pinning.md) applies the
single-repository policy. Each example uses 06:00 in `America/Los_Angeles`.
For a group that selects one repository per occurrence, use the
[Resolve group definition](../jobs/resolve-action-pinning-maintenance.md).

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
