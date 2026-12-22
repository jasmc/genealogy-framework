# Genealogy Framework

**A provider-agnostic AI research playbook for building an evidence-based family tree from any starting person.**

The framework's primary purpose is to give AI agents a shared research methodology: rules, reusable skills, specialist roles, workflows and private project templates. Bring your own AI service, agent runner, or ordinary AI conversation. No hosted automation, provider credentials or personal genealogy are included.

## Start here

| Resource | Purpose |
|---|---|
| [AGENTS.md](AGENTS.md) | Mandatory instructions for all research agents |
| [Rules](rules/CORE.md) | Evidence, identity, branches, collaboration and privacy |
| [Agents](agents/README.md) | Nine specialist role prompts |
| [Skills](skills/README.md) | Fourteen reusable, task-specific SKILL.md guides |
| [Portuguese archives](skills/genealogy-portuguese-archives/SKILL.md) | Dedicated guide to Digitarq, regional archives, civil and parish records, and original-document searches |
| [Workflows](workflows/README.md) | Private project initiation, research, coordination, independent review and maintenance |
| [Templates](templates/README.md) | Person profiles, sources, assertions, research coverage, branch dossiers and review decisions |
| [Research Standard](docs/RESEARCH_STANDARD.md) | Full scientific/documentary rationale for the method |
| [Implementation map](docs/IMPLEMENTATION_MAP.md) | Full research-plan coverage and implementation boundaries |
| [Optional toolkit](docs/OPERATIONS.md) | Python data handling, evidence, reconciliation, visualization and recovery |

## How to use this repository with an AI service

1. Give your selected agent/runtime access to this repository as reference material. Use a separate **private** location for every actual genealogy. Do not copy real data into this repository.
2. Instruct the agent to read [AGENTS.md](AGENTS.md) and [rules/CORE.md](rules/CORE.md). Assign the relevant [role prompt](agents/README.md) and [skills](skills/README.md). Load shared rule and template references as needed.
3. For a new genealogy, follow [Initialize a private project](workflows/initialize-project.md); specify your central person, starting documents, authorized data location and scope. Provide only authorized personal data.
4. For further research, use the [research session](workflows/research-session.md) or [parallel branch workflow](workflows/parallel-research.md). Assign an exact question, branch, archive scope and known coverage, then use an independent [critical reviewer](agents/critical-reviewer.md) before integrating consequential claims.
5. Keep research history and the canonical dataset current. Every session ends with evidence, precise coverage, qualitative conclusions, remaining uncertainties and the exact next action.

The role prompts and skills are **provider-neutral Markdown**. Use them as direct agent instructions, or integrate them in your chosen runtime's role/skill mechanism where supported. Do not assume copying the repository automatically installs skills or launches agents. If your provider loads individual SKILL.md folders, keep the full repository available so references to shared rules and templates resolve.

### Example prompts

**Initialize**
> Use AGENTS.md, the coordinator role and genealogy-project-init skill. Establish a private project with the fictional root supplied in my authorized dataset. Derive research units every three generations, preserve sources and record missing evidence. Report the first research queue.

**Research**
> Use the branch-researcher role and archive-search, source-catalogue and evidence-evaluation skills. Investigate only the assigned branch/question and agreed archive interval. Check earlier searches; preserve documentary evidence and identify the next precise record. Return a reviewed-ready proposal, not unaudited tree changes.

**Portuguese archives**
> Use the archival-researcher role, genealogy-portuguese-archives skill and Portuguese archive research workflow. Identify the historical parish, find the relevant register in an official archive, inspect the permitted images, transcribe and cite the act, and report actual coverage and the next interval.

**Review**
> Use the critical-reviewer role independently. Examine the permitted underlying source, challenge alternate identity hypotheses and claim status, and return a claim-level accept/revise/reject decision. Keep uncertain links conditional.

## Method at a glance

- Every genealogy starts from a chosen central person (G0). A new unit begins every three parentage edges (G3, G6, G9, and so on), recursively.
- Every person has a permanent identity and one biography, even if they recur through multiple ancestry paths.
- Catalogue original documents once; distinguish literal content, interpretation, identity and evidence. Assertions carry documented, probable, unresolved or excluded status, with precise citations and rationale.
- Record all actual research, including negative searches and exact restart positions. Rotate among neglected frontiers; prioritize weak recent links that condition extensive ancestry.
- Different investigators can work on nonoverlapping scopes; significant new claims and merges require independent review, reconciliation and validation.
- Never fabricate missing people, unsupported relationships, dates, source links, transcriptions or successful external actions.
- All real genealogies, sources, working notes and generated exports remain private and separate from the framework.

## Optional software

Python 3.10+; core commands use the standard library only. No software installation is necessary to use the rules, agents or skills as instructions. The optional CLI implements the canonical JSON model, guarded record edits, scope coordination, proposal/review, original evidence vault, backups, GEDCOM subset interchange, and offline tree generation.

```sh
python -m genealogy_framework --help
python -m genealogy_framework validate examples/synthetic.json
python -m genealogy_framework branches examples/synthetic.json --include-probable
python -m genealogy_framework export-html examples/synthetic.json --include-probable -o /tmp/genealogy.html
```

**Try both tree layouts:** download the [fictional HTML explorer](examples/explorer.html) and open it locally (GitHub displays HTML source rather than running it). The sample is generated from the entirely fictional dataset; select Circles or Traditional.

Open the HTML locally. It embeds the entire dataset and must remain private if the input is real. It includes concentric/traditional trees, branch navigation, shared ancestral occurrences, gaps, person/source profiles, research questions, chronology, recorded-place browsing and notes import/export.

For the full fictional walkthrough:

```sh
python -m examples.demo_workflow /tmp/genealogy-fictional-demo
```

The example creates a fictional workspace, ingests a document, reserves an interval, dispatches a research packet, independently records a review, applies an accepted proposal, generates dossiers and explorer, then verifies a backup and restoration.

For real projects use the [Operational Guide](docs/OPERATIONS.md). Canonical JSON and source originals are authoritative. GEDCOM interchange is a conservative subset (not lossless for arbitrary inputs or our richer research model); the original input is preserved byte-for-byte. The operator supplies their own AI provider or adapter, as expected. Optional run-cycle orchestration requires explicit configured researcher/reviewer executables and consent to send the scoped packet; application is opt-in. The framework never automatically contacts archives or supplies API keys.

Local checks when desired:

```sh
python -m unittest discover -s tests -v
python tests/privacy_guard.py
```

A separate optional browser smoke test exists for those who choose to install Playwright/Chromium. Passing software checks is not historical proof. There are no repository-hosted automation workflows.

## Privacy and licensing

This repository contains only generic instructions, supporting software, schemas and fictional fixtures. Keep real family data, archive scans, transcripts, research packets, private URLs, API keys, backups and generated personal HTML in a separate private location. Review staged files carefully; ignore patterns are not a security boundary. Historical archive rights and provider transfer permissions apply to your private data.

No software/content license has been selected yet.
