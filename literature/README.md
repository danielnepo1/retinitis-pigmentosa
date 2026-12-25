# How to read the bibliographic index

The base [start](../data/publications.csv) It has 18,829 PMIDs. A [expansion](index.csv) copper 8,635 PMIDs, of which 1,295 They were already at the base. The PMID union has **26,169 records**. An article may belong to various themes. The [16 filters](queries.tsv) They've recovered 8,627 Different PMIDs. A [Directed selection](selection.txt) records 52 readings, eight out of the thematic filters. The field `base_original` allows only to attach 7,340 New lines.

A PMID is a bibliographic record. It may represent review, protocol, early publication, letter, animal study or follow-up article. There are 146 records classified as preprints in the union. For example, the [preprint](https://pubmed.ncbi.nlm.nih.gov/40671803/) and [later article](https://pubmed.ncbi.nlm.nih.gov/41992230/) on STAT3 do not constitute two replications. The 20 publications that were shown as depicted were excluded from textual analysis and from the new curatorship. Indicators can change.

## Search for symbols and limits

Dos 26,149 remaining records, 22,792 they had abstract text in the analyzed field. We look for HGNC symbols in uppercases, with alphanumeric borders, and old or alternative forms of at least four characters that do not collide with another symbol or alias. We found it. 10.770 gene pairs–PMID ed 7,725 documents. In 7,473 even the term appeared only in the summary. There are mentions for 175 of the 184 genes. [Correspondence table](mentions.csv)

The search loses spellings such as protein names, abbreviations and mouse symbols with another capitalization. It can confuse common acronyms with genes. In [94 pairs within the hypotheses](../cross-study-analysis/pairs.csv), 70 were left without joint mention. The pair RHO and SARM1 illustrates a known failure. One [article that examines both](https://pubmed.ncbi.nlm.nih.gov/32312889/) speaks in “rhodopsin” and “rho”, so that only SARM1 It's on the countdown. Absence of joint mention does not prove originality. A joint mention also shows no interaction.

## Coverage and rights

The titles and identifiers point to the sources. The abstracts used for indexing are outside the repository. There was no full reading or judgment of risk of bias of all records. Searching doesn't cover all bases and languages. The hypotheses are a narrative synthesis directed. [NLM Terms](https://www.nlm.nih.gov/databases/download/terms_and_conditions.html) · [Initial basis method](../docs/method.md) · [Reproduction](../validation/README.md)
