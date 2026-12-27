# Discovery atlas and causal questions

The atlas maps 40 schematic entries at anatomical, cellular, subcellular and molecular scales onto the nine compartments of the [Origins causal map](../origins/CAUSAL_MAP.md). Its 16 relations propose mechanisms with explicit limits. No entry supplies spatial coordinates, estimated rates, fitted parameters or a prediction of visual function.

## How to follow a question

Run this example at the repository root with the [project dependencies](../../README.md) installed.

```python
from retina_discovery.network import build, query

graph = build()
for edge in query(graph, node="G", question="Q12"):
    print(edge["id"], edge["sign"], edge["process"], edge["pmids"])
print(graph["conflicts"])
```

The search returns E12 and E13. Engulfment of viable rods could deplete reserve, whereas removing apoptotic cells could protect neighboring rods. The proposed targets of phagocytosis differ even within degenerating rd10 retina. The useful discriminator is **viability before contact**, paired with debris burden and subsequent function. See the [source comparison](../origins/CONES_TRANSITION.md), [PMID 26139610](https://pubmed.ncbi.nlm.nih.gov/26139610/) and [PMID 31209071](https://pubmed.ncbi.nlm.nih.gov/31209071/).

## Data contract

- `build()` returns JSON-compatible lists named `nodes`, `edges` and `conflicts`. The [atlas](../../manifests/discovery/atlas.csv) supplies node IDs, labels, descriptions and scales. All nodes have `representation="schematic"`. The single-letter IDs correspond to Origins compartments. Only those IDs serve as endpoints in this edition.
- A node's `edges` combines relations touching its compartment with explicitly indexed topics. Its `questions` is the union of questions linked to those relations. These are navigation links. For example, the fovea links to cone questions, yet the cited mouse models have no fovea. The autophagy topic points to a competing explanation for Q11. The evidence for disrupted autophagic flux in rd10 comes from [PMID 25501597](https://pubmed.ncbi.nlm.nih.gov/25501597/), separate from the rd1 channel comparison in E16.
- `query(graph, node=..., question=...)` returns the intersection of the supplied filters. Omit both for all relations. Unknown nodes raise an error. An unmatched question returns an empty list. The search never propagates signs along a path or transfers findings between species.
- Each edge preserves the original source, target, process, context, design, support, counterevidence or caveat, measurement limitations, falsifier and PMIDs. [Origins registry](../../retina_origins/registry.py) checks references against its [source inventory](../../manifests/origins/sources.csv). The [annotations](../../manifests/discovery/links.csv) add possible alternatives and links to the [16 questions](../origins/QUESTIONS.md). These editorial links do not increase the weight of evidence. D01 concerns Q01 and Q08. A failed transfer of bulk transcript ratios does not refute any individual causal edge.
- Every `claim` remains a hypothesis. `confidence` is a qualitative reading of the proposed sign within the specified context. An unknown sign is **unresolved**. A signed association, temporal comparison or explicitly indirect E15 test is **indirect**. Other signed experimental or perturbational proposals have **limited** support because the specific mediator may remain unidentified. These labels carry no numeric probability.

## Integrity and interpretation

`validate(graph)` raises `ValueError` on broken evidence links, unsupported claim upgrades, invalid orientation or malformed metadata. It returns a list of potential conflicts for inspection and does not erase opposing rows. After editing a graph in memory, rerun this check before interpreting it.

1. Opposite signs require matching source, target, process, context and delay. The comparison ignores case and spacing. It cannot resolve synonyms or tell whether two differently described populations overlap.
2. Delay 1 means proposed precedence in a logical step of unspecified duration. Such feedback is allowed. Delay 0 means order remains unresolved and requires sign `?`. A zero-delay cycle within one context flags a circular dependency that would arise if these links were executed as simultaneous instructions. The check reports one witness per affected context. It establishes no physical feedback.
3. The current registry produced no such flags. Individual counterexamples remain attached to the respective proposals. A clean check does not establish mediation, completeness of the literature or a shared mechanism.

Run `python -m unittest discover -s tests/discovery -p test_network.py -v` to check provenance, cross-scale lookup, conflicts, delayed feedback and rejection of unsupported claims.
