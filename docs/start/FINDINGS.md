# What the project found, in plain language

[Start here](README.md) · [Glossary](GLOSSARY.md)

Here are three stories about ideas that were put to the test. In the first, the idea failed. In the second, the question stayed open. In the third, a common-sense rule turned out to have too many exceptions.

None of these stories is about a treatment. None of them can tell you anything about your own vision. The project has no patient data.[^nopatients]

The small numbers lead to the sources at the end. Each source gives the file, the line and the exact words or value.

## The short version

| Story | The idea | What happened |
|---|---|---|
| Retina Discovery | A measurement in one kind of mouse can predict another kind. | The prediction was refuted in this comparison.[^verdict] |
| Retina Origins | The data can settle how parts of the damage happen. | Five questions, five answers of "indeterminate".[^five] |
| Phase 5 | A protein that reaches its place in human cells will also respond to light in yeast. | Nine of 23 responded weakly.[^nine] |

## Retina Discovery

**A prediction that failed in a second kind of mouse**

Two kinds of laboratory mice appear in this story. They are called [rd10](GLOSSARY.md#rd10) and [P23H](GLOSSARY.md#p23h). In each, a different gene is altered.[^genes] Both are used to study RP. The project did no new experiments. It looked again at measurements that other teams had published.[^grade]

**The idea.** If the two diseases follow the same path, a measurement in rd10 mice should predict the same measurement in P23H mice.

**The measurement.** The project used published measurements of [RNA](GLOSSARY.md#rna), the working copies that cells make of their genes. It compared three rod genes with three cone genes.[^panel] The result is a balance, like a scale with rods on one side and cones on the other.

**The locked prediction.** The prediction was written down and locked before the P23H measurements were downloaded.[^frozen] That order is recorded in the project's own files. No outside party certified the dates.[^clock]

**The answer.** The balance was expected to be about one fifth of its value in healthy mice.[^fifth] It was about four fifths.[^fourfifths] On the project's scale, called [log2](GLOSSARY.md#log2), the prediction was −2.291 and the observation was −0.276.[^units] This is a ratio of genetic messages. It is not a measure of sight.

Then came the hardest comparison. A person who simply guessed "no different from healthy mice" would have missed by 0.276. The prediction missed by 2.015.[^errors] The simple guess won.

The direction was right. On the log2 scale, the predicted change was about eight times too large.[^eight]

**What this does not tell us.** The reading alone cannot say why the balance moved. There may be fewer rods. The rods may be quieter. The cones may be louder. It may be a mixture.[^mixture] And this was one test. It cannot tell us how often such predictions fail.[^onetest]

**What came next.** The project then took an exploratory look at RNA from single captured cells. It used rd10 mice only, with two mice per group.[^twomice] The rod signal was lower in every version of the analysis.[^rodslower] Whether rods or cones had changed more depended on the rule used to label the cells. Under one rule, the rod signal had fallen more. Under another, the cone signal had fallen more.[^flip] That question is still open. The next test is blocked until suitable data exist.[^d02]

**Why this "no" is worth having.** In this one test, one kind of mouse did not stand in well for another. That is a reason to check before assuming. The result also names the missing measurement: count the cells and read their RNA in the same animals, and test their electrical response separately.[^next]

## Retina Origins

**Five questions that stayed open**

This part asks five questions about how damage happens in the retina.[^questions]

- Does a protein that reaches its place also work?
- Do the light-catching ends of rods and cones fail to form, or break down later?
- What speeds up the later loss of cones?
- When does the support layer behind the retina compete with the retina for fuel?
- Is there one shared step that cannot be reversed?

It mostly looks again at data that other teams published.[^f2] All five questions ended as [indeterminate](GLOSSARY.md#indeterminate).[^five] That word means the data could not settle the question. In some, the data did argue against a simple rule, but no full answer took its place. Three examples show how that happens.

**The bath and the tap.** Rods keep renewing the small discs that catch light.[^renew] In one kind of altered mouse, the number of "open" discs, which are still being formed, was about 14 instead of about 7.[^discs] Picture a bath with more water than usual. The tap may be running faster, or the drain may be slower. The water level alone cannot tell you which. Counting discs has the same problem.[^discsopen]

**Two guests not seen together.** In mice called rd1, a chemical signal and a marker of dying cells both peaked on day 13 of life. When a study looked for both in the same cells, it saw no apparent overlap.[^p13] Picture two guests whom nobody saw in the room together. They may be strangers. Or one may leave just before the other comes in. The study cannot rule out a link at an earlier moment.[^pulse]

**A difference without a known reason.** In one study, both groups of mice had an inherited retinal disease.[^bothill] In one group, a second gene was also switched off, in rods only. That group had a higher average electrical response to bright light at three ages. After a stricter check, only the six-week difference held up. At six weeks the averages were 144 and 84 microvolts.[^erg6] In both groups the averages still fell as the mice got older.[^ergfall] The data cannot say why the groups differed.[^threepaths] This was a laboratory change in mice. It is not a treatment.

**Why "we do not know yet" is worth having.** A guess dressed up as an answer can send years of work in the wrong direction. Each open question here comes with a note on the evidence that is still missing.[^missing]

## Phase 5

**Arriving is not the same as working**

[Rhodopsin](GLOSSARY.md#rhodopsin) is the light sensor that rods use. Some altered versions fold or move through the cell differently.[^rhosensor] So a natural idea is that a version which reaches its place will work.

**The first check.** The project compared two sets of published laboratory measurements. One, in human cells, scored how well each version reached its place. The other, in yeast, scored the response to light. Of 23 versions with a good arrival score, nine had a weak response to light.[^nine] Five still disagreed after the published margins of error were counted.[^five23]

Picture a lamp screwed firmly into its socket. It is in the right place, and it may still not light.

The picture has a limit. Yeast is not an eye. At least one version that failed in yeast gave a working pigment in mammalian cells.[^a164v] The line between "good" and "weak" was a simple cut-off of 0.70. It came from an earlier protocol and only describes the data.[^cut] It cannot be used to classify people.[^people]

**The second check.** This one was about arrival, not about light.[^surface] Would one more measurement help predict how much protein reaches the cell surface? The extra measurement was the response to a laboratory compound called YC-001. Across 102 versions, the average miss grew from 0.3998 to 0.4213, on a technical scale.[^yc] The [range of uncertainty](GLOSSARY.md#uncertainty-range) includes zero.[^ycrange] So the extra measurement did not clearly help the prediction. A very small gain cannot be ruled out. This says nothing about the compound as a treatment.

**The third check.** Scientists can grow small pieces of retina-like tissue, called [organoids](GLOSSARY.md#organoid).[^organoid] One earlier set looked at support cells in this tissue. The RNA of a gene called CLRN1 was higher than in the comparison organoids at day 150, and much lower at day 200.[^clrn1] There was only one mixed sample per group and day.[^onebatch] The project predicted that it would again be lower, late in growth, in two other studies. It was not. It was higher in all four new comparisons, and one of the four was unstable when checked in other ways.[^clrnfail] Three of the four shared the same comparison group, so this does not show a general rise.[^shared]

**The tally.** The list for this phase has 70 tasks and hypotheses. Thirteen were completed and nine partly completed. Twelve were refuted within what was tested. Seventeen were inconclusive, nine were blocked by missing data, and ten were not tested.[^tally] The project says plainly that this is not a success rate.[^notrate]

**A blocked test is not a failed test.** Some key data are not public or not yet released. Those questions have no answer, good or bad.[^blocked]

**Why this is worth having.** It warns against celebrating too early. "The protein got there" is a step. "The cell answers to light" is another. "The person sees better" is another still, and nothing here measured it.

## What an honest no is good for

If you live with RP, you may have read many hopeful headlines. A page that says "this idea did not hold" can feel cold beside them.

It has a use. A failed idea that is written down can show the next team where to look, and what to measure. It does not make later results right by itself. It does mean that you can see what did not work.

The project has found no cure and has not shown that any treatment works.[^nocure]

---

**Decisions about your eyes, your tests and any treatment belong with you, your ophthalmologist (eye doctor) and your geneticist.**

## Sources

The project's own results in these stories are grade F2: a new look at data collected by others.[^grade] The rest are findings quoted from published studies. None is clinical evidence from this project.

To cite the library, use the DOI [10.5281/zenodo.25637325](https://doi.org/10.5281/zenodo.25637325). It covers every version.

**Decisions about your eyes, your tests and any treatment belong with you, your ophthalmologist (eye doctor) and your geneticist.**

[^nopatients]: [Main page](../../README.md), line 130: "The project contains no individual patient data, prescriptions, personal prognoses or clinical validation of the hypothesis."
[^verdict]: [Discovery record](../../manifests/discovery/result.json), line 69: `"verdict": "REFUTED"`
[^five]: [Origins panel record](../../manifests/origins/dashboard.json), lines 23, 44, 66, 87 and 110. Each result begins with "INDETERMINATE."
[^rhosensor]: [learn-content.js](../../retina_matrix/web/learn-content.js), line 162: "Rods use this light sensor to begin converting light into a signal. Some variants affect how it folds or moves through the cell."
[^nine]: [Phase 5 continuation](../phase5/continuation/FINAL_REPORT.md), line 5: "nine were below 0.70 in the light assay in yeast". Recounted from the [table of pairs](../../results/phase5_ext/rho/pairs.csv): in the `directed` panel, 23 rows have `T_ge070` = 1, and 9 of them have `signal_ge070` = 0.
[^genes]: [Discovery protocol](../discovery/PROTOCOL.md), line 7: "heterozygous Rho P23H". For rd10, the title of a listed study in [publications.csv](../../data/publications.csv), line 6018: "Pde6b rd10 Mouse Model of Retinitis Pigmentosa"
[^panel]: [Discovery protocol](../discovery/PROTOCOL.md), line 11: "mean log2 raw counts of **Gnat1, Cnga1, Pde6a** minus mean log2 counts of **Gnat2, Cnga3, Pde6c**"
[^frozen]: [Discovery protocol](../discovery/PROTOCOL.md), line 10: "Freeze the numerical prediction D in Git before downloading the test table."
[^clock]: [Discovery result](../discovery/RESULT.md), line 24: "Git records a local sequence, without independent time certification."
[^fifth]: [Prediction record](../../manifests/discovery/prediction.json), line 55: `"factor": 0.20428674825166077`. That is about 20 percent, or one fifth.
[^fourfifths]: Calculated for this page from the [Discovery record](../../manifests/discovery/result.json), line 28: `"observed": -0.2759114361247468`. Two to the power of −0.2759 is 0.826, or about 83 percent.
[^units]: [Discovery record](../../manifests/discovery/result.json), line 38: `"prediction": -2.2913324730564715`. The observation is on line 28. The unit is log₂.
[^errors]: [Discovery record](../../manifests/discovery/result.json), line 11: `"error": 2.0154210369317247`. The error of the simple guess is on line 39: 0.2759114361247468.
[^eight]: [Discovery result](../discovery/RESULT.md), line 3: "the transferred magnitude was about eight times the observed magnitude"
[^mixture]: [Discovery result](../discovery/RESULT.md), line 18: "A negative change could reflect fewer rods, altered transcription, increased cone signal, or a mixture."
[^onetest]: [Discovery result](../discovery/RESULT.md), line 3: "This single test cannot estimate a generalization rate across studies."
[^twomice]: [Single-cell record](../../manifests/discovery/d03_result.json), line 6: `"n_per_group": 2`
[^rodslower]: [Discovery cycle 3](../discovery/CYCLE3.md), lines 41 to 47. The rod panel is negative in all seven rows, from −0.8703 to −0.6173.
[^flip]: [Discovery cycle 3](../discovery/CYCLE3.md), line 41: "−0.3463". The other rule is on line 44: +0.2932. A minus sign means that the rod signal fell more than the cone signal.
[^d02]: [Discovery cycle 3](../discovery/CYCLE3.md), line 112: "This makes D02 BLOCKED."
[^next]: [Discovery result](../discovery/RESULT.md), line 20: "identifiers linking regional rod and cone counts, cell-resolved transcripts and separately measured electrical response"
[^questions]: [Origins panel record](../../manifests/origins/dashboard.json), lines 22, 43, 65, 86 and 109, in simpler words here.
[^f2]: [Origins report](../origins/SCIENTIFIC_REPORT.md), line 9: "This edition distinguishes reanalysis of published data (F2), synthetic tests of design (F1) and evidence from the literature."
[^renew]: General knowledge about the eye. The [main page](../../README.md), line 47, calls this topic "disc renewal".
[^discs]: [Origins report](../origins/SCIENTIFIC_REPORT.md), line 41: "doubling the mean number of open discs from approximately 7 to 14 in Rom1−/−"
[^discsopen]: [Origins report](../origins/SCIENTIFIC_REPORT.md), line 41: "may reflect doubled input, doubled duration or a combination"
[^p13]: [Origins report](../origins/SCIENTIFIC_REPORT.md), line 79: "both fractions peaked at P13 but double labeling showed no apparent colocalization". The finding belongs to the study cited on that line. The signal is cGMP. The marker is TUNEL, which labels dying cells (general knowledge).
[^pulse]: [Origins report](../origins/SCIENTIFIC_REPORT.md), line 79: "Order of detection cannot establish order within each cell." See also line 97.
[^bothill]: [Origins report](../origins/SCIENTIFIC_REPORT.md), line 45: "Both groups retained the Pde6b variant."
[^erg6]: [Origins report](../origins/SCIENTIFIC_REPORT.md), line 50: "83.9 and 144.3". On line 53, a stricter check for three comparisons leaves only the six-week difference clear of zero.
[^ergfall]: [Origins report](../origins/SCIENTIFIC_REPORT.md), line 53: "Lower means at later ages in both arms argue against inferring disease arrest."
[^threepaths]: [Origins report](../origins/SCIENTIFIC_REPORT.md), line 17: "This contrast cannot apportion effects among three pathways."
[^missing]: [Origins report](../origins/SCIENTIFIC_REPORT.md), lines 13 to 19, in the column "Missing evidence".
[^five23]: [Table of margins](../../results/phase5_ext/rho/margins.csv): 5 rows have `discordance_margins` = 1.
[^a164v]: [Phase 5 continuation](../phase5/continuation/FINAL_REPORT.md), line 7: "The variant has a trafficking score of 0.976 and a signal of 0.01 in yeast, but the study recovered functional pigment in the mammalian system."
[^cut]: [Phase 5 rhodopsin notes](../phase5/continuation/RHO.md), line 29: "The descriptive cut of 0.70 came from the historical protocol. It does not define normality or pathogenicity."
[^people]: [Phase 5 continuation, negative results](../phase5/continuation/NEGATIVE_RESULTS.md), line 9: "The cut does not allow classifying people or estimating prevalence."
[^surface]: [Origins report](../origins/SCIENTIFIC_REPORT.md), line 31: "These measurements quantify surface expression on a log₂ scale, distinct from light-evoked signaling."
[^yc]: [Phase 5 performance table](../../results/phase5/rho/performance.csv), line 15: "0.399834919". With YC-001, line 16: 0.421315857. Both rows have `n` = 102.
[^ycrange]: [Phase 5 contrast table](../../results/phase5/rho/contrasts.csv), line 6: "-0.021480938,-0.045863921,0.00201878"
[^organoid]: [Plain-language guide](../../.claude/agents/plain-language-guide.md), line 55, in Portuguese: "Tecido de retina cultivado a partir de células-tronco."
[^clrn1]: [Phase 5 glia report](../phase5/GLIA_RNA.md), line 19: "+1.396". Day 200 is on line 20: −3.045. The unit is log₂.
[^onebatch]: [Phase 5 glia report](../phase5/GLIA_RNA.md), line 11: "The eight libraries, **one per condition and day**"
[^clrnfail]: [Phase 5 continuation, negative results](../phase5/continuation/NEGATIVE_RESULTS.md), line 14: "in USH2A and USH1C contradict the intended direction." The unstable one, G8, is on the same line.
[^shared]: [Phase 5 RNA notes](../phase5/continuation/RNA.md), line 28: "The three 13KO subclones share the four controls."
[^tally]: [Phase 5 continuation](../phase5/continuation/FINAL_REPORT.md), line 25: "The totals are 13 completed, nine partially completed, 12 refuted in the scope tested, 17 inconclusive, nine blocked by data and ten untested." Recounted from the status column of the [inventory](../phase5/continuation/FINAL_STATUS.csv).
[^notrate]: [Phase 5 continuation](../phase5/continuation/FINAL_REPORT.md), line 25: "It's not a success rate."
[^blocked]: [Phase 5 continuation, negative results](../phase5/continuation/NEGATIVE_RESULTS.md), line 22: "No null effect was attributed to inaccessible data."
[^nocure]: [Phase 5 continuation](../phase5/continuation/FINAL_REPORT.md), line 7: "There is no demonstration of cure, clinical efficacy of an intervention or complete recovery of vision."
[^grade]: [Ground rules](../../.claude/skills/retina-ground-rules/SKILL.md), line 17: "Retrospective reanalysis of data collected by others."
