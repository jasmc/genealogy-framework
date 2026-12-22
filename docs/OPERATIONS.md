# Operational guide

All commands refer to an explicit local dataset outside this generic repository. Real data includes original scans, full biographies, correspondence, packets, notes, backups and generated views. Protect that directory, including backups and temporary files.

## Starting and preserving projects

- `init PRIVATE/project.json --title "Research dataset"` creates an empty dataset. Add records, then use `set-root PRIVATE/project.json P...`.
- `import-gedcom INPUT PRIVATE/project.json --root-xref '@I1@'` imports UTF-8 supported records as inherited probable claims and stores exact original bytes. `export-original PRIVATE/project.json ORIGINAL-COPY.ged` retrieves the unchanged original; `export-gedcom` creates a normalized derived version of current records.
- `backup PRIVATE/project.json BACKUP.zip`, `verify-backup BACKUP.zip`, and `restore-backup BACKUP.zip NEW-DIRECTORY` preserve canonical data, referenced vault objects and the original import. The restore destination must not exist. Hashes detect corruption but are not authenticated signatures. Keep backups private.

## Canonical edits

`edit-records DATA CHANGES.json` accepts a JSON array, applied atomically. Each item has collection, op=add/replace and record. New records can have explicit unused IDs or be allocated automatically. When adding related records with cross-references in one batch, use explicit IDs. For replacement, include expected=current record fingerprint obtained with `record-hash DATA COLLECTION ID`. The entire batch is rejected on invalid or stale data.

Example (fictional, no parentage inferred):

```json
[
  {"collection":"people","op":"add","record":{"id":"Pexample","name":"Fictional Person","aliases":[],"biography":""}},
  {"collection":"questions","op":"add","record":{"id":"Qexample","people":["Pexample"],"question":"Identify the hypothetical person's parents","state":"open","next_step":"Examine invented record"}}
]
```

Do not delete or recycle identifiers. `merge-plan DATA RETIRE KEEP --source S... --reason ... --reviewer ... -o PLAN.json` prepares an explicit, revision-pinned identity proposal. `merge-apply DATA PLAN.json` applies only if data still matches and the graph validates. Duplicate/conflicting topology must be reconciled before merging. Prior names, biographies, records and retired IDs survive; inspect all ambiguous custom assertion values before approving. Use `branch-audit` afterwards; `remap-branch DATA QUESTION NEW --old OLD --reason ...` requires explicit reviewed remapping and records history.

## Sources and proof

`ingest-source DATA META.json --original FILE` copies original bytes once into a checksum-addressed vault and creates a source record. The original input remains untouched. Sources with different catalogue identities may share identical bytes; those are not independent supporting evidence. The source metadata is explicit: kind, title, archive, reference, locator, URL (if verified), literal transcription (if reviewed), uncertainty, date and informant where applicable. `audit-originals DATA` reports missing/tampered objects and unreferenced files. Unreferenced data is never automatically deleted. Dossiers reference the shared catalogue.

`evidence-report DATA` lists candidates for duplicate-name review, contradictory evidence, multiple claim values and chronological/parentage warnings. It does not merge identities or resolve conflicts automatically. `common-ancestors DATA P1 P2 --include-probable` shows independent paths and conditionality, not a coefficient of genetic relatedness.

## Parallel researchers and independent review

Create a question with explicit objective, candidate people, branch, alternatives, next step and priority. The coordinator uses `next-questions DATA` to prioritize critical gaps (priority >= 100), branch rotation and older frontier depth.

Prepare a scope JSON with archive, series, inclusive start and end integers and objective. Use standardized archive IDs and compatible units (e.g. scanned image ordinal, not ambiguous page labels). Prior covered intervals are evidence of work, not of absence outside them.

1. `dispatch DATA Q... --owner researcher --scope SCOPE.json -o WORK.json` reserves the interval and returns scoped context, fingerprints and previous coverage. Active overlapping intervals in the same archive/series are rejected.
2. `proposal-template WORK.json -o PROPOSAL.json` creates a blank result envelope. Fill exact actual coverage, method, result, next_step, state, limitations and any proposed record changes. A negative search may have no changes. The researcher cannot modify the canonical record through the packet.
3. `review-proposal WORK.json PROPOSAL.json --reviewer another-researcher --decision accept --reason "Evidence independently reviewed" -o REVIEW.json` records the review. The same reviewer and investigator identifiers are rejected. Revise/reject are not applicable approvals.
4. `apply-proposal DATA WORK.json PROPOSAL.json REVIEW.json` validates the packet, accepted review, current reservation, all observed record fingerprints and the complete proposed transaction. Unrelated other work may proceed, but changed inputs and colliding IDs must be reconciled. The activity is appended with exact next step and outcome.

Review identity is supplied by the operator; it is not cryptographic proof of a real second person or an LLM's independence. Packets and reviews are private. If the packet cannot be saved after a successful reservation, inspect the current question and record a pause/restart rather than silently claiming twice.

An explicit local model adapter is possible: `run-adapter WORK.json -o PROPOSAL.json --acknowledge-private-data EXECUTABLE`. The executable receives the packet on stdin and returns proposal JSON on stdout; the framework uses no shell and enforces a timeout and envelope validation. The adapter may itself transmit data, so use only a trusted implementation and explicitly authorized service. No LLM, credential, API service, automatic web search, or archival request submission is bundled. Review and application remain separate human/authorized-agent steps. To automate their orchestration, `run-cycle DATA Q... --scope SCOPE.json --config CONFIG.json -o NEW-RUN-DIR --acknowledge-private-data` runs an explicitly configured researcher executable, then a separate reviewer executable receiving a review request and returning decision/rationale. The config has researcher and reviewer objects with name and command arrays, plus timeout. Results are saved in a fresh private directory. Add `--apply` only if you explicitly authorize automatic application of accepted review results; the same record guards still apply. The included examples/fictional_adapter.py demonstrates the protocol on fictional records only. A failed or rejected cycle leaves an active reservation for explicit reconciliation. Neither process is sandboxed by this framework; use trusted adapters only. Agent instructions are in agents/ROLES.md.

## Manual archival consults

Prepare metadata with archive, reference, objective, recipient and action. `prepare-manual DATA Q... METADATA.json` registers a prepared consultation, rejecting the same archive/reference/objective already registered in another question. `record-manual DATA Q... M... sent --evidence "Verified actual receipt or sent-message reference"` records an external action only after it happened; the program does not send anything. Later transitions are awaiting_response, received, closed, or cancellation as appropriate. Consults and histories are included in exported research dossiers.

## Outputs and verification

`validate`, `branches`, `export-research`, `export-html`, `export-csv`, `evidence-report` and `audit-originals` provide structural and research outputs. Export-research produces a new folder (one biography per person, derived branch summaries and detailed dossier, source/assertion/questions/manual/diary registers). All derived copies are read-only snapshots, not alternative authoritative stores. Regenerate after accepted changes. HTML embeds the full dataset, including hidden profiles and historical information. Keep it private; browser notes import/export never changes the canonical model.

End-to-end synthetic example: `python -m examples.demo_workflow /tmp/fictional-demo`. Tests: `python -m unittest discover -s tests -v`. The optional offline browser smoke test uses Playwright, with Chromium installed: `python tests/browser_smoke.py`. Optional local checks cover installability, schema validation and tracked paths. No hosted automation is configured. Confirm correctness from sources, not from passing software tests.
