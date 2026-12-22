# Research-plan coverage

This repository publishes the reusable research procedure, not anyone's actual family data. The operator provides their own AI service, permissions and private workspace. The optional local software provides the derived representations and integrity tooling; the agents remain responsible for research and interpretation.

| Original research requirement | Where to find it |
|---|---|
| Start with any central person and existing files; normalize, deduplicate, create a private project | [Initialization workflow](../workflows/initialize-project.md), [project-init skill](../skills/genealogy-project-init/SKILL.md) |
| Recursive branch units every three generations; same person across paths; missing positions and oldest frontier | [Branch rules](../rules/BRANCHES.md), [branch planning](../skills/genealogy-branch-planning/SKILL.md) |
| One permanent person ID and one continuously updated biographical profile | [Identity resolution](../skills/genealogy-identity-resolution/SKILL.md), [biography](../skills/genealogy-biography/SKILL.md), [profile template](../templates/person-profile.md) |
| Evidence quality, literal transcription, citations, alternatives and independent critical review | [Evidence rules](../rules/EVIDENCE.md), [source catalogue](../skills/genealogy-source-catalogue/SKILL.md), [transcription](../skills/genealogy-transcription/SKILL.md), [critical review](../skills/genealogy-critical-review/SKILL.md) |
| Portuguese digital archives, parish and civil records, additional documentary sources and manual requests | [Portuguese archives skill](../skills/genealogy-portuguese-archives/SKILL.md), [guide](../skills/genealogy-portuguese-archives/references/portuguese-archive-guide.md), [country workflow](../workflows/portuguese-archive-research.md), [manual consultation](../workflows/manual-consultation.md) |
| Reusable specialist agents and coordinated independent research across branches | [Agent roles](../agents/README.md), [parallel research](../workflows/parallel-research.md), [coordination skill](../skills/genealogy-coordinate/SKILL.md) |
| Rotate branches, prioritize oldest frontier while checking weak recent links, record previously searched intervals, negative findings and exact restart | [Branch rules](../rules/BRANCHES.md), [session workflow](../workflows/research-session.md), [research map](../templates/research-map.md) |
| Guarded writes, reconciliation, maintenance, version history and validated recovery | [Review/integrate](../workflows/review-and-integrate.md), [maintenance](../workflows/maintenance.md), [operations](OPERATIONS.md) |
| Concentric circular and traditional tree in the same interactive HTML, selectable occurrences, biography, sources, relationships, recentering, search, zoom, depth and expansion/collapse | [Visualization skill](../skills/genealogy-visualization/SKILL.md), [HTML template](../genealogy_framework/assets/explorer.html), [ready-to-open fictional example](../examples/explorer.html) |
| Repeated ancestors / pedigree collapse, unresolved positions, branch dashboard, source catalogue, private notes | Same offline explorer; [branch planning](../skills/genealogy-branch-planning/SKILL.md) |
| Chronological and geographical research exploration | Explorer chronology and recorded-place views; Portuguese archive skill guides historical jurisdiction. No geocoder or inferred geographic coordinates included. |
| Portable exports and preservation of originals | [Operational guide](OPERATIONS.md): HTML, CSV and GEDCOM subset, canonical JSON, source vault, verified backup and restore |
| Privacy and no hosted automation | [Global instructions](../AGENTS.md), [core rules](../rules/CORE.md), local privacy guard; no repository-hosted workflows |

## Boundaries

The archive skill is an executable-by-agents research procedure, not an automatic archive-specific scraper or a paid AI service. The chosen agent/runtime must provide any necessary browsing, image reading and permitted file tools; inaccessible records require explicit manual consultation. GEDCOM interchange is not lossless; keep canonical JSON and original files. The explorer is an offline snapshot of the canonical dataset and its notes are not automatically integrated. A browser smoke test is optional; local tests cannot establish historical truth. All actual genealogy inputs and exports remain in a separate private location.
