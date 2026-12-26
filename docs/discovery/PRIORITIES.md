# Which missing observations should we seek first?

All six follow-ups are **blocked** until the required data, permissions, controls and study design are verified. Their scores rank the search for evidence. A high score gives no authorization to run an experiment. P1–P5 identify the next observations in [Origins](../origins/PROTOCOLS.md). Their [earlier analyses](../origins/SCIENTIFIC_REPORT.md) keep their original conclusions.

| ID | Score | Reason to seek these data |
|---|---:|---|
| D02 | 30 | The [failed transfer](RESULT.md) leaves composition and regulation indistinguishable. A second independent measurement separates the two [in the idealized model](DESIGN.md). Seek new animals with regional counts and cell-resolved RNA. |
| P4 | 29 | Paired flux and redox measurements could challenge the exchange hypothesis. Separated tissues cannot identify net transport. |
| P3 | 28 | Local cone function and three candidate mediators could distinguish competing explanations. Matching regions and stages across modalities adds complexity. |
| P1 | 27 | The active pigment control makes sufficiency testable. Assays in different preparations leave shared measurement biases unresolved. Chen S02 remains unavailable. |
| P2 | 26 | Formation and shedding both affect disc counts. Discriminating their timing needs measurements before maturation. |
| P5 | 26 | A same-cell recovery record could challenge a shared injury threshold. Peak marker proportions leave reversibility unresolved. |

## Scoring convention

The [planner](../../retina_discovery/priorities.py) follows the [Lab convention](../../retina_lab/analysis/planner.py) of ordinal editorial judgments. Each factor ranges from 0 (no credit) to 3 (strongest priority). Sum ten factors, giving **triple weight** to falsifiability and information. Break ties by identifier. Scores are sensitive to those judgments. Reducing D02 information by one point moves P4 ahead.

* Plausibility rates biological coherence. Evidence rates the relevance and quality of prior observations. Uncertainty rewards unresolved alternatives that a measurement could distinguish.
* Originality receives zero throughout because novelty has not been assessed. Relevance rates proximity to the RP question. Translation rates connection to functional endpoints without assigning clinical benefit.
* Falsifiability rewards a clear observation against a mechanism. Information rewards separation of rivals. These are qualitative ratings without estimated probabilities or measured information gain.
* Feasibility receives zero throughout because the required matched data have not been verified. Computational economy reverses expected analysis burden. Compact assay tables receive more credit than multimodal tracking. This is a relative judgment without a runtime or financial estimate.

## Draft a hypothesis

`propose("E09")` links the [RdCVF relation](../origins/CAUSAL_MAP.md) to its first curated question, Q06. The draft preserves the biological context, PMIDs, alternative, supporting and contrary evidence, and falsifier. The question supplies candidate observables. Their availability and suitability require review. Drafts remain unregistered and untested. Before testing, specify units, controls, repeatability, quantitative predictions, margins and a fresh independent reserve.

~~~sh
python -c 'from retina_discovery.priorities import rank, propose; print(rank()); print(propose("E09"))'
python -m unittest discover -s tests/discovery -p test_priorities.py -v
~~~
