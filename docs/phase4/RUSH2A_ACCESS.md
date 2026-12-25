# RUSH2A: Access audit and acquisition plan

**ACCESS BLOCKED.** No individual dataset was received, no form completed/signed, no agreement accepted and no message sent. The site describes the dataset as public. Access requires an application and agreements. There is no open license. Axis 2 N4 (3/2/2/3/3); documentary audit and preparation do not raise clinical evidence.

Full local reading: README.md; hypotheses/README.md and questions.tsv; cell-regeneration/README.md; docs/analysis.md, mechanisms.md, method.md, summary.html. There was no AGENTS.md. History preserved. There was already a distinction between structure, function and cure and indication of individual analysis pending. Nothing here reinterprets simulations like clinical data.

Exact URLs of articles, metadata, licenses and hashes are in the [source catalog](../../manifests/phase4/clinical_sources.csv).

## Official sources and verified rules

- [JAEB Page](https://public.jaeb.org/ffb/view/RUSH2A): completes form RUSH2A 48M and send To RCC@jaeb.org, Cc FFB@jaeb.org; no raw dataset link has been made available on the page read.
- [Form](https://s3.amazonaws.com/publicfiles.jaeb.org/FFBRUSH2448MSecondaryResearchRequestForm.docx): baseline up to 4 years, minimum necessary, purpose and publication, external sharing, ability to sign, affiliation; attestation DTPA/GDPR/LGPD. Undeclared version/date in the extracted body. No box was marked.
- [Governance 7](https://s3.amazonaws.com/publicfiles.jaeb.org/GovDoc7.pdf): cover v7.0 of April 11, 2022 and footer “11-5-25 — NEW LOGO”, record both without presuming scientific update. §5.1.3.2, pp. 20-21, requires request, confidentiality/transfer/processing agreements, GDPR and possible additional terms. Institutional independence is neither explicitly accepted nor prohibited: confirm whether independent researcher can hire and obtain appropriate ethical determination, or whether institution/partner is required. Not asserting eligibility.

Publication: §5.1.3.2 requires disclaimer below and explain that authors do not represent the consortium. Prior revision rules 30 days in §5.1.3.3.4 treat data **before** public release; do not automatically apply to the public announced package. Ask for which contractual rules for review, recognition, coauthorship, publication of aggregates/code and redistribution apply. §4.1 deals with manuscripts of the consortium and does not demonstrate that this project is approved collaboration.

Visually conferred attribution text in p. 21 (pdftotext omitted parts): “The source of the data is the Foundation Fighting Blindness Consortium, but the analyses, content and conclusions presented herein are solely the responsibility of the authors and may not reflect the views of the Foundation Fighting Blindness.” It is not a statement of data use at this stage.

Ethics: the articles report approvals/consent of the original study, which do not equal the authorization of this project. Before receiving data, obtain ethical determination institutional or competent authority according to jurisdiction and secondary use, legal/processing basis, signatory and conditions of the custodian. Do not declare dispensation, approval or irreversible anonymization. No individual files will go to Git; clarify storage location, minimum staff, retention/elimination, incidents and prohibition of reidentification/redistribution.

## Real inventory announced, not received

| Domain | Availability on the form | Scope requested |
|---|---|---|
| Demographics, history/audiology, audiogram, medications, events, PRO, genetics | Listed; genetics may require processing | Only eligibility/cohort and essential flags, without complete individual variants or audiology |
| Examination, acuity/refraction, PGI | OU | Study eye indicator; eligibility and cataract/surgery flags, no extra tests |
| FST and ERG | SE | Do not request |
| OCT volume | SE; Spectralis, 121 B-scans and 7-line raster; cysts/SRF/VMT/ERM, central thickness, EZ area | Baseline EZ/48 months, grade and essential flags; no images initially |
| Microperimetry | SE; MAY, 89 sites; mean, fixation/BECE and points | Do not request or replace SP |
| Static perimetry | SE; Octopus 900 Pro, GATE, size V stimulus “185pt grid”; 186 thresholds, total HOV/30°, mean | Three basal repetitions, thresholds/local, quality, grid/adjacency, global mean |
| Kinetic perimetry | O; V4e/III4e/I4e and scotomas | Baseline eligibility only, not follow-up points |

Visits depend on the cohort (BL, BL+4 years, annual); some reading center values are not immediately ready. The collection of OCT in both eyes mentioned in PMID 40324556 does not extend the offer SE of the form. Confirm release. The 185/186 difference is explained in the articles: grid historically called 185 points and duplicate center; dictionary/map remain necessary. Clinical files, dictionary, missing data, official grid and authorization **not available**. The project contains public indexes/aggregates; search for RUSH names and clinical formats did not find a legitimate longitudinal set of individuals. Don't make up the ending.

## Priority, counts and overlap

PMID 42986169 already describes overlay SP–OCT, with three baseline SP tests and annual evaluations for four years, using EZ-defined bands. It was 96 eyes and 279 basal overlays, and 86 overlays graduated at 48 months. PMID 40324556 describes 105 participants in the primary cohort, 101 in the OCT analysis and 94 in the MP analysis. The EZ mean area was 3.9 ± 5.3 mm2 at the beginning and 3.3 ± 4.1 mm2 at the four years, with a rate of −0.18 mm2/year; 46% reached the loss criterion of at least 7 dB at the transition points of PM.

PMID 40157442 included 103 eyes with SP at least two times and 80 with paired KP. The proportion that reached the progression threshold was 45% in the transition points of the SP and 5% considering all points; this does not represent therapeutic gain. PMID 39382872 describes 105 primary participants, 103 with at least two visits and 95/103 who completed the four-year visit. Baseline EZ area cut >3 mm2 reduces the floor effect in the preserved cohort. Do not exchange MP for SP or areas for widths. Checking counts with the released version, recording differences before analysis. [Frozen Protocol](PROTOCOLS/RUSH2A.md).

## Local Draft in English — NOT SENT

To: RCC@jaeb.org<br>
Cc: FFB@jaeb.org<br>
Subject: Eligibility and minimum-data inquiry — RUSH2A 48-month secondary research

Dear RUSH2A Coordinating Center,

This is a draft for a prospective requestor to review and complete. In the data access or institutional authorization is being asserted. Could an independent searcher without an institutional affiliation apply for the RUSH2A public baseline-through-4-year dataset? Please clarify any institutional partner, qualified investigator, contracting signature, ethics determination, data security, territorial processing and DTPA requirements, including applicable GDPR and LGPD obligations.

The proposed secondary analysis would evaluate whether a single baseline static-perimetry functional-transition summary improves prediction of study-eye ellipsoid-zone area at the nominal 48-month visit beyond baseline EZ area and static-perimetry mean sensitivity, and beyond persistence of baseline EZ area. Transition loci would be defined using only baseline sensitivity and the official outside adjacency map, with the published 8-dB baseline and 7-dB adjacent-drop holdings. A frozen local protocol specifications study-eye selection, quality rules, baseline-repeat aggregation and ties. It acknowledges published RUSH2A FTP and SP–OCT overlay analyzes and makes no novely claim.

The proposed parsimonious linear models would use identical five-fold participant partitions, with no sharing of a person's eyes or visits across training and testing. Outcomes would include out-of-fold MAE, calibration and paired participant bootstrap intervals, with explicit missing-follow-up, censoring, floor/ceiling and range-restriction reporting. This is an exploratory prediction analysis, not a treatment-effect analysis or clinical validation.

Please advise availability of the following minimum fields: pseudonymous participant ID; original study-eye and primary-cohort indicators; eligibility flags; baseline/48-month visits labels and elapsed times; graded EZ area in mm2 and gradability at baseline and 48 months; all three baseline SP repeat identifiers and point thresholdes; official point coordinates, peripheral adjacentity and duplicate-center convention; instrument/grid/version; reliability factor, false-positive rate, completion and reading-center quality flags; baseline SP mean sensitivity and its weighting convention; visit-missingness Reasons; and minimal cataract/surgery, edema and imaging-quality flags. No direct identifiers, full genetic records, unrelated clinical histories or raw imaging are sought at this stage. Please confirm whether this restricted selection is easy and supply the codebook, release date and data-handling rules before transfer.

Could you clarify publication/presentation notice or review requirements for this public release, the required recognition/disclaimer, allowed aggregate outputs and code publication, and any restrictions on redistribution, retention and deletion? Please also confirm that the study's original approaches cover this proposed secondary use or what separate ethics determination is required. No request for boxes or contractual events have yet been completed; no signature is provided in this draft.

Kind regards,<br>
[Prospective requestor — name, true affiliation/status and contact details to be completed by the person reviewing this draft]

## Implementation and limits

Public Downloads via curl --fail --max-time 30; PDF extraction with pdftotext-layout, DOCX via zipfile/XML; visual review p. 21 via pdftoppm. PubMed get_articles/get_full_text_articles/get_copyright_status (official service, no paid API/credits). Temporary sources in /workspace/scratch/clinical; only synthesis and metadata enter the repository. Do not reproduce protected full texts. Tests: `python -m unittest discover -s tests/phase4 -p 'test_rush*.py' -v`; status: `python scripts/phase4/rush_contract.py`. Contract does not implement model adjustment or real access. Synthetic success does not release the gate or demonstrate performance.
