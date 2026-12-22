---
name: genealogy-visualization
description: Generate and validate private concentric ancestry views, traditional family trees, person profiles, shared ancestors, branch gaps, research dashboards and portable exports from a canonical genealogy.
---

# Render evidence-aware genealogy

1. Confirm canonical dataset version, central/root person, intended parentage traversal, branch interval/depth, and whether probable paths should be visible. No invented ancestors or unmarked uncertainty.
2. Derive occurrences and gaps from the graph; person identity is stable across paths/views. Distinguish unique individuals from positions and show conditional ancestry explicitly.
3. Create traditional and concentric views with profile selection, branch expansion/collapse, depth, zoom, search and recentering; display name, aliases, events, family, source citations, biography, questions and notes. Maintain profile coherency across displays and separate records from derived renderings.
4. Offer shared ancestor and gap views, research questions, source register, literal event chronology and recorded-place groupings, and exportable HTML/CSV or relevant interchange format. Separate approximate dates and unresolved place identifications; never invent map coordinates. Browser notes remain private working notes, not canonical unless reviewed.
5. Test representative documented/provisional paths, repeated ancestor, missing parent, source link/profile and deep expansion. Regenerate on data or biography/source changes, verify the saved output and report untested behavior.
6. Keep output private, especially HTML that embeds hidden personal data and history. Never upload real exports to the generic repository.

Reference [branch rules](../../rules/BRANCHES.md), [operations guide](../../docs/OPERATIONS.md). Optional CLI: `export-html`, `export-csv`, `common-ancestors`, `export-research`.
