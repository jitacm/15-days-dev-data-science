# ComplaintLens · source notes

### Consumer Financial Protection Bureau · Consumer Complaint Database

[Source](https://www.consumerfinance.gov/data-research/consumer-complaints/) · [Download request](https://files.consumerfinance.gov/f/documents/CCDB_Export_15_January_2026_through_February_2026.zip)

| Snapshot property | Value |
|---|---|
| Retrieved (UTC) | 2026-12-29 |
| Coverage | 1 January to 28 February 2026 |
| Shape | 25,960 records × 16 columns |
| Raw file | `consumer_complaints.csv` · 9,194,455 bytes |
| Format | ZIP → CSV with quoted narratives |
| SHA-256 | `cacf76f7d8f7b3f655ae6755d98ad1b48f1c3f5a947d5e9d561de6b527a67a75` |

CFPB [narrative archive](https://www.consumerfinance.gov/foia-requests/foia-electronic-reading-room/cfpb-consumer-complaint-database-narratives-archive/), January and February 2026 ZIP. Keep the first record then every 40th record in export order. CSV quoting is serialized again without changing field values.

CFPB permits public use and analysis of published data. No separate license is asserted here. Keep narrative text out of screenshots and reports.

The unit is a complaint record. Blank narratives indicate unavailable text. The explorer hides narratives, postal codes and tags. The structured records remain in the local raw file.

### Data dictionary

| Field | Type | Meaning | Unit | Example | If missing |
| --- | --- | --- | --- | --- | --- |
| Date received | date/time | Receipt day | calendar date | 2026-02-08 | Unknown, excluded from calculation |
| Product | text | Financial product | — | Credit reporting or other personal consumer reports | Unreported or inapplicable |
| Sub-product | text | Product detail | — | Credit reporting | Unreported or inapplicable |
| Issue | text | Issue category | — | Problem with a company's investigation into an existing problem | Unreported or inapplicable |
| Sub-issue | text | Issue detail | — | Problem with personal statement of dispute | Unreported or inapplicable |
| Consumer complaint narrative | text | Public redacted text | — | Withheld for privacy | No public narrative |
| Company public response | text | Company public statement | — | Company has responded to the consumer and the CFPB and chooses not to provide  | Unreported or inapplicable |
| Company | text | Company name | — | CITIBANK, N.A. | Unreported or inapplicable |
| State | text | State or territory | — | NY | Unreported or inapplicable |
| ZIP code | text | Published postal code | — | Withheld for privacy | Unreported or inapplicable |
| Tags | text | Consumer tags | — | Withheld for privacy | Unreported or inapplicable |
| Submitted via | text | Intake channel | — | Web | Unreported or inapplicable |
| Date sent to company | date/time | Dispatch day | calendar date | 2026-02-08 | Unknown, excluded from calculation |
| Company response to consumer | text | Response category | — | Closed with non-monetary relief | Unreported or inapplicable |
| Timely response? | text | Timeliness flag | — | Yes | Unreported or inapplicable |
| Complaint ID | text | Complaint identifier | — | Withheld for privacy | Unreported or inapplicable |

Examples come from the distributed snapshot. Text identifiers retain leading zeros. Empty strings and explicit markers such as `?`, `None` and `null` are treated as missing on a copy. Unknown measurements never imply zero. The dictionary describes analytical types. Raw storage uses strings.

### Interpretation boundaries

Volumes lack customer population denominators. Reports are self-selected and unverified. The archive snapshot and row order affect the sample. Never infer company quality, identify consumers or reconstruct redactions. This analysis offers no financial advice. Avoid personal inference from individual records. Source revisions can change a repeat download.

## Reproduction

From `ComplaintLens/` run `python download_data.py`. With existing data the script checks schema and the saved digest. To repeat the acquisition use an isolated copy without `data/raw/consumer_complaints.csv`. The script downloads to a temporary directory and creates a new file exclusively after successful parsing. It leaves the distributed original untouched. Compare the new `metadata/snapshot.json` with the original for query, UTC retrieval date, shape, bytes and checksum. The dictionary in `metadata/fields.csv` documents the release snapshot. Derived exports belong in `processed/`.

Parse receipt and dispatch dates separately. Count selected records and distinct reported companies. Group by receipt month, product, state, issue and channel. Text counts include repeated occurrences only in supplied narratives. The stop list is wordcloud.STOPWORDS plus would, could, also, get, got, said, one, redacted, xxx, xxxx and cfpb. The tokenizer keeps lowercase ASCII words of three or more letters and excludes runs containing xx.
