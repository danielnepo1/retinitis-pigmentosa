# Cycle 4 · Pre-registration of G4 and G6

**G4 BLOCKED. G6 BLOCKED.** The missing pre-aggregation libraries have not arrived.
None of the [16 screened cohorts](cycle3/COHORTS.md#L9) qualifies as an independent reserve.
The only new results are **19 synthetic F1 software checks**. No biological sample,
external count matrix, volunteer record or clinical observation entered this work.

[Verification](VERIFY_CYCLE4.md) · [Portuguese brief](cycle4/Summary-for-Daniel.pt-BR.pdf) ·
[G4 contract](../../manifests/discovery/cycle4/g4_protocol.json#L1) ·
[G6 contract](../../manifests/discovery/cycle4/g6_protocol.json#L1) ·
[F1 record](../../manifests/discovery/cycle4/prereg_bench.json#L1)

## Scope and freeze

Base `5463bc88d38e5bd947fa8e6dccdcd82361058c1c`. Prior exposure includes the
[filtered P21 observations and reversed ordering](cycle3/SINGLECELL.md#L59),
[ambient metadata](cycle3/AMBIENT.md#L5) and [mixture hypotheses](cycle3/HYPOTHESES.md#L31).
This registration precedes receipt of the two missing inputs. A future G4 analysis
would still be an audit of the same four mice. There is no new held-out evaluation,
blinding of past results, independent timestamp or independent custody here.

The two JSON contracts supply the executable rules. The [shared loader](../../retina_discovery/c4_common.py#L12)
pins their SHA-256 values. The [overlay](../../manifests/discovery/cycle4.sha256#L1) covers the
implementation, tests, contracts, synthetic results and documentation. Treat the reviewed
commit as the trust anchor. Require independent custody of future input hashes before opening counts.
Use a new identifier for any amendment. No relabeling of old studies, retuning on arrival,
dropping failed animals, substitution, imputation, pseudocounts or search across outcomes.

## Shared endpoints and safeguards

Use all animals. Within each mouse and assigned class pool UMI counts. For gene
\(g\), let \(q_g=Y_g/T\) where \(T\) counts **all** expression UMIs in that pool.
For a matched rd10 and WT pair let \(r_g=q_{g,rd10}/q_{g,WT}\).
In panel order \((a,b,c)\) use Gnat1, Cnga1, Pde6a in rods and Gnat2, Cnga3, Pde6c in cones.

- **Primary** cone selectivity \(S=\tfrac12\log_2(r_a^2/(r_b r_c))\).
  The common denominator cancels. Guard against an increase in comparators alone
  by also requiring \(G=\log_2 r_{Gnat2}\).
- **Secondary** panel shift \(P=\tfrac13\log_2(r_a r_b r_c)\).
  \(D=P_{rod}-P_{cone}\). Report rod lower for \(D<-0.10\), cone lower for
  \(D>0.10\), otherwise the tie band. These categories describe RNA shifts.
- [Compute](../../retina_discovery/c4_common.py#L80) ratios and products with exact
  `Fraction` arithmetic before logarithms. Average log shifts with equal weight per pair.
  Report aggregate contrasts only. Never compute a cell-level interval or count two
  retinas, lanes, libraries, droplets, strata or classification rules as replicates.

Remove all six outcomes **before** QC, empty selection, background fitting,
doublet audit and classification. In G6 the custodian must attest these exclusions
upstream. Require ≥200 non-target genes, ≥500 non-target UMIs and ≤10% mitochondrial
UMIs (case-insensitive `mt-` prefix, non-target denominator), with ≥70% of calls surviving
in every animal. Each evaluated pool requires ≥20 cells, ≥10,000 total UMIs and
≥20 pooled UMIs per cognate gene. These are technical safeguards chosen for this
protocol. They have no empirical calibration in the missing inputs.

| Rule | Rod votes | Cone votes |
|---|---|---|
| Primary | Nrl, Nr2e3, Gngt1 | Arr3, Rxrg, either or both of Opn1mw and Opn1sw as one vote |
| Alternate | Nrl, Nr2e3 | Gngt2, Pde6h, Cngb3 |
| Agreement | Both rod rules | Both cone rules |

A detected marker gives one vote. Require two votes per rule. Exclude unassigned
calls from that rule. Remove both-class calls, cross-rule class conflicts and independently
flagged doublets from every rule. Block above 10% of QC survivors. Where independent
identities exist, remove disagreements and block above 10% of the remaining classified
calls. This is a mixed-marker audit. Homotypic doublets and misclassified singlets can escape it.

**Composition rival in both gates.** In each pair and selection, split cones into
Opn1mw-positive and Opn1sw-negative versus all others. Let \(w_d,w_w\) be first-stratum
shares. For a difference ≥0.15 in absolute value, require ≥5 cells and positive counts
for each cone target in each stratum of both mice. Otherwise abstain. Write
\(m_g(w)=w\bar Y_{g,WT,1}+(1-w)\bar Y_{g,WT,2}\) using WT per-cell averages.
Substitute \(m_g(w_d)/m_g(w_w)\) for \(r_g\) in S. If predicted and observed S
differ by ≤0.10 log₂, a change of mixture alone fits the contrast. Abstain on any
such fit. Opsin strata do not measure anatomical location. This finite challenge
cannot exclude unmeasured mixtures or simultaneous changes in expression and selection.

## G4 · Pre-aggr ambient and doublet audit

The [source linkage](cycle3/AMBIENT.md#L7) fixes a single P21 retinal library per mouse.
Pair males and females separately. No population interval or significance test with
two animals per arm. Litter independence remains unresolved.

| Tag | Library | GSM | SRX | Arm and sex |
|---|---|---|---|---|
| 1 | rd10_1_M | GSM5553304 | SRX11985218 | rd10 M |
| 2 | rd10_2_F | GSM5553305 | SRX11985219 | rd10 F |
| 3 | wt_3_M | GSM5553306 | SRX11985216 | WT M |
| 4 | wt_4_F | GSM5553307 | SRX11985217 | WT F |

**Sealed bundle.** Use the exact [input fields and CSV headers](../../manifests/discovery/cycle4/g4_protocol.json#L14).
An externally provided SHA-256 covers UTF-8 `input.json`. Set `series` to `GSE183206`,
copy `design` and `libraries` exactly, provide the reference digest, one `format` and
`files` mapping each required or supplied component path to a lowercase SHA-256.
Use standardized copies with documented provenance outside Git. The
[reader](../../retina_discovery/c4_inputs.py#L38) checks hashes, inventory and linkage
before fitting. It cannot authenticate tissue, sequencing flags, the reference or source custody.

- Each library directory supplies raw and filtered 10x v3 H5 matrices or Matrix Market
  coordinate integer general triplets (plain or uniformly gzipped). Features by barcodes.
  Require matching ordered gene-expression ID, symbol and type, unique IDs, unambiguous
  marker and target [identities](../../manifests/discovery/cycle3/singlecell.json#L44),
  positive integer stored entries and unique coordinates. Every filtered barcode and
  count column must match raw exactly. A filtered aggregate cannot supply raw empties.
- Standardize `aggr.csv` in tag order with relative `library_id/molecule_info.h5`
  references. No molecule files are opened. Map every called 16-base DNA barcode
  from `-1` to `-tag` once in `barcodes.csv`. Require bijective keys.
- Optional `labels.csv` covers all combined keys with an independent identity
  (rod, cone, other, doublet), clean positive flag 0/1 and `orthogonal` basis.
  An optional `negative_feature_bc_matrix` per library holds matched independent
  blanks. Without both kinds of controls the audit cannot make a definitive call.
  RNA cluster labels alone do not establish independent identity.

**Estimator.** [Within each library](../../retina_discovery/c4_g4_ambient.py#L24), use
uncalled droplets with 10–100 non-target UMIs inclusive. Require ≥100 and ≥3,000
pooled non-target UMIs. Estimate \(p_g=\sum_e Y_{eg}/\sum_e U_e\), with \(U\)
non-target depth. Use sentinel Gngt1 for cones and Arr3 for rods. Require
\(p_s\ge0.005\). Estimate exposure \(f_i=Y_{is}/(U_i p_s)\), without clipping.
For each rule compare the uncorrected pool with re-pooled calls satisfying
\(f_i\le 0.02,0.05,0.10\) separately. Hold classification fixed. The adjustment
restricts exposure and can change membership. It never fits a target-specific
ambient profile or subtracts estimated target molecules. True sentinel coexpression,
stochastic dropout or nonrepresentative empties can bias this proxy.

At every cap, rule, class and library retain ≥60% of baseline class calls.
Among ≥20 independently designated clean positives of each class, ≤10% may be
lost across QC, labeling and adjustment together. Among ≥40 matched blanks,
each with ≥500 non-target UMIs, ≤5% may pass the class exposure filter. Apply the
filter directly to negatives so failure to express a class marker cannot hide residuals.
Use worst-case errors. Report the minimum retention across animals.

| Precedence | Condition | Output |
|---|---|---|
| 1 | Invalid input or pairing, failed mandatory coverage, excess doublets or label conflict | `BLOCKED_INPUT_INCOMPLETE` with reason |
| 2 | Missing controls, weak sentinel, inadequate positives, failed control errors or retention, compatible mixture, or simultaneous ≥0.15 absolute shifts in cone share and exposed fraction | `INDETERMINATE_NONIDENTIFIABLE` |
| 3 | Every pair, rule and cap including raw has S ≤ −0.50 and G ≤ −0.25. Aggregate S and D each span ≤0.20 and D has one ordering throughout | `PASS_SELECTIVE_RETAINED` |
| 4 | In every rule and pair raw S ≤ −0.50 or G ≤ −0.15, with rd10 excess exposure ≥0.15. At **all** adjusted settings both absolute S and absolute G ≤0.10 | `REFUTED_AMBIENT_ARTIFACT` |
| 5 | Any remaining ambiguity or discordance | `INDETERMINATE_NONIDENTIFIABLE` |

Cone share uses assigned rods plus cones in that selection. Exposure uses the
baseline cone fraction rejected at the 10% cap. An artifact verdict rejects
selectivity under this operational challenge. It cannot establish the molecular origin
of the signal. A pass is also conditional on measured controls and tested alternatives.

## G6 · First independent reserve

[Lock](../../manifests/discovery/cycle4/g6_protocol.json#L1) a custodian-ordered UTF-8
`register.json` array and its external SHA-256 before exposing outcomes. Only the
[first eligible entry](../../retina_discovery/c4_g6_external.py#L170) can open its
`<counts_sha256>.json`. A failed count check, null or unresolved result ends this
registration. Never switch cohorts. The software checks the supplied order and seals.
The custodian must establish honest chronology, aliases, rights, independence and
single use across runs. SHA-256 by itself cannot do that.

- Exclude every [Cycle 3 ID and project](../../manifests/discovery/cycle3/cohorts.json#L1),
  including aliases, excluded history, GSE238218 and GSE132229. Require canonical
  GSE or PRJNA IDs, a PRJNA project and the full alias list. F1 identifiers are
  separate. Match the contract's exact design and ordered attestations.
- Require untreated native-endpoint P21 rd10 degeneration versus WT, whole mouse
  retina, scRNA, matched handling and background, unseen outcomes, validated independent
  identity, bias bounds, background and selection controls. Different age, genotype
  or development-only sampling cannot activate this test. D02 remains a separate question.
- Require one animal per unique litter and ≥6 per arm. Same-sex, same-batch pairs
  each have one rd10 and one WT, with equal numbers of male and female pairs.
  Use only opaque animal, litter, batch and pair keys in the prescribed format.
  Reject unknown fields and interanimal pools. Per mouse supply called and QC counts,
  control errors in integer parts per million (≤100,000 and ≤50,000 respectively)
  and a validated worst-case **contrast** bias bound ≤100 thousandths of a log₂ unit.
  No names, personal identifiers or free text.
- Counts are a sealed JSON array covering all QC survivors. A row is one cell or
  an animal stratum with identical detected marker set and independent identity.
  Give cell count, summed non-target UMIs and all six named nonnegative integer
  outcomes. Require exact totals by animal. Apply both vote rules and agreement
  locally. Upstream QC, identity and control attestations require independent audit.

**Decision.** Report equal-animal S, G and D by rule. For S and G separately, sort
the \(n\) paired shifts. Use the largest rank \(k\) with
\(2\sum_{i=0}^{k-1}\binom{n}{i}/2^n\le0.05\).
Take ranks \(k,n+1-k\) and extend outward by 0.10 log₂ on each side. These are
marginal distribution-free median bounds under independent pairs with a common
median. They do not bound the mean. Six balanced pairs permit two tails of
2/64. The floor does not guarantee power or validate the bias bound.

| Condition in order | Output |
|---|---|
| No eligible entry, invalid seals, incomplete counts, coverage, control or identity failure | `BLOCKED_INPUT_INCOMPLETE` |
| Composition rival or any expanded S or G width >0.75 | `INDETERMINATE_NONIDENTIFIABLE` |
| Every rule's S mean and upper bound ≤−0.50 and G mean and upper bound ≤−0.25 | `REPLICATED_SELECTIVITY` |
| Every rule's S mean and lower bound >−0.50 | `REFUTED_MINIMUM` |
| Otherwise | `INDETERMINATE_NONIDENTIFIABLE` |

Report D and ordering agreement separately. No secondary result can change the
primary verdict. The minimum refers to relative RNA selectivity only.

## F1 adversarial results

[Local PCG64 bench](../../retina_discovery/c4_prereg_bench.py#L1), seed 401839.
All 19 expected states matched. Toy libraries use variable depths, marker counts,
low-level carryover, a high-exposure tail and designed controls. The simulation
parameters are uncalibrated. The bench checks each adjusted S against its construction
within 0.15 log₂ for G4 and within 10⁻¹² for G6. Values below use primary labels.

| Synthetic challenge | Observed result |
|---|---|
| G4 pure rod carryover | G −0.251 to −0.001. S stayed exactly zero. Artifact rule fired on dilution. |
| G4 added comparator carryover | Spurious S −0.926 to 0 at all caps. Artifact rule fired. |
| G4 true selective shift −1 | Adjusted S −1.108 to −1.077. D +0.336 to +0.345. Minimum retention 70%, false removal and blank residual both zero. Pass. |
| G4 composition with heavy carryover | S −1.222 reproduced by mixture alone. Abstained. |
| G4 swap, doublets, circular label, missing library, altered map, last-library feature mismatch | Six blocked inputs with distinct reason codes. |
| G6 selective shift and null | Recovered S −1 and 0, respectively. D +0.320 and 0. Replicated in simulation and refuted the simulated minimum, respectively. |
| G6 composition and heterogeneous pairs | S −1.222 with a compatible mixture and S −0.5 with insufficient precision. Both abstained. |
| G6 underpowered, unbalanced sex, excessive bias, circular marker, changed count bytes | Five blocked inputs. Historical screening also rejected 16/16. |

**Limits.** These checks cannot estimate real error rates or prove biological regulation.
RNA abundance establishes neither metabolic flux nor protein function. RHO trafficking
cannot establish signaling. Rod behavior cannot stand in for cone behavior. Markers and
OCT changes cannot establish useful vision. No clinical or therapeutic inference.
D01 remains **REFUTED**. D02, Chen S02 and OCT-980 remain **BLOCKED**.
`clinical_n = 0`, `0 CALIBRADO`. No F3 or F4 promotion. No investigator contact,
volunteer pilot, new biological data or raw data distribution.
