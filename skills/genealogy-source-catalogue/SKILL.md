---
name: genealogy-source-catalogue
description: Register and preserve genealogical evidence, cite record-level archive metadata, detect duplicate artifact bytes and link sources to assertions without conflating copies or interpretations.
---

# Catalogue source before asserting facts

- Allocate or locate a permanent source ID. Check existing catalogue by archive/holder, fonds/series, call number, act, event date, folio/page/image, URL and participants; identify duplicate records or repeated use of the same original. Do not copy the whole catalogue into each branch.
- Record source kind: original, image, transcription, index, catalogue, inherited tree, testimony, or secondary. Record exact locator, date consulted, access restrictions, roles, literal reading, interpretation and limitations; unknown locator stays unknown.
- For permitted original bytes preserve a single checksum-addressed artifact with original filename/provenance; do not alter or crop the canonical original. Link multiple sources to their underlying act if relevant, and distinguish textual annotation from duplicate bytes.
- Determine for each assertion whether this source supports, contradicts or only mentions it. A catalogue listing is not a read act, inherited association not literal mention, derivative copies not independent evidence.
- For testimony preserve informant, date, exact claim/context and privacy restriction.
- Verify stored checksum/availability and references before any authorized consolidation; keep unique metadata and annotations.

See [source template](../../templates/source-record.md), [evidence rules](../../rules/EVIDENCE.md). Optional CLI: `ingest-source`, `audit-originals`, `backup`.
