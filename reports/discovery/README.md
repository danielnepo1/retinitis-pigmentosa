# Retina Discovery · Research reports

[Study guide](../../docs/discovery/README.md) · [Current checkpoint](../../docs/discovery/CYCLE2.md) · [Code](../../retina_discovery) · [Evidence records](../../manifests/discovery) · [Tests](../../tests/discovery)

## Cycle 02 · RNA within captured photoreceptor classes

**[Relatório em português (PDF)](cycle-02/Relatorio-Ciclo2.pdf)** · [Painel offline (HTML)](cycle-02/Retina-Discovery.html) · [Dados agregados (JSON)](cycle-02/discovery.json) · [Revisões](cycle-02/REVISOES.md) · [Registro de testes](cycle-02/verificacao.log)

Download the HTML using GitHub's **Download raw file** control and open it locally with JavaScript enabled. It includes the aggregate dossier. The literature links need a network connection. In a running Matrix instance, open **Discovery → Cell RNA** to compare analysis rules or **Composition** to inspect the missing measurements.

| Investigation | Evidence and outcome | Records |
|---|---|---|
| D01 · Transfer from rd10 to P23H | Retrospective F2. The predicted advantage over zero was REFUTED in this comparison. | [Protocol](../../docs/discovery/PROTOCOL.md) · [Result](../../docs/discovery/RESULT.md) · [Review](../../docs/discovery/REVIEW.md) |
| D01-E1 · Marker families | Post hoc F2. The direct age comparison remained uncertain. | [Bulk RNA analysis](../../docs/discovery/HETEROGENEITY.md) |
| D02 · Cell composition | PROPOSED. Acquisition is BLOCKED pending matched measurements. Synthetic F1 model, clinical_n = 0. | [Data requirements](../../docs/discovery/COMPOSITION.md) · [Sources](../../manifests/discovery/eligibility.json) |
| D03 · Photoreceptor RNA | Exploratory F2 in mice. The rod panel was lower across checks. Strict filtering left insufficient cone captures. | [Protocol](../../docs/discovery/D03_PROTOCOL.md) · [Results and replay](../../docs/discovery/CYCLE2.md) |
| D03-E1 · Opposing markers | Post hoc F2. Excluding every opposing marker left no WT cone captures. The origin of the signal remains unresolved. | [Analysis](../../docs/discovery/SELECTIVITY.md) · [Aggregate](../../manifests/discovery/selectivity.json) |

![Cell RNA view with contrasts by gene and a warning about the cone labels](cycle-02/painel.png)

## Reproduction

The [verification log](cycle-02/verificacao.log) and [review notes](cycle-02/REVISOES.md) refer to the scientific code and data through cycle two. This directory adds reading copies. The analyses use group summaries from public mouse studies. Repeating the calculations on the same inputs does not establish biological replication, visual recovery or clinical efficacy.

After installing the [unified dependencies](../../ENGLISH_EDITION.md), run from the repository root

~~~sh
sha256sum -c reports/discovery/cycle-02/SHA256SUMS
python -m retina_discovery panel | cmp - reports/discovery/cycle-02/discovery.json
python -m retina_discovery verify
python -m unittest discover -s tests/discovery
~~~

The panel comparison applies to this edition. For a fresh calculation, follow the [GEO input instructions](../../docs/discovery/CYCLE2.md#reproduce-and-inspect). Keep original measurements outside Git. See [NOTICE](../../NOTICE), [documentation terms](../../LICENSE-DOCS) and the [font license](cycle-02/inter-LICENSE.txt).
