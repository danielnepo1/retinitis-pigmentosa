# D01 · Direct transfer lost to the zero reference

**F2 retrospective, public murine bulk RNA.** The hypothesis that directly transferring the rd10 P24 contrast improves absolute error at P23H P18 was **refuted in this comparison**. The sign agreed, but the transferred magnitude was about eight times the observed magnitude. Two distinct studies supplied the data. This single test cannot estimate a generalization rate across studies.

| Quantity | log₂ estimate | Nominal 95% library bootstrap interval |
|---|---:|---:|
| Frozen prediction from rd10 P24 | −2.2913 | Fixed |
| P23H P18 minus age-matched WT | −0.2759 | −0.3564 to −0.1941 |
| Absolute error of direct transfer | 2.0154 | |
| Absolute error of zero | 0.2759 | |
| Gain over zero | −1.7395 | −1.9030 to −1.5785 |
| Gain with training resampled too | −1.7395 | −1.9800 to −1.4855 |
| Secondary P23H P12 minus WT | +0.1140 | −0.0379 to +0.2818 |
| Secondary P18 contrast minus P12 contrast | −0.3899 | −0.5778 to −0.2152 |

Even halving the log-scale prediction gave an error of 0.8698. Omitting one family at a time gave gains from −1.8881 to −1.5258. Omitting one library from training or primary test gave gains from −1.8498 to −1.6620. These are sensitivity checks on the same observations. Equal scaling and halving the rod signal produced 0 and −1 in the synthetic controls. No wet-lab control was added.

The signal is a balance of two transcript panels. A negative change could reflect fewer rods, altered transcription, increased cone signal, or a mixture. The two time points are separate cross sections. Different ages, disease severity, genotype, laboratory, processing, sequencing lanes and assembly confound the cross-study comparison. Confidence intervals condition on exchangeable libraries within arms, a strong assumption with only two WT libraries in training and no animal or litter key. This analysis cannot locate an irreversible transition, identify a mediator of secondary cone degeneration, or measure visual recovery.

**Next experiment.** Evaluate synchronized stages in independent animals with identifiers linking regional rod and cone counts, cell-resolved transcripts and separately measured electrical response. The two terms of the [measurement model](PROTOCOL.md) can then be distinguished. The P12/P18 difference motivates that design. The observed attenuation cannot be fitted and retested on these samples.

## Chronology and data

1. [Protocol](PROTOCOL.md) in `9c9d220` and [numerical forecast](../../manifests/discovery/prediction.json) in `e2b5f9481741220b06f2dc33ca4bd5cd1ea6b1b7` preceded the test download. Git records a local sequence, without independent time certification. The scoring module and protocol remain byte-identical to the freeze.
2. The first test import correctly refused the sequencing suffixes in column names. We checked the header against GEO library labels and adapted only the reader to split the suffix at the first underscore and require the exact release checksums. All 22 labels matched uniquely. No omission, model change or score adjustment followed. The first successful score is [archived](../../manifests/discovery/result.json).
3. [GSE169527](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE169527) · [PMID 34193554](https://pubmed.ncbi.nlm.nih.gov/34193554/) · [counts](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE169nnn/GSE169527/suppl/GSE169527_G764_merged.HTSeq.out.csv.gz) · [metadata](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE169nnn/GSE169527/matrix/GSE169527_series_matrix.txt.gz). WT GSM5208753–54 and rd10 GSM5208758–60 received saline. [GSE334684](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE334684) · [Vainionpää et al., PMID 42757827](https://pubmed.ncbi.nlm.nih.gov/42757827/) · [counts](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE334nnn/GSE334684/suppl/GSE334684_readcounts.txt.gz) · [metadata](https://ftp.ncbi.nlm.nih.gov/geo/series/GSE334nnn/GSE334684/matrix/GSE334684_series_matrix.txt.gz). GSM9793198–9793219 in A, B, C, D order. Metadata gzip hashes respectively `80909cdb1b3f9400b4f3f8d9fb7915181a450a8d956b206c5eb2fa51c48e4602` and `78db19b807a5873e0e011c76665c66b050ac9d50a4b3963dbf6816c81fd1cd58`.
4. [Ensembl 67 NCBIM37](https://ftp.ensembl.org/pub/release-67/gtf/mus_musculus/Mus_musculus.NCBIM37.67.gtf.gz) and [100 GRCm38](https://ftp.ensembl.org/pub/release-100/gtf/mus_musculus/Mus_musculus.GRCm38.100.gtf.gz) mapped the same six stable IDs to the panel symbols. Gzip SHA-256 values were `db26bfb1e4d487149759d1590e836d7a08152785418b25ee32c0ffc5e28d135f` and `8321415404aaf788c7da79774488ff227ac006d09a57ce6c616573a510338f64`. The test table uses gene symbols directly. Annotation agreement does not imply identical read assignment.
5. This edition contains public group definitions and library labels, hashes and aggregate results. Per-library measurements are recomputed in memory from external inputs. Original studies and datasets retain their respective authorship and rights under [NOTICE](../../NOTICE). No raw matrices, personal data, paper text or individual clinical observations are included. Consult the original repositories before reuse.
