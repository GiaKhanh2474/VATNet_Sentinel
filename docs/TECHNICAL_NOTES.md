# Guided review implementation and verification

## Scope

VATNet Sentinel 3.0.0 extends the city-scale workflow with seven auditable invoice checks, a plain-language explanation, a competing commercial explanation, a review checklist, an editable request draft, a supervisor view and exports per example. The underlying financial aggregation, community detection, CSV import and Classic exercises remain available. It uses a Python standard-library HTTP server with SQLite, local HTML, JavaScript and a perspective canvas renderer. Classic-specific notes and earlier development timings are in CLASSIC.md and classic_benchmark.json. Control totals for the bundled Metro and separate City and National datasets are in scale_check.json. The earlier acceptance harness, independent evaluator materials and any private labels from the handoff are outside the application. This package makes no claim of independent validation, competition acceptance or production approval.

Run on a trusted, single-user desktop. The server binds only to 127.0.0.1. Requests use a local cookie, matching origin and a per-session token. Mutations also check a revision so stale tabs cannot silently overwrite an analysis. Local files persist in a temporary directory for the active session. Staging, indexing, partitioning, date changes and packet creation require disk space. An unsuccessful candidate database is discarded, leaving the previous completed result in place. Analysis uses background workers with polling. Local actions are serialized per workspace.

Use the app's Clear workspace control or a normal server shutdown for cleanup. Idle sessions expire on later requests. Forced termination may leave temporary files under the system temporary directory. Original files, exported packets and browser downloads require separate retention controls. The app has no institutional authentication, encryption at rest, durable case management, remote access or assessed production controls. Keep it offline for the competition demo. External catalog links are optional and opened only by the user.

## Data and reproducibility

Metro 2026 was generated solely for testing with seed 20261216. There are 20,000 shuffled firm IDs, six sector tags, 200 constructed neighborhoods of 100 companies, nine local buyers and one external buyer per seller. Seller volumes vary from 65 to 235 invoices, with consecutive sellers sharing 300. Dates and prices are generated. Rates of 0%, 5%, 10% and 13% are examples, with no jurisdictional interpretation. The generator marks every 10,007th record VOID, otherwise every 23,497th with a two-cent discrepancy, otherwise every 97,531st with an alternating one-cent discrepancy. These rules test reproducibility and accounting controls. They do not model prevalence, intent or the actual structure of a province. Generation tags and row periods do not enter the grouping or the human review policy.

The SHA-256 manifest in data/city pins source bytes, row counts and control totals. The bundled reader checks the manifest hash, compressed input, registry and resulting totals. The extraction tool verifies the uncompressed CSV. To regenerate in a new folder use `python3 -B tools/generate_city.py regenerated`. Compare raw hashes on the tested interpreter. Compression output may vary by LZMA library. Never replace a shipped dataset in place. The precomputed G079 preview in web/city/preview.json is used only on the landing page. The live analysis reads the source records and rebuilds all results.

## CSV validation

Import uses a raw binary upload to the local server. The local app sets no limit on file size, data records or distinct firms. Free disk space and memory are the practical bounds: staging checks for the file size plus 128 MB, and analysis needs up to about three times the file size in temporary storage. The hosted copy in `api/index.py` accepts files up to 4 MB because of the platform request limit and disables Metro 2026. The constants `MAX_BYTES`, `REGISTRY_BYTES`, `MAX_ROWS` and `MAX_FIRMS` in `src/vatnet/city/ingest.py` restore a cap when set to a number. Integration tests cover the 3,000,000-row Metro and City files and the 5,000,000-row National file. One UTF-8 header, optionally prefixed by a BOM, is required. Use a single delimiter throughout. The reader chooses comma, semicolon, tab or pipe by header frequency. Use simple unquoted header names without embedded delimiters. Header length is limited to 8,192 characters with 1–64 distinct columns of up to 100 characters each. Keep physical lines below 262,144 characters and individual fields below 131,072. Embedded null bytes, malformed input, duplicate invoice IDs and inconsistent field counts stop the job. Aliases in src/vatnet/city/ingest.py support English and selected Vietnamese and Chinese headers. IDs remain case-sensitive ASCII. Verify auto-matches and use manual dropdowns for other labels.

All checks use a single selected currency with two decimal positions, no conversion and no negative credit notes. Use a uniform status and rounding convention. Invalid accounting fields can exclude a row. Blank supporting detail remains unknown. Malformed supporting values are counted and omitted from the affected checks. The first reason is recorded for each excluded row. Rejected records retain the source row number, a valid invoice reference if available and the reason. They stay outside network totals and are displayed at file scope even after a date filter. With no registry the app infers companies from accepted rows. With a registry it keeps isolates and excludes unknown codes. File identity is computed from input hashes, mapping indexes, date style and currency. Since Metro uses the compressed source hash, the same uncompressed data re-imported as CSV has a different dataset identity.

