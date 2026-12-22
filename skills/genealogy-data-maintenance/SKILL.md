---
name: genealogy-data-maintenance
description: Maintain canonical genealogy files, reconcile concurrent proposals, preserve original data and history, verify source deduplication, backups, identities, graph validity, and regenerate private derived outputs.
---

# Safeguard and reconcile data

- Identify latest canonical revision, expected record fingerprints, permitted private destination and existing backup. Stop rather than overwrite newer changes. Validate accepted input against available source/review records.
- Stage unique record additions or revisions atomically, retaining stable IDs and immutable activities; reject duplicate IDs, collisions, missing source references, mismatches and invalid relationship cycles. For merges use reviewed plans and historical aliases.
- Check chronological contradictions and reciprocal relationships without overstating historical validity. Recompute all occurrence paths/branch boundaries and explicit assignment remaps.
- Before deduplication inspect content, role, hashes, active references and destination. Preserve original bytes and unique material from historical editions; consolidate semantically with provenance, repair links, verify backup/restore and only retire authorized redundancy. Never assume equal names or file titles mean equality.
- Regenerate relevant source/biography/question/dossier/HTML/CSV outputs from current data, keeping a single canonical copy. Reopen, verify checksums, identifiers, sources and derived links.
- Record changed IDs, review, exact validation results, pending conflicts, task state/diary and restart point. Report any save or access failure; never claim an unverified upload.

Read [operations rules](../../rules/OPERATIONS.md), [maintenance workflow](../../workflows/maintenance.md). Optional CLI: `edit-records`, `validate`, `audit-originals`, `backup`, `verify-backup`, `restore-backup`, `export-research`.
