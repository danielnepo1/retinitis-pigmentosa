# Human rhodopsin · structural context for E01 and E02

[5W0P](https://www.rcsb.org/structure/5W0P) is an engineered crystal structure of rhodopsin bound to visual arrestin, determined by X-ray diffraction at **3.01 Å resolution**. Chain A includes an endolysin fusion, human rhodopsin and mouse arrestin. The [trace](../../manifests/discovery/rho.json) retains 331 RHO Cα positions. The nominal resolution applies to the structure as a whole. Three decimal places preserve deposited coordinates without implying equivalent local accuracy.

**Residue 23 is proline.** Its Cα is at (−45.053, 15.535, 201.118) Å in the deposited frame. This locates the human reference residue near the N-terminus. The structure contains no P23H substitution. It cannot establish the effect of that variant on folding, trafficking, signaling or recovery. The P23H mouse RNA study [D01](PROTOCOL.md) measures a different endpoint. No coordinates entered that prediction.

## Selection and rendering

`retina_discovery.structure.load()` checks the local trace SHA-256 and returns `pdb`, `chain`, `description` and `points`. Each point is `[position, one-letter residue, x, y, z]` with one-based [P08100](https://www.uniprot.org/uniprotkb/P08100/entry) numbering and coordinates in ångströms. Draw lines only between consecutive positions. No points are imputed.

The extractor reuses the [Phase 3](../../mathematical-patterns/proteins/rho.py) residue codes and the retained positions in the [Phase 4 matrix](../../results/phase4/rho/matrix.csv). A nonempty `contacts_5W0P`, even zero, marks a retained position. Only chain A `ATOM` records for Cα with the matching reference residue are eligible.

- Phase 3 omitted position 1 by design and excluded engineered substitutions N2C, E113Q, M257Y and N282C.
- The trace omits unavailable coordinates at 325–329 and 344–348. The latter tail is numbered 1990–1994 in chain A. Phosphorylated Thr336 and Ser338 have `HETATM` records outside the selection.
- Tests recover all per-position contact counts and [1,168 pairs](../../mathematical-patterns/proteins/contacts.csv) separated by more than six positions and at most 10 Å. This is a geometric check. The [Origins hypotheses](../origins/CAUSAL_MAP.md) about delivery, assembly and recovery remain open.

## Reproduction and rights

Run from the project root with the Matrix dependencies. Keep the [PDB original](https://files.rcsb.org/download/5W0P.pdb) outside Git. The extractor checks the Phase 3 [source receipt](../../mathematical-patterns/proteins/sources.tsv) before reading coordinates and writes JSON to standard output. A new release with a different checksum requires review.

~~~sh
curl -fsS https://files.rcsb.org/download/5W0P.pdb -o ../5W0P.pdb
python -m retina_discovery.structure ../5W0P.pdb | cmp - manifests/discovery/rho.json
python -m unittest discover -s tests/discovery -p test_structure.py
~~~

Zhou XE et al., [PDB 5W0P](https://doi.org/10.2210/pdb5W0P/pdb), [Cell 170 (2017), PMID 28753425](https://doi.org/10.1016/j.cell.2017.07.002). The [PDB archive data policy](https://www.rcsb.org/pages/policies) applies [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/) to the deposited data. This extract filters coordinates and changes their encoding. No article figures or publisher text are included.