| Reason | Action |
| --- | --- |
| INVALID_ID, INVALID_PARTY | Use stable alphanumeric codes with an optional dot, hyphen or underscore after the first character. |
| SELF_INVOICE, UNKNOWN_PARTY | Check both parties and reconcile against the registry. |
| STATUS_EXCLUDED, OTHER_CURRENCY | Confirm status, currency and file scope before an import. |
| INVALID_DATE, INVALID_AMOUNT, INVALID_RATE | Check the selected date convention, two-decimal amounts and rate format. |
| VAT_MISMATCH | Compare half-up rounded net times the reported rate to reported VAT. |
| GROSS_MISMATCH | Inspect recorded gross less net and VAT. The absolute difference exceeded one cent. |

Integer cents are used in the ledger. A reported rate is stored in basis points. Prefer an explicit percent suffix or the decimal fraction. The app accepts 10%, 10 or 0.1 as ten percent. An unmarked 1 represents one hundred percent. A missing gross or VAT column disables the gross check. A missing rate disables rate reconciliation. Blank mapped amounts are invalid. The CSV has one record per invoice. Do not use line item rows with repeated IDs or silently discard tax, currency or status fields to force acceptance.

## Analysis

- The directed seller-to-buyer network combines all accepted invoices for each pair in an inclusive date range. SQL sums over all accepted rows are reconciled against the complete set of pairs. Invoiced net and gross are distinct from cash received.
- Partitioning uses count-weighted, symmetrized Louvain at resolution 1 with seed 42. For memory control, each seller contributes up to min(16, max(4, floor(320000 / registry size))) highest-count links, with ties resolved by internal buyer index. A further pass adds a link for each still-uncovered buyer. The UI shows projection coverage. Metro uses all 200,000 pairs. For denser imported files the partition is approximate. Input order can affect internal IDs, ties and membership.
- Aggregate values, company totals, review eligibility and packets use all accepted invoices in the window, including edges outside the projection. Internal invoices count once in their group. A cross-group invoice is outbound for one group and inbound for another. Never sum incident totals across groups to obtain network totals.
- The graph drawing has separate limits. Group shows up to 150 selected firms, 36 neighbors and 1,250 edges. City shows up to 220 communities and 1,400 cross-community links. Positions are illustrative. Table and ledger return 25 rows at a time. ID searches in the ledger favor a company when company and invoice codes collide. Use distinct prefixes.
- The review queue orders groups by the first matching check in the order below, then by total signals, incident invoice count and group ID. This order helps navigation. No scores or crime probabilities are calculated. A signal is assigned to the group of the first seller. Rounding also appears in the buyer group for a cross-boundary invoice. Totals for a check count each event once.
- The guided demo in `data/walkthrough` contains 24 companies, 52 invoices and 8 signals across 7 groups. It includes an unflagged control with three different quantities on the same lot. The loader checks both file hashes. All examples are computed from input fields. The rule engine receives no private labels or generation keys.
- The seven controls in `src/vatnet/city/patterns.py` use the current inclusive date range. The engine groups usable rows by lot, item and positive quantity in date and source order. Each such set is a batch for this analysis. Its physical identity requires independent verification.

| Control | Unit and trigger | Important boundary |
| --- | --- | --- |
| Lot returns | The whole batch forms one 3–12-seller loop on strictly increasing dates within 30 days. | Distinct issuers. An open path is insufficient. |
| Repeat bills | The first pair in the same batch with matching seller, buyer and net within 30 days. | A matched batch is removed from the loop and intermediary checks. |
| Price gaps | Absolute billed net difference at least 25% of quantity times the contract unit net. | Positive base only. Zero or missing unit price gives no comparison. |
| Intermediaries | For the same endpoints, at least three intermediaries each appear in at least three batches, with first appearances spanning at least 30 days. | First two records per batch, 1–7 days apart. The trace displays earliest, middle and latest qualifying routes. A batch may also complete a loop. |
| New sellers | A seller with 20 or more accepted invoices to at least three buyers during days 1–60 including the registration date. | The window can truncate the period. Examples show the first three and last records. |
| Receipt gaps | Acknowledged units at most 50% of the positive quantity billed. | Explicit zero counts. A blank is unavailable. |
| Rounding | Absolute reported gross minus net and VAT equals one cent. | Larger differences are excluded from all checks. |

