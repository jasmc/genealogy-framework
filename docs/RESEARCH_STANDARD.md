# Genealogical research standard

Normative reusable rules are in [rules/CORE.md](../rules/CORE.md), with [branch rules](../rules/BRANCHES.md), [evidence rules](../rules/EVIDENCE.md) and [operations rules](../rules/OPERATIONS.md). Use the [agent roles](../agents/README.md), [skills](../skills/README.md) and [workflows](../workflows/README.md) with your own AI provider; software is optional.

## Scope and definitions

A genealogy is an evidence-backed graph, not merely a rendering. The central person can change, while stable identities and sources do not. Distinguish an individual, a relationship assertion, an event, a documentary artifact, a source citation and an ancestral occurrence. Research units organize work; they do not prove a relationship.

## Branch policy

Count parentage edges from the central person (generation 0). The default interval is three, so the first research units start at generation 3, then 6, 9, 12 and beyond. Binary ancestral slots have a theoretical capacity of 2^g, not a count of discovered people. A shared ancestor can occupy multiple positions. Group a person occurring in the same parent research unit once, but preserve all paths; separate parent research units can refer to that one person. For an incomplete path, record the missing parent and specific evidence gap. Do not generate imaginary ancestors or empty branch folders. The data engine derives branch membership automatically from the graph. The default traverses documented biological parentage; adoptive and other relationships are retained separately. More than two recorded parent candidates require manual conflict review.

## Evidence and identities

- Keep IDs immutable and never reuse retired IDs. Retain aliases and explicit historical ID mappings when resolving a duplicate. Different names need not mean different identities; identical names never establish identity.
- Preserve literal dates and original names; distinguish birth/baptism and event/registration/annotation dates. Record approximate dates as such. Avoid imputing values.
- Evaluate records according to the particular claim: provenance, informant, temporal proximity, transcription quality, independence, identity linkage and contradiction. A digital image of an original is different from an index. Several references derived from the same underlying act are not independent.
- Document occupation, location and other biographical details via evidence-linked assertions. An inherited tree association does not establish literal mention in a record.
- Each claim has a status and rationale: **documented** (adequately supported after identity evaluation), **probable** (supported but alternatives remain), **unresolved** (insufficient evidence), **excluded** (contradicted by recorded evidence). These are qualitative; do not invent numerical probabilities.
- Record supporting, contradictory and contextual citations separately. Keep primary-source image bytes unchanged and cite precise archive, jurisdiction, collection, reference, date, folio/page/image, URL and local reference where known. Hash originals to detect binary duplicates, but don't equate equal bytes with independent evidence or semantic identity.
- A family testimony must identify the informant and circumstances, with appropriate privacy controls.

## Research protocol

1. Form a focused research question and specify competing hypotheses and the discriminating record.
2. Read current revision, existing research questions, person profiles, previous coverage, assignments and relevant branch notes.
3. Reserve a scope: archive, record set, exact interval/folio and objective. Coordinate with others to avoid overlap. The optional software checks overlapping structured intervals within standardized archive/series IDs and identical scope text; semantic overlap still requires human/agent review.
4. Search the relevant civil/parochial records first where appropriate, then collateral relatives, probate/notarial, census, migration, property, newspapers and other records appropriate to the jurisdiction. Do not presume all places use the same record system.
5. Catalogue the source, retain the original where permitted, transcribe and document uncertainty. Distinguish a located catalogue from a read record.
6. Evaluate alternatives. A negative result means only that the specified interval was searched with the stated method and quality; distinguish illegible, unavailable, partial and genuinely not found.
7. Update canonical assertions, related biographies, citations and research questions. Only supported conclusions affect documented graph paths. Log no-result investigations too.
8. Validate, regenerate outputs and review both confirmed and conditional paths. Record exact next action, revision and current assignment status.
9. Maintain independent review for major identity merges, disputed filiation, cycles and conflicts. The critical reviewer should not simply restate the initial investigator's conclusion.

Prioritize frontier ancestors and rotate between eligible branches. Do not neglect weak recent-generation links which condition many older paths. Assign manual requests only when needed; never mark as sent without real authorized transmission. A research task can end even while its wider question remains open.

## Collaboration and provenance

Keep one canonical dataset; never replace newer contributions without comparing revisions. The CLI's lock and hash guards protect cooperative modifications on one filesystem. Use Git branches and reviewed merges, or a more capable transactional store, for distributed collaboration. Preserve evidence and unresolved conflicts. A corrected dossier supersedes its earlier version without losing unique information. Log history instead of making many redundant files.

## Privacy and publication

Store real family data away from the framework repository. Review living-person information and archival restrictions before any export or sharing. Offline HTML is a complete private snapshot, not anonymized by collapsing a branch. Keep source originals and private backups in a controlled location; do not expose them via public links.

## Coverage and collateral strategy

At each frontier, trace parents as far as the documentary chain supports; test siblings, half-siblings, parents' siblings and relevant collateral relatives when they distinguish identities, establish context or resolve hypotheses. Record all children of the relevant couple, including infant deaths, then stop descendant expansion unless a clear evidentiary question warrants further work. Preserve known relationship types and aliases. For every question record the exact next test and scope, and for every consultation specify whether located, read, partially read, inaccessible or not located in the covered interval. A task may be completed while the wider branch remains open.

The portable workflow enforces structured interval reservations, record fingerprints, add/replace batches and independent proposal review. It separates manual prepared requests from actual external requests, and preserves original artifacts under content-addressed storage with a shared source catalogue and verified backups. These controls support (but do not replace) historical evaluation and privacy review.
