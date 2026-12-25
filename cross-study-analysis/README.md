# Connections between data and hypotheses

## Overlay between diseases

We compared Ensembl identifiers of the first 250 and the first 100 targets associated with each disease in the [Open Targets](https://platform.opentargets.org/). The Jaccard index is the intersection divided by the union. Consult [3,000 records](../other-diseases/targets.csv) and [exact list of genes](overlap.csv).

| RP Comparator | Common between 250 | Jaccard between 250 | Common in 100 |
|---|---:|---:|---:|
| Stargardt | 88 | 0.214 | 41 |
| Congenital Amaurosis of Leber | 78 | 0.185 | 32 |
| Usher | 70 | 0.163 | 22 |
| Leber's hereditary optic neuropathy | 55 | 0.124 | 17 |
| Bardet-Biedl | 54 | 0.121 | 19 |
| Age-related macular degeneration | 29 | 0.062 | 6 |
| Glaucoma | 6 | 0.012 | 1 |
| Diabetic retinopathy | 5 | 0.010 | 0 |
| Amyotrophic lateral sclerosis | 3 | 0.006 | 1 |
| Alzheimer's | 1 | 0.002 | 0 |
| Parkinson's | 1 | 0.002 | 0 |

Sharing annotated genes may reflect clinical overlap, ontology, research volume and common sources. The base score can gather distinct types of evidence. We did not calculate significance for ordered dependent lists. The case of diabetic retinopathy shows why not use the overlap as an absolute filter. Even with zero among the top 100, the articles on TXNIP raise a question about cellular identity.

## Biological pathways

We start from the 96 symbols with causal annotation in the Orphanet selection. The program compares each pathway from 10 to 500 genes to the universe of symbols available in the collection, using the top tail of the hypergeometric distribution. We set the p values by Benjamini–Hochberg in each entire collection, including empty intersections. [All 2,837 tests](pathways.csv)

| Reactome Collection | Universe | Mapped RP Genes | Tracks tested | q < 0.05 | Cilium | Phototransduction |
|---|---:|---:|---:|---:|---:|---:|
| Enrichr 2022 | 10.489 | 52 | 1,431 | 15 | 16 | 13 |
| MSigDB 2025.1 | 11,369 | 57 | 1,406 | 12 | 17 | 14 |

The assembly of the cilium and phototransduction appear in the first two positions, in reverse order. In the first collection, we expected about 0.92 and 0.49 genes, respectively, under this reference model. Recurrence recovers known biology. The collections use versions of the same source, so they are not independent replications. Almost half of the list was not mapped in each collection. Retina genes well studied, previous selection of the list, nested pathways and historical symbols influence the results. We used both secondary distributions because it was not possible to directly consult Reactome export.

## Read network

The [253 knots](nodes.csv) and [393 links](edges.csv) They're a list of typical adjacencies. The key is the type followed by the vertical bar character and the label. Import origin and destination as text. Relationships record the curatorship. A substance linked to a question can be a counterexample. No edge implies direct pharmacological action.

A [organoid screening](screening.csv) and [sensitivity analysis](../gene-expression/README.md) They test if signs repeat in other models. The [pairs of symbols](pairs.csv) The Commission has also adopted a proposal for a Regulation on the application of the [search limits](../literature/README.md). The [Total edition](counts.json) allow you to check the numbers without opening the panel.
