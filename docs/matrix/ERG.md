# ERG · wave reading a and repeat prediction

**F2 · Retrospective technical evaluation.** In an animal example file, the minimum signal between 5 and 40 ms differed from wave markings a in **10.84643 μV and 2.225 ms** of average absolute error. To predict the next plot, the constant reference at zero had the lowest error of the three alternatives. These results support the reading test. The retinal physiological response remains uncalibrated.

[Aggregated report](../../manifests/matrix/erg.json) · [Reader and metrics](../../retina_matrix/erg.py) · [Tests](../../tests/matrix/test_erg.py) · [Audit](AUDIT.md)

## Source and unit of analysis

The project [ERGAssist](https://github.com/afeola2/ERGAssist/tree/509d1f129c83d9d06df55cf3115c0ef9297d9130) published the [Celeris PRAC1.TXT file](https://github.com/afeola2/ERGAssist/blob/509d1f129c83d9d06df55cf3115c0ef9297d9130/Example%205%20Loading%20Celeris/PRAC1.TXT) in example 5. Reading requires the specified edition, with 623.402 bytes and SHA-256 `071fabe4e8110e91a7101c87bba0e66a7b9c7a035a9cf4aec07fd1bd6d51825f`. Preserve the original file in an authorized access location. The laboratory distributes only the aggregate summary.

The connection key is the combination of numerical step, channel and result number. Channels 1 and 2 have wave marks a in seven stages. There are two results per channel in the first stage, three in the second and one in each of the remaining five. In addition, 20 pairs of strokes and markings are added in **one file and zero clinical participants**. Each result column can summarize several acquisitions. Neither pairs nor repetitions represent independent biological units.

## How the reading was checked

1. The reader checks the file, interprets the table in Latin-1 and checks the units. The values of the nV tracing are divided by 1.000 to compare them with μV marks. Times are already in ms. The reader rejects duplicates, pairless keys and irregular sampling.
2. The sampling interval is 0.5 ms, equivalent to 2 kHz. The baseline reference is the median of 40 samples of −20 to −0.5 ms. This reference is subtracted from the 81 points between 0 and 40 ms, including the extremes.
3. The estimated amplitude is the lowest value with a signal in the closed window of 5 to 40 ms. In a tie, it's worth the first minimum. The latency is the time of this sample. The rule dispenses adjustment to markers and also produces an estimate when there is no clear wave.
4. Estimates are compared with the marks of the file itself, giving the same weight to the 20 pairs. The percentile 95 the absolute latency error was observed in the **6.775 ms**, by linear interpolation. It is a description of the distribution of these errors, without interpretation as confidence interval.

## Forecast of the next result

We order the results by number within each step and channel pair. Each result after the first becomes target. This provides two comparisons in the first stage and four in the second. For each target, we calculate the mean of absolute errors at 81 points from 0 to 40 ms. Each of the six comparisons receives the same weight in the final mean.

| Reference for tracing after baseline correction | Average absolute error |
|---|---:|
| Zero in the whole window | 3.54171 µV |
| First trace of the same channel and step | 5.74274 µV |
| Mean of previous traces of the same channel and step | 4.96602 µV |

The previous mean surpassed the first stroke, but its error was above the zero. The contrast only covers the two stages with repetitions. The result does not indicate absence of electrical activity. The metrics for tracing prediction and amplitude reading measure different tasks.

## What I Need to Test Physiological Loyalty

- **Independent reference.** The marks come from the same file. Species, adaptation and biological independence are not established for inference. For validation, document stimulus, adaptation, electrodes, filters and apparatus, obtain independent readings and measure repeatability. The [ISCEV total field standard](https://pubmed.ncbi.nlm.nih.gov/35511377/) guides the clinical design. The current assay does not certify compliance.
- **Test outside the sample.** To evaluate a [Rods response model](https://pubmed.ncbi.nlm.nih.gov/37738060/), separate whole individuals before adjustment, define a protocol that allows distinguishing rod and cones and reserve another group to test the transfer to pigmentosa retinitis. Compare with zero and the training medium, maintaining amplitude, latency and waveform as distinct outcomes.
- **Location.** A total field ERG measures global response. A functional map on the 3D retina requires [local measures](https://pubmed.ncbi.nlm.nih.gov/22865472/) aligned with the OCT of the same eye and visit, with documented record uncertainty.

## Reproduction

At the root of the project, the first command consults the published report. The second performs synthetic and scope tests. Without `ERG_FILE`, only the test with the original file is omitted.

~~~sh
python -m retina_matrix report erg
python -m unittest discover -s tests/matrix -p 'test_erg.py' -v
~~~

To play the reading of [original file](https://raw.githubusercontent.com/afeola2/ERGAssist/509d1f129c83d9d06df55cf3115c0ef9297d9130/Example%205%20Loading%20Celeris/PRAC1.TXT), indicate the local path without changing the encoding or line breaks. The integration test compares all output with published JSON.

~~~sh
export ERG_FILE=/pasta/privada/PRAC1.TXT
python -m retina_matrix run erg --erg-file "$ERG_FILE"
python -m unittest discover -s tests/matrix -p 'test_erg.py' -v
~~~
