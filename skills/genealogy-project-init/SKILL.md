---
name: genealogy-project-init
description: Initialize or migrate a private evidence-first genealogy project, selecting a root person, safeguarding original files and establishing canonical identities, sources and branch structure.
---

# Initialize or migrate a genealogy project

1. Ask for the central person, starting material, private destination, geographic/temporal scope and authorized provider. Do not copy real data into the framework repo.
2. Inventory received files read-only. Distinguish original evidence, prior tree, transcriptions, biographies, notes, reports, indexes and exports. Preserve pristine original bytes/checksums; record provenance and known access restrictions.
3. Choose one canonical dataset; if starting from GEDCOM import conservatively and preserve original bytes. Existing trees provide inherited claims, not documentary proof. Review ID mappings; preserve historical aliases. Unknown persons remain gaps.
4. Create shared registers for identities, events, assertions, sources, research questions, manual consults and activity. Map available evidence with precise references; mark unsupported links unresolved/probable.
5. Select G0 and derive branch units every three generations; formulate gaps and research questions. Review collateral scope.
6. Validate structures, verify restore/backup, record unresolved migration issues and regenerate private outputs. Reconcile with existing current revision before replacing anything.

Read [initialize workflow](../../workflows/initialize-project.md), [branch rules](../../rules/BRANCHES.md), [data model](../../docs/DATA_MODEL.md). Optional CLI: `init`, `import-gedcom`, `set-root`, `validate`, `branches`, `backup`. Never describe normalized GEDCOM as a lossless export of all research data.
