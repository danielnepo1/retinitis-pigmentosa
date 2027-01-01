# C6-EXPOSURE/1: what was seen before, and what stays closed

Written from `manifests/cycle6/exposure_register.json`, which `retina_cycle6.custody.build` derives from the frozen records of
Cycle 5 and of the discovery cycles. any fetch or read of Cycle 6

Reserved tokens are refused on every route. A table of results is read only from a pin listed here.

## Closed in Cycle 6

Nothing in this table was opened, fetched or searched by accession. An alias is refused on every route: a URL, a path, a
cache file name or a query string. Reserved identifiers and aliases: 13. Identifiers that are both
reserved and exposed: 0.

| Identifier | Class | Aliases | Why |
|---|---|---|---|
| C4-G6-v1 reserve cohort | CUSTODIAN_RESERVE | none | The first eligible entry of the custodian's register, which is sealed outside the repository. No cohort is named, so any untreated rd10 against wild type single-cell cohort at P21 that this repository has not yet opened is treated as reserved. |
| GSE281959 | HELD_FOR_OWNER | PRJNA1186154 | Registered in C5-ARTIFACT/1 with pinned table and contrasts. Its header and gene identifiers were read, no value was. Held for the owner's decision because Cycle 3 kept its outcomes closed. |
| E-MTAB-12183 | LEAD_NOT_SCREENED | none | A lead read in search summaries only. Its repository record was not opened and it is not screened. |
| E-MTAB-16122 | LEAD_NOT_SCREENED | none | A lead read in search summaries only. Its repository record was not opened and it is not screened. |
| PRJNA1192307 | LEFT_UNOPENED_FOR_M1_SELECTION | none | Left unopened for the registered selection of protocol M1 (pull request 21). |
| PRJNA294311 | LEFT_UNOPENED_FOR_M1_SELECTION | none | Left unopened for the registered selection of protocol M1 (pull request 21). |
| PRJNA605144 | LEFT_UNOPENED_FOR_M1_SELECTION | none | Left unopened for the registered selection of protocol M1 (pull request 21). |
| PRJNA605145 | LEFT_UNOPENED_FOR_M1_SELECTION | none | Left unopened for the registered selection of protocol M1 (pull request 21). |
| PRJNA639510 | LEFT_UNOPENED_FOR_M1_SELECTION | none | Left unopened for the registered selection of protocol M1 (pull request 21). |
| PRJNA707351 | PRIVATE | none | Raw and processed files are private, shared by the original authors. Earlier cycles recorded a structural inventory and the Mueller report; the P23H protocol of pull request 17 has no execution receipt here. Nothing of this project is fetched or opened in Cycle 6. |
| PRJNA1565336 | RESERVED_PENDING_OWNER_DECISION | GSE355465, SRP758127 | The one project that the Cycle 5 screen by metadata held for the owner. It may serve G6, so it is not opened. |
| C5-STRESS/1 sealed seed | SEALED | none | Only the development seeds of the stress battery are released. The sealed seed is not run. |
| CONE-M1/1 sealed material | SEALED | none | The registered search, the selection and the sealed seed of protocol M1 (pull request 21) are not run. |

## Exposed before Cycle 6

Every analysis of Cycle 6 on these is exploratory (F2), because their results were read before the analysis was planned.

| Identifier | Class | Pinned files | Why |
|---|---|---|---|
| GSE169527 | EXPOSED_EARLIER_NOT_PINNED | 0 | The training input of D01. Not read again in Cycle 6. |
| GSE203481 | EXPOSED_EARLIER_NOT_PINNED | 0 | A preliminary contrast was supplied in Cycle 3. Not read again. |
| GSE334684 | EXPOSED_EARLIER_NOT_PINNED | 0 | The test target of D01. Not read again in Cycle 6. |
| GSE183206 | EXPOSED_MATRIX | 2 | Aggregated filtered single-cell matrix of four mice, opened by D03 and read again by the recorded runs of Cycle 5. A published re-analysis of the same mice adds no animal. |
| GSE156533 | EXPOSED_RESULTS | 1 | Processed whole-retina table read by the recorded run of C5-ARTIFACT/1. |
| GSE161622 | EXPOSED_RESULTS | 10 | 10 per-sample count files of control samples read by the recorded run of C5-SORTED/1. The other samples of the series (treated eyes) were not read and stay unread. |
| GSE168503 | EXPOSED_RESULTS | 9 | 9 per-sample count files of control samples read by the recorded run of C5-SORTED/1. The other samples of the series (treated eyes) were not read and stay unread. |
| GSE200621 | EXPOSED_RESULTS | 1 | Processed whole-retina table read by the recorded run of C5-ARTIFACT/1. |
| GSE238216 | EXPOSED_RESULTS | 1 | Processed whole-retina table read by the recorded run of C5-ARTIFACT/1. |
| GSE3249 | EXPOSED_RESULTS | 1 | Processed whole-retina table read by the recorded run of C5-ARTIFACT/1. |
| GSE94534 | EXPOSED_RESULTS | 1 | Processed whole-retina table read by the recorded run of C5-ARTIFACT/1. |

A pinned file is fetched only through `custody.fetch`, into a folder outside the repository, and is accepted only when its
size and sha256 are the recorded ones. A table without a pin is not available: the guard refuses an unknown URL.

## Tests

`tests/cycle6/test_custody.py` checks the refusals (identifier, alias, lower case, cache path, query string, unknown table,
folder inside the repository, a cached copy with the wrong bytes) without touching the network.