The guide reports usable input counts for each check. Missing or unusable values reduce coverage. A batch of more than 64 rows is skipped for the three lot checks. The intermediary index tracks at most 150,000 distinct routes, with a partial-results indicator. Up to 5,000 examples are retained per check plus the first for any remaining group and check. Full counts and saved examples can therefore differ. Exact search and the related-signal badge use retained source examples. The ledger remains the complete view for individual invoices.

The five optional fields are `item_code`, `quantity`, `contract_unit_net`, `acknowledged_units` and `lot_ref`. Quantities use whole units through 1,000,000. The optional registry reads `registered_on` as YYYY-MM-DD. Premises and area codes are contextual attributes. Neither is a standalone trigger. Use the same identifier system throughout. The thresholds are test design choices. The background links in Evidence library supply general reading only.

## Human review and evidence boundaries

- An English multinomial naive Bayes classifier using the embedded examples and Laplace smoothing routes questions to calculation, alternative explanation, peer comparison, removal, evidence request or withheld legal response. Templates use the selected signal and cite the corresponding invoices. The peer comparison uses the first displayed source row. Up to three in-window peers at the same reported rate or with a shared missing rate are ranked by absolute net difference in currency units divided by 10,000 plus absolute day gap divided by 30. Invoice ID breaks ties. Setting a signal aside subtracts a single signal from the group count while holding membership fixed. It leaves all original invoices unchanged. No external model or API is used.
- The reference register contains 32 reading leads. The approved passage index remains empty. No legal assertion is generated from these entries. Invoice data cannot establish settlement, ownership, delivery, intent or securities conduct.
- Each group and example combination allows six English questions of up to 220 characters before the first saved decision and up to 64 decision versions. Use a descriptive English rationale under 4,096 characters without contact details, long digit strings, markup or accusations. IDs are already attached to the record. A closed review tied to the current snapshot enables export. Revisions replace the current packet. JSON includes events for the current window through the start of packaging, which can include other groups visited during the same analysis. The HTML report explains the selected example. `lineage.csv` covers every incident invoice. `trace.csv` preserves displayed evidence even across a group boundary. Checksums detect inconsistency without authenticating the author. Modified source databases are outside the trust boundary.

- Each example keeps three outcomes, a recommended next step and its own decision history. The draft request is local and transient. The next action prioritizes the first unchecked step, then conflicts, missing evidence and reconciliation in that order. A closed example can have unresolved checks. Changing an outcome invalidates the current export until the reviewer saves a new closed decision. Exported archives on disk are outside the session.
- See `src/vatnet/city/briefing.py` for each alternative explanation and the evidence required to distinguish it from the hypothesized pattern. The server validates source rows before exporting. No data, draft or decision is sent to a third party by the application.

## Verification commands

Run in the root of the extracted folder. On Windows replace python3 with py -3 for Python commands. The optional JavaScript tests use Node and expect a single Python executable name as the final argument, such as python on Windows.

```text
python3 -B tools/verify_package.py
python3 -B -m unittest discover -s tests -q
python3 -B tools/test_scale.py
python3 -B tools/check_packet.py path/to/review.zip
node tests/interface.cjs python3
node tests/city_interface.cjs python3
node tests/guide_flow.cjs python3
```

The full integration script starts its own temporary instance on loopback, builds Metro, checks a firm, ledger and queue, runs a peer comparison, records two test decisions, exports and verifies a packet, filters March, extracts and uploads 264,897,119 CSV bytes with the register, compares every summary field, imports two examples and clears the session. Job times measure local worker execution. CSV staging and decompression are separate. No timing is an SLA. The tests cover backend behavior and simulated DOM and canvas operations under Linux. Native Windows launch, real-browser layout, independent held-out evaluation and deployment under concurrent institutional workloads have not been assessed.



## Optional external dataset checks

Use the original extracted pairs from VATNet_City_20000_3000000.zip and VATNet_National_50000_5000000.zip. Keep each pair in its own folder. Replace the example paths below. These files are separate from the application ZIP.

```text
python3 -B tools/test_scenarios.py city "/path/to/city"
python3 -B tools/test_scenarios.py national "/path/to/national"
```

The local smoke test checks the supplied hashes, uploads the pair over loopback, verifies control and coverage totals, opens each type of signal, follows a source trail, exercises the checklist and peer comparison, verifies an exported review and rebuilds the first quarter of 2026. The script then clears its temporary session. These checks demonstrate reproducibility on synthetic data. They do not measure recall, precision or prevalence.
