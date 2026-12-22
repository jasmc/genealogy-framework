# Genealogy Framework

A local-first, evidence-first toolkit for researching ancestry from any starting person. The software is generic; **this repository contains no real family dataset**. The example is wholly fictional.

## Quick start

Python 3.10+; core commands use the standard library only. Run from the repository root:

```sh
python -m genealogy_framework --help
python -m genealogy_framework validate examples/synthetic.json
python -m genealogy_framework branches examples/synthetic.json --include-probable
python -m genealogy_framework export-html examples/synthetic.json --include-probable -o /tmp/genealogy.html
```

Open the generated HTML locally. It offers concentric and traditional trees, branch navigation, expandable ancestry, person/event/source details, search, shared-ancestor paths, research questions and downloadable session notes. The HTML embeds the data, so keep real exports private. No server, tracking or network requests are needed; optional external source links open when clicked.

Optionally install in an isolated environment with `pip install -e .`; then use the `genealogy` command.

## Start your own project (outside this repository)

```sh
python -m genealogy_framework init ../my-private-family/project.json --title "My genealogy"
# Or import an existing tree (choose the root explicitly):
python -m genealogy_framework import-gedcom /path/to/your/tree.ged ../my-private-family/imported.json --root-xref '@I1@'
python -m genealogy_framework validate ../my-private-family/imported.json
python -m genealogy_framework export-html ../my-private-family/imported.json --include-probable -o ../my-private-family/explorer.html
```

A new blank dataset has no root; add records following the [data model](docs/DATA_MODEL.md), then run `set-root DATA PERSON_ID`. Never use the example as a real family's database.

## What makes the method different?

- Every person has a permanent identity and one biography; every ancestral *occurrence* retains its distinct path.
- Each great-grandparent starts a research unit, recursively every three generations (configurable).
- Documented relationships are the default ancestry graph. Probable links can be explicitly included and remain labelled provisional through all dependent paths.
- Sources support, contradict or merely mention individual assertions. Unresolved or excluded candidates never become established ancestors.
- Open questions, scope reservations, negative research results and exact restart points are recorded separately from facts.
- A single canonical structured JSON dataset is used; GEDCOM and visualizations are derived interchange formats.
- Every real project is private, separate from the framework source code.

## Commands

| Command | Purpose |
|---|---|
| `init DATA` | Scaffold an empty canonical dataset |
| `import-gedcom INPUT DATA` | Import supported records conservatively and preserve original bytes |
| `set-root DATA PERSON` | Choose any recorded person as the center |
| `validate DATA` | Structural checks and conservative chronology warnings |
| `branches DATA` | Generate occurrence-aware ancestry, gaps and research units |
| `export-html DATA -o FILE` | Offline interactive viewer |
| `export-csv DATA -o FILE` | Ancestral occurrences and paths |
| `export-research DATA -o DIRECTORY` | Generate shared biographies, branch summaries and dossiers, source and claim registers |
| `next-questions DATA` | Recommend open investigations by priority, branch rotation and depth |
| `export-gedcom DATA -o FILE` | Normalized GEDCOM subset |
| `claim DATA QUESTION --owner NAME --scope SCOPE` | Assign a research question |
| `log DATA QUESTION --owner NAME --coverage RANGE --method METHOD --result RESULT --next-step STEP --state STATE` | Record completed work and next step |

Graph commands accept `--root`, `--interval`, `--depth`, `--include-probable`, and `--limit`. The occurrence limit is an explicit resource guard, not a methodological depth ceiling. Always narrow large pedigrees before exporting them.

## Method and contribution

- [Research standard](docs/RESEARCH_STANDARD.md)
- [Data model and implementation boundaries](docs/DATA_MODEL.md)
- [Agent operating instructions](AGENTS.md)
- [AI roles](agents/ROLES.md)
- [Roadmap](docs/ROADMAP.md)
- [JSON schema](schemas/project.schema.json)

Run regression tests:

```sh
python -m unittest discover -s tests -v
```

## Current scope (v0.2)

The core generalized local-first workflow is implemented. GEDCOM interchange is a conservative subset, now supporting common individual/family events, explicit adoptive parentage, and framework person IDs. The original imported file is retained byte-for-byte; canonical JSON plus original files is the lossless project backup. Normalized GEDCOM export is **not** a lossless representation of arbitrary GEDCOM or the full research model (unsupported tags, some relationships and metadata remain in the canonical dataset or original). Imported claims remain probable until documentary review. No formal full GEDCOM conformance claim is made.

The validator checks structure, consistency and provenance fields, not historical truth. Scope detection compares standardized archive/series IDs and inclusive numeric intervals; variant identifiers need reconciliation. Agent dispatch/review is executable and adapter-ready, but no external provider or autonomous archive crawler is included. Reviewer identity is operator-supplied, not cryptographic authentication. Private browser notes can be imported/exported but do not modify genealogy. See the roadmap for remaining production-grade interoperability, performance and platform-specific integration.

## Privacy

Do not commit data, original scans, transcripts, credentials, personal notes or generated real-family HTML here. Keep authentic datasets in a distinct private directory or repository with appropriate access controls. The included ignore rules help prevent mistakes but are not a security boundary. Review staged files before every commit.

## Complete research workflow (v0.2)

```sh
python -m examples.demo_workflow /tmp/genealogy-fictional-demo
```

This creates a **fictional** private workspace, ingests a document, reserves an interval, creates a research packet and proposal, independently reviews the proposal, updates the canonical data, generates dossiers and an HTML explorer, and verifies a complete backup and restoration.

For real projects, read [Operational guide](docs/OPERATIONS.md) before importing. New commands cover:

- guarded record batches and revision fingerprints;
- source ingestion, integrity checks, original GEDCOM recovery, verified backup and restore;
- branch-reconciliation reports, explicit reviewed identity merges, evidence and common-ancestor reports;
- structured interval reservations, previous coverage, manual consultation records;
- model-agnostic scoped work packets, proposals, independent review, stale-record rejection and explicitly invoked local adapters.

A work packet may contain personal data; do not transmit it without authorization. The framework does not automatically invoke an LLM, contact an archive, or send private data. An optional adapter is selected and explicitly acknowledged by the operator. Run-cycle orchestrates distinct researcher and reviewer roles using configured local executables, with application opt-in.

The optional browser smoke test is run in CI with a Chromium installation; local Python tests and JavaScript syntax validation do not replace browser visual/accessibility testing.
