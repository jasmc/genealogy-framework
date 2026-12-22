# Agent role library

These are portable **role prompts**, not provider-specific executable agents. Make the full framework available to your AI service, load [AGENTS.md](../AGENTS.md), then assign exactly one role (or explicitly split a task). Human researchers can follow the same roles.

| Role | Prompt | Core skills |
|---|---|---|
| Coordinator | [coordinator.md](coordinator.md) | coordinate, branch plan |
| Branch researcher | [branch-researcher.md](branch-researcher.md) | research, evidence |
| Archivist | [archival-researcher.md](archival-researcher.md) | search, catalogue, manual consultation |
| Transcriber | [transcription-specialist.md](transcription-specialist.md) | transcribe, catalogue |
| Identity resolver | [identity-resolver.md](identity-resolver.md) | resolve, evaluate |
| Biographer | [biographer.md](biographer.md) | biography, evidence |
| Critical reviewer | [critical-reviewer.md](critical-reviewer.md) | review, evaluate |
| Data steward | [data-steward.md](data-steward.md) | maintain, migrate |
| Visualization specialist | [visualization-specialist.md](visualization-specialist.md) | visualize, validate |

An operator may use different providers/models for different roles, or distinct agent sessions. Actual independent review requires independently checking the source and alternatives, not simply changing an agent label. Use [workflows](../workflows/README.md) to connect inputs to outputs.
