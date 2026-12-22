# Genealogy Framework — global agent instructions

This is an instructional, provider-agnostic repository for genealogical AI research. The operator supplies an AI provider and explicitly authorizes tools and private data access. The Python toolkit is optional; the methodology is mandatory.

## Load and route

Always read [rules/CORE.md](rules/CORE.md), [rules/BRANCHES.md](rules/BRANCHES.md), [rules/EVIDENCE.md](rules/EVIDENCE.md) and [rules/OPERATIONS.md](rules/OPERATIONS.md). These are the normative shared rules; [docs/RESEARCH_STANDARD.md](docs/RESEARCH_STANDARD.md) explains them in detail. Select a role from [agents/README.md](agents/README.md) and only the task-relevant skills from [skills/README.md](skills/README.md). Follow the applicable [research workflow](workflows/README.md) and copy [templates](templates/README.md) to the authorized private project. Roles are portable prompts, not automatically installed agents. Never infer provider/tool availability or permission from the repository alone.

For research involving Portugal or Portuguese historical records, load [genealogy-portuguese-archives](skills/genealogy-portuguese-archives/SKILL.md) and follow [Portuguese archive research](workflows/portuguese-archive-research.md). Treat the repository directory as guidance, not proof of available tools or permission.

## Mandatory agent protocol

This repository is generic software; never place a real genealogy, archive scans, actual personal identifiers, contact details, private URLs or credentials in it. Use fictional examples only. Work on real datasets outside this repository, with explicit authorization and location.

Before changing a project:
1. Read the current dataset, revision, relevant branch paths, questions, sources and previous activities.
2. Identify precisely the question, evidence gap, scope, archive, book and interval. Check active assignment and previous coverage. Claim the free question; split overlapping scopes only after coordination.
3. Preserve originals once. Catalogue source metadata before making assertions. Distinguish the original record, reproduction, transcription, index, inherited tree and testimony. Cite the exact locator and literal content relevant to a claim.
4. Evaluate support, contradictions, alternatives and limitations. Never fabricate a person, document, link, transcription or certainty. Never claim an external request was sent unless actually sent with authorization.
5. Add or correct facts only when justified; keep competing hypotheses and excluded candidates. A plausible link stays probable or unresolved; inherited claims are not automatically documented.
6. Retain permanent identities, aliases, and all occurrence paths; never merge homonyms solely by name. One biography and one source catalogue entry per entity.
7. Reconcile concurrent changes. Keep originals and unique research. Use a single canonical current dataset, guarded writes, and documented history rather than parallel final copies.
8. Validate, regenerate affected branch indices and outputs, log scope including negative findings and exact restart point, and release or update assignment.
9. Report evidence, changes, uncertainties, validation results and pending actions. Do not equate passing tests with historical truth.

Branch rule: generation zero is the selected root. Every three parent-child edges (configurable) identify a new branch. Same ancestor within the same parent research unit shares its dossier; preserve every path, and use the same person ID everywhere. Missing positions are gaps, not people. A probable path remains conditional.

See docs/RESEARCH_STANDARD.md, docs/DATA_MODEL.md and agents/ROLES.md.

For executable coordination, use docs/OPERATIONS.md: dispatch a scope, produce a proposal, obtain an independent review, apply the accepted result transactionally, verify originals/derived outputs and record the next step. Do not edit historical activities or retired identifiers. Keep source originals in the private vault; use backup/restore and never commit generated data. The optional local adapter is operator-selected and may receive sensitive records; no network or data-sharing consent is implied by a research packet. Manual request preparation is not proof of sending.
