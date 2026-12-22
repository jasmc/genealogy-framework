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

## Current scope (v0.1)

This is a functioning foundation, not a finished professional genealogy application. The GEDCOM adapter supports a limited normalized subset and preserves the original import separately; it is **not lossless round-trip interchange**, nor is it a conformance claim. Parentage defaults to biological for ordinary imported family records when no explicit type is specified, and remains probable pending review. GEDCOM export excludes unconfirmed links unless explicitly enabled, excludes non-biological parent links, and does not carry every assertion, activity, custom tag or rich family event. Canonical JSON is authoritative. The supplied validator verifies structure and some date contradictions, not genealogical proof. AI roles are operational instructions, not automatically running agents. No external archive connector is bundled. Offline viewer notes are session-only and manually exportable. Consult the roadmap before using for complex projects.

## Privacy

Do not commit data, original scans, transcripts, credentials, personal notes or generated real-family HTML here. Keep authentic datasets in a distinct private directory or repository with appropriate access controls. The included ignore rules help prevent mistakes but are not a security boundary. Review staged files before every commit.
