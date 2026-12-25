# Mutacional atlas of pigmentosa retinitis

**96 genes consulted, 73 with at least one variant in the strict cut, 46 with comparable amino acid substitutions and eight with at least ten pairs for spatial tests.** The absence of eligible records may reflect nomenclature, technology, coverage or selection rules. The list follows the cut-off of ORPHA 791's causal genes. [project catalog](../mechanisms/genes.csv). The exclusion of the two candidates is specific to this analysis.

[Consult RP variants](rp.csv) · [Gene coverage](coverage.csv) · [Comparators](gnomad.csv) · [Standards and tests](../mathematical-patterns/README.md)

## From public to peer base

| Step | Quantity | Unit and criterion |
|---|---:|---|
| ClinVar GRCh38 | 98,166 | Variation identifiers with at least one symbol from the list. |
| Univocal allocation by symbol | 97,404 | 762 entries involving more than one gene are excluded. It includes all phenotypes. |
| Pathogenic or probably pathogenic (P/LP) | 15,405 | ClinVar aggregate classification, still without filter per RP. |
| RP wide | 4,086 | P/LP of germinal origin and at least one P/LP submission contributor whose phenotype is reported includes the expression “retinitis pigmentosa”. |
| RP strict | 2,700 | Sub-assembly with at least one of these submissions with informed criteria, review of experts or guideline, without multiple conditions separators in the text. |
| Replacement of a base (SNV) | 1,620 | There are also 663 deletions, 224 duplications, 93 microsatellites and 100 other changes in the strict cut. |
| SNV with mapped codon | 1,228 | 735 introduces a halt, 481 changes the amino acid, eight alters the beginning and four are synonymous. |
| Main Comparison | 480 | Of the 481 missense variants, one of CLRN1 was without eligible reference in the pairing. |

**The filter is textual.** A variant may have other indications or have been classified with the help of functional and computational data. The filter may lose diagnoses described as Usher's syndrome, rhods and cones dystrophy or by another designation. Several submissions for the same variant count once. A variation ID does not identify an independent person, family or mutational event. Two DNA changes can produce the same protein substitution. There is no information on retinal mutation chronology, family segregation, trans alleles or prevalence in the population.

## What's in each file

- [coverage.csv](coverage.csv) shows funnel by gene, transcribed and atlas group. In general, there is a 34,415 benign or probably benign variants, 40,209 uncertain and 5,777 conflicted. Other classifications also exist.
- [variants.csv](variants.csv) retains 50,303 lines for auditing P/LP, benign or probably benign and records with submission P/LP contributor who quotes RP. The column `rp` uses exclusive categories. To recover the broad group, include also the strict lines. `scv_rp` contains the identifiers of the selected submissions. The other clinical fields come from the aggregate classification. The catalog changes with time.
- [rp.csv](rp.csv) adds alternative and total allele count evaluated in gnomAD v4 exomas with approved filters and positive AC, when there is exact coincidence of chromosome, position and alleles. There's 1,333 coincidences. **Empty field is given unavailable.** Alleles with more than ten bases are omitted in the CSV. `inicio` and `fim` They come from ClinVar, `pos_vcf` follows the VCF representation. Use the link of each record to check details.
- [gnomad.csv](gnomad.csv) records the results of the consultations of 96 genes, hashes, availability of identical sequence in UniProt and totals for six pairings. [pairs.csv](../mathematical-patterns/dna/pairs.csv) contains the pairs themselves. The reference ID uses the genomic key in gnomAD or Variation ID in the benign panel.

## References and limits

We use GRCh38 and [MANE Select](https://www.ncbi.nlm.nih.gov/refseq/MANE/) v1.5, with HGNC as key. SAXO6 corresponds to the old MDM1. For 91 encoding transcripts, we reconstructed the coding sequence from RNA and exons, checked the stopping lengths and codon and checked the reference base of each mapped SNV. Eight incompatibilities in the general search were left with no effect annotation. In negative tape, the exchange is complemented in the direction of the transcript. Protein, exon, and coding sequence positions begin at 1. Five nuclear RNAs do not receive artificial translation.

We use a gene transcript. The reconstruction does not solve retina-specific isoforms, difficult repetitive regions such as RPGR ORF15, alternative transcripts, splicing effects or the consequence of structural variants. The file keeps these variants when eligible. The power of substitution tests is particularly limited to genes dominated by deletions, duplications or stopping mutations.

Public sources consulted for this edition of December 24, 2026. [ClinVar](https://www.ncbi.nlm.nih.gov/clinvar/) and MANE have [files and SHA-256](sources.csv). [UniProt](https://www.uniprot.org/) It's got [Versions and SHA-256](uniprot.csv). We thank the [gnomAD consortium and participating studies](https://gnomad.broadinstitute.org/about) the aggregates made available. The selection of controls and their limitations are in the [statistical method](../mathematical-patterns/README.md).

### CpG at the edges

We use the [UCSC genome hg38](https://hgdownload.soe.ucsc.edu/goldenPath/hg38/bigZips/hg38.2bit) to check all coding bases and recover the 2,702 contexts that include a coding sequence edge or exon. These [trinucleotides](boundaries.csv) they follow the gene orientation and include the adjacent genomic base, even when it is intronic. The preliminary version treated absent contexts as absence of CpG. Correction was applied to all published calculations. Alternative panels that require 3, 5 or 7 bases within the same exon continue to exclude incompatible edges. The twoBit file of April 30, 2015 has SHA-256 `1f67aaa17a77b327738fe750ab37430a85dddf73c7d9189385ad1839259acec0`.

## Reproduction from sources

Run from the root with Python 3.12. The copy of the fonts is in a sister folder called `fase3cache`- Out of Git. The ClinVar tables are big. If the files in the current URLs change, the program stops the extraction. To repeat the exact edition, use files with registered hashes. APIs can also change. Check the hashes per gene before replacing a set of results. The main tests run without these calls using the frozen pairs.

```sh
python3 mutation-atlas/sources.py
python3 mutation-atlas/atlas.py
python3 mutation-atlas/domains.py
python3 mutation-atlas/population.py
python3 mutation-atlas/boundaries.py
python3 mutation-atlas/pairs.py
```
