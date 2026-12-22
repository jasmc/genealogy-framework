# Data model v1

The canonical JSON uses UTF-8. All records have unique, stable string IDs, globally unique across collections. The example is deliberately small and synthetic. The structural JSON schema is supplemental to Python referential checks.

| Collection | Required fields beyond ID | Meaning |
|---|---|---|
| people | name | identity; aliases, biography, external IDs optional |
| relationships | from, to, kind, assertion | for parent, from=child, to=parent, parentage required; partner is symmetric |
| events | person, kind, assertion | date/place/detail literal strings |
| sources | title, kind | archive/collection/call number/locator, URL, local path, SHA-256, notes optional |
| assertions | subject, predicate, value, status, reason, evidence | an independently reviewable claim |
| questions | question, state, next_step | people, branch, owner, scope, alternatives, priority optional |
| activities | question, date, coverage, method, result, next_step | scope, owner and source references may be recorded |

An evidence item is {source, role, locator?}; role is supports, contradicts or mentions. An event or relationship links to an assertion whose subject is the record's ID, whose predicate matches its kind, and whose relationship value equals the target ID. Documented/probable claims require supporting evidence; excluded claims require contradiction. The assertion status controls the graph.

A person name and biography can contain supplied summaries; attach assertions with the person ID as subject for evidence-level claims. Preserve alternatives as distinct assertion records with explicit reasons. This release does not automatically adjudicate all conflicting alternatives or identify duplicate people — don't merge on names.

## Branch outputs

Every occurrence uses a path of relationship IDs from the root, not just a person ID. The research unit ID is the chain of branch-head person IDs beginning at the central person. It is stable within that root/path hierarchy and merges equal heads under the same parent unit. If a parent unit changes, recompute membership and reconcile research references rather than treating an old branch ID as current. A gap does not create a profile. Root changes affect derived units, not canonical IDs.

Default traversal accepts documented biological links. Opt-in probable edges mark descendants of that uncertain edge as provisional throughout the path; unresolved/excluded links do not appear in confirmed/probable graphs. Non-biological parentage is visible in profiles, not in the default biological ancestry. Multiple eligible parents can produce more than two occurrences; the theoretical binary position count is a reference, not a constraint. For deep or highly collapsed pedigrees, limit occurrence counts and export depth explicitly.

## Interchange boundary

GEDCOM is valuable as an exchange format but does not encode the entire research methodology. The adapter parses supported INDI, FAM and SOUR records, common individual and selected family event tags, explicit adoptive links and basic aliases. Family events carry participant IDs. It retains source references as mentions and treats every imported relationship or event as probable because original verification has not occurred. Ordinary family child links lacking PEDI are assumed biological, subject to review. A root must be selected explicitly. The original bytes are copied alongside the canonical JSON, with a recorded checksum. export-original retrieves those exact imported bytes rather than the modified tree.

Export reconstructs a subset of GEDCOM 5.5.1-style records and adds private extension tags for framework IDs/status; recipient support may vary. It cannot represent the complete research model, precise original tree structure, unsupported/custom tags, all events, or all non-biological links. Names and date strings retain their literal text where practical; exact raw formatting is retained only in the preserved input. Do not use GEDCOM export as a canonical backup or expect a lossless round trip. JSON is authoritative.

## Security and integrity

The viewer escapes embedded JSON and renders data as text. External source links are restricted to HTTP(S) and only navigated upon a click. It embeds all input records, even those not shown in the current tree. No encryption or access control is provided. All private datasets and exports must be handled outside this repository.

The validator detects duplicates, missing references, assertion/source mismatches, directed ancestry cycles and several chronology anomalies on exact documented ISO dates. It does not certify identity, read evidence, establish independence or prove historical conclusions.

## v0.2 extensions

Optional canonical fields include retired_ids, identity_aliases, identity_history, branch_history and revision_history. Managed originals have SHA-256, byte length and an object name, stored in the dataset-specific vault outside the framework. Cooperating CLI writes preserve previous activity records and append revision deltas for changed records. This is not a tamper-proof ledger: private version control and verified backups remain essential. A reviewed identity merge keeps the retired profile and original retained profile in its history and refuses topology conflicts rather than silently collapsing duplicate relationships.

Questions may have structured_scope with archive, series, inclusive start/end integers and objective. Activity records retain actual coverage, branch, owner, proposal hash and review information when appropriate. Manual consultation entries record preparation and user-confirmed later transitions; the software never sends requests. Family event participants preserve shared event identity.

The optional JSON schema provides a supplementary type contract. Run the Python validator for referential and graph checks; no validation certifies the documentary claim.
