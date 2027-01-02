# Cycle 6 in plain language

This page is for a reader who is not a vision scientist. It describes mouse and cell-culture data collected by other groups and a computer simulation. It is not medical advice.

## Alive is not the same as seeing

A cone is the retinal cell used for daylight and colour vision. In retinitis pigmentosa, cones can stay alive for a long time after rods die.
Keeping a cone alive and keeping its ability to answer to light are two different things, and a study can measure one without the other:

| | The cone answers to light | The cone does not answer |
|---|---|---|
| The cone is alive | function preserved | alive but silent: the case where recovery would be conceivable |
| The cone is gone | not possible | loss |

A count of cells says which row. Only a measure of the light response says which column. In the data read here, no animal is documented with both.

## 1. What we learned from existing data

- One cone gene (Gnat2, part of the chain that turns light into a signal) has lower RNA in 8 of 10 comparisons. RNA is the message, not the working protein. None of the data read here holds the light response of the same cones, so this does not show that they see less.
- A common correction for "fewer cells" depends heavily on which genes are used as the yardstick: in 6 of 7 comparisons most of the change came from the yardstick itself.
- A gene sometimes described as compensating (Pde6c) goes up mainly when the two groups of mice are different strains. Two healthy groups of different strain and age differ by a similar amount. It should not be called compensation on these data.
- Across the seven papers and this project's own readings (six models), no pair of cone measures is documented in the same animal (0 of 90 possible pairs; for 8 the link between the two measures is not stated). The order of events was pieced together from different animals.
- No study among those read shows a cone that stopped answering and then answered again. Recovery windows: none can be estimated. This is a gap in measurement, not proof that recovery is impossible.
- An earlier cycle of this repository recorded one paper (PMID 36977418, not re-read here) in which some badly damaged cones of the rd10 mouse still answered to light. That is residual function, not recovery, and it is not yet merged into the atlas.

## 2. What could be shown only in the simulator

- An average can fall by more than half with no cell changing, just because the mix of cells changed (84 to 36 in the worked example). The Explorer lets you move the numbers.
- "Every cell expresses less" and "the mix of cells changed" can produce exactly the same table. The correction rule cannot tell them apart; it gave the same answer for both in about 95 of 100 simulated tables.
- Losing half of the cones and halving the answer of every cone give the same total signal.

The simulator tests the reasoning. It adds no biological evidence.

## 3. What still needs paired data, formal access or a physical experiment

- The light response and the RNA of the same cones. This is the measurement that would test whether the gene signal is linked to function.
- A count of cones and a cone-specific response in the same animals over time. This is what a recovery window needs.
- Healthy cones from the same strain as the mutant mice, to tell strain from disease.
- The separate files of each mouse in one public dataset; the deposit holds only the merged file. A request is drafted and was not sent.
- A reading of this work by someone who did not write it.

## What is new and what is not

- Agrees with published work: lower cone phototransduction RNA in the rd10 mouse. One of our readings uses that paper's own data, so it is not a replication.
- Added to this repository in this cycle (no statement about the literature): the split of the correction into two steps, the gene-by-gene trace in sorted cones, the atlas of what is not found measured together in the papers read.
- Could be a contribution, not yet judged: the methodological point about the yardstick (article proposal B, an internal draft). Nearby published work exists.
- Prior work not verified: two items have the label UNKNOWN after a limited search. That label means "not found in PubMed and Europe PMC", nothing more.

Nothing here has been tested in people.
