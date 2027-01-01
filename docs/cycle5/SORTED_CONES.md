# C5-SORTED/1: cone phototransduction transcripts in sorted cones of rd1 and of wild-type retinas

Exploratory, grade F2. Label: **strain-confounded F2**, whatever the verdict.

The plan (`manifests/cycle5/sorted/plan.json`) was committed before any count of these files was read. This page is printed from the result by the code committed with the plan. It satisfies no requirement of D02, G4 or G6 and changes no state.

Question: In physically sorted cones, are cone phototransduction transcripts lower in cones of an RP model than in wild-type cones, once the other retinal cells are removed by sorting?

Data: 1,000 H2BGFP labeled cones per retina sample were FACS sorted out, and subject for RNA-sequencing. Series GSE161622 and GSE168503, PMID 33847261, [doi:10.7554/eLife.66240](https://doi.org/10.7554/eLife.66240).

- rd1: P21 rd1 control cones 1 to 6 of GSE161622: rd1 on FVB, reporter alone.
- wild type: P21 BALB/c control cones 1 to 6 of GSE168503: wild type, reporter alone.

## Verdict

Verdict of the study, by the rule fixed before any count was read: **LOWER**.
The same rule on the co-primary scale gives: **LOWER**.

A non-significant result is not evidence of no difference.
The groups differ in strain as well as in genotype: rd1 on FVB against BALB/c wild type. A difference between them can come from the strain. These series hold no wild-type FVB cones.

- Primary: Cone phototransduction score: the mean, over Gnat2, Cnga3, Pde6c, Opn1mw, Opn1sw and Guca1b, of the level.
- Co-primary: primary minus identity, for each retina. Identity: The mean, over Arr3 and Rxrg, of the level.
- Level: log2(cpm + 1), with cpm = count x 1,000,000 / total.
- Both scales are reported. Neither replaces the other.

Retinas kept: 6 of 6 rd1 and 6 of 6 wild type.
Excluded by the rules fixed in the plan: none.

| Scale | Mean, rd1 | Mean, wild type | Difference | Exact two-sided p | Assignments | Shifts not rejected at 1/20 | Leave-one-retina-out estimates | By the rule |
|---|---|---|---|---|---|---|---|---|
| Primary | 10.431 | 10.635 | -0.203 | 1/231 (0.0043) | 924 | -0.313 to -0.094 | -0.231 to -0.181, all below zero | **LOWER** |
| Co-primary | +1.010 | +1.296 | -0.286 | 1/462 (0.0022) | 924 | -0.424 to -0.148 | -0.315 to -0.258, all below zero | **LOWER** |

Difference: the first mean minus the second. Smallest p that this design can give: 1/462 (0.0022).

### Each retina

| Sample | Group | Label, well | Assigned counts | Genes detected | Primary | Identity | Co-primary | Rod | Rod minus identity | Excluded |
|---|---|---|---|---|---|---|---|---|---|---|
| GSM4911295 | rd1_P21 | A2-1, F04 | 1589747 | 19655 | 10.567 | 9.540 | +1.026 | 3.103 | -6.437 | no |
| GSM4911296 | rd1_P21 | A2-2, F05 | 2112003 | 20486 | 10.486 | 9.464 | +1.021 | 3.697 | -5.767 | no |
| GSM4911297 | rd1_P21 | A2-3, F06 | 2240616 | 21127 | 10.415 | 9.525 | +0.890 | 3.612 | -5.913 | no |
| GSM4911298 | rd1_P21 | A2-4, F07 | 5203842 | 24553 | 10.371 | 9.249 | +1.122 | 2.957 | -6.292 | no |
| GSM4911299 | rd1_P21 | A2-5, F08 | 5359709 | 23882 | 10.317 | 9.417 | +0.900 | 3.732 | -5.685 | no |
| GSM4911300 | rd1_P21 | A2-6, F09 | 6928174 | 24833 | 10.432 | 9.334 | +1.098 | 3.654 | -5.680 | no |
| GSM5144836 | BALBc_P21 | C-R1, G04 | 1752535 | 20014 | 10.631 | 9.419 | +1.212 | 7.278 | -2.141 | no |
| GSM5144837 | BALBc_P21 | C-R2, G05 | 1723214 | 23458 | 10.734 | 9.488 | +1.246 | 7.409 | -2.078 | no |
| GSM5144838 | BALBc_P21 | C-R3, G06 | 2041271 | 20790 | 10.526 | 9.376 | +1.151 | 7.465 | -1.911 | no |
| GSM5144839 | BALBc_P21 | C-R4, G07 | 2128966 | 29629 | 10.592 | 9.191 | +1.401 | 7.360 | -1.831 | no |
| GSM5144840 | BALBc_P21 | C-R5, G08 | 3181107 | 29401 | 10.699 | 9.263 | +1.436 | 6.834 | -2.430 | no |
| GSM5144841 | BALBc_P21 | C-R6, G09 | 5172156 | 24007 | 10.626 | 9.297 | +1.329 | 7.443 | -1.854 | no |

### Level of each gene in each retina, log2(cpm + 1)

| Sample | Gnat2 | Cnga3 | Pde6c | Opn1mw | Opn1sw | Guca1b | Arr3 | Rxrg | Rho | Gnat1 | Pde6b | Nrl |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| GSM4911295 | 11.311 | 8.313 | 11.762 | 11.618 | 12.867 | 7.529 | 12.788 | 6.292 | 6.197 | 3.623 | 2.593 | 0.000 |
| GSM4911296 | 11.325 | 8.301 | 11.871 | 11.648 | 12.570 | 7.198 | 12.693 | 6.235 | 6.742 | 3.513 | 3.572 | 0.961 |
| GSM4911297 | 11.216 | 8.174 | 11.764 | 11.489 | 12.583 | 7.263 | 12.590 | 6.460 | 5.988 | 3.604 | 3.934 | 0.920 |
| GSM4911298 | 11.228 | 8.026 | 11.799 | 11.643 | 12.394 | 7.137 | 12.463 | 6.035 | 6.236 | 2.157 | 3.181 | 0.254 |
| GSM4911299 | 11.210 | 7.992 | 11.792 | 11.549 | 12.346 | 7.013 | 12.575 | 6.259 | 6.550 | 3.540 | 3.630 | 1.205 |
| GSM4911300 | 11.280 | 8.188 | 11.850 | 11.623 | 12.408 | 7.245 | 12.758 | 5.911 | 6.687 | 3.616 | 3.206 | 1.107 |
| GSM5144836 | 11.993 | 8.207 | 8.801 | 11.709 | 14.726 | 8.350 | 12.319 | 6.519 | 9.190 | 8.387 | 6.796 | 4.738 |
| GSM5144837 | 12.395 | 8.228 | 8.676 | 11.652 | 15.057 | 8.394 | 12.295 | 6.680 | 9.318 | 8.649 | 7.338 | 4.333 |
| GSM5144838 | 12.036 | 8.037 | 8.683 | 11.698 | 14.577 | 8.128 | 12.280 | 6.471 | 9.474 | 8.498 | 7.214 | 4.672 |
| GSM5144839 | 12.332 | 7.910 | 8.420 | 11.597 | 15.162 | 8.129 | 11.589 | 6.793 | 9.181 | 8.938 | 7.450 | 3.870 |
| GSM5144840 | 12.418 | 8.024 | 8.550 | 11.614 | 15.255 | 8.335 | 12.061 | 6.466 | 8.538 | 8.374 | 7.328 | 3.095 |
| GSM5144841 | 12.157 | 8.012 | 8.679 | 11.666 | 14.898 | 8.342 | 12.288 | 6.306 | 9.361 | 8.515 | 7.188 | 4.708 |

### Count of each gene in each retina

| Sample | Gnat2 | Cnga3 | Pde6c | Opn1mw | Opn1sw | Guca1b | Arr3 | Rxrg | Rho | Gnat1 | Pde6b | Nrl |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| GSM4911295 | 4037 | 504 | 5519 | 4995 | 11876 | 292 | 11245 | 123 | 115 | 18 | 8 | 0 |
| GSM4911296 | 5415 | 664 | 7911 | 6778 | 12838 | 308 | 13982 | 157 | 224 | 22 | 23 | 2 |
| GSM4911297 | 5328 | 645 | 7791 | 6437 | 13750 | 342 | 13809 | 195 | 140 | 25 | 32 | 2 |
| GSM4911298 | 12481 | 1351 | 18533 | 16634 | 27994 | 727 | 29379 | 336 | 387 | 18 | 42 | 1 |
| GSM4911299 | 12695 | 1359 | 19002 | 16059 | 27890 | 687 | 32709 | 405 | 497 | 57 | 61 | 7 |
| GSM4911300 | 17218 | 2014 | 25573 | 21839 | 37649 | 1044 | 47972 | 410 | 707 | 78 | 57 | 8 |
| GSM5144836 | 7143 | 516 | 780 | 5866 | 47507 | 570 | 8954 | 159 | 1022 | 585 | 193 | 45 |
| GSM5144837 | 9277 | 515 | 703 | 5543 | 58751 | 578 | 8658 | 175 | 1098 | 690 | 277 | 33 |
| GSM5144838 | 8572 | 534 | 837 | 6779 | 49882 | 569 | 10152 | 179 | 1450 | 736 | 301 | 50 |
| GSM5144839 | 10976 | 510 | 727 | 6593 | 78067 | 594 | 6555 | 234 | 1234 | 1042 | 370 | 29 |
| GSM5144840 | 17406 | 825 | 1189 | 9971 | 124419 | 1024 | 13590 | 278 | 1179 | 1052 | 508 | 24 |
| GSM5144841 | 23614 | 1330 | 2115 | 16799 | 157960 | 1673 | 25857 | 404 | 3396 | 1887 | 749 | 130 |

### Without one retina

| Left out | Group | Primary difference | Co-primary difference |
|---|---|---|---|
| GSM4911295 | case | -0.231 | -0.289 |
| GSM4911296 | case | -0.214 | -0.288 |
| GSM4911297 | case | -0.200 | -0.262 |
| GSM4911298 | case | -0.191 | -0.309 |
| GSM4911299 | case | -0.181 | -0.264 |
| GSM4911300 | case | -0.204 | -0.304 |
| GSM5144836 | control | -0.204 | -0.303 |
| GSM5144837 | control | -0.184 | -0.296 |
| GSM5144838 | control | -0.225 | -0.315 |
| GSM5144839 | control | -0.212 | -0.265 |
| GSM5144840 | control | -0.190 | -0.258 |
| GSM5144841 | control | -0.205 | -0.279 |

### Each gene between the groups

Twelve tests, no correction, no verdict.

| Gene | Set | Mean level, rd1 | Mean level, wild type | Difference | Exact two-sided p |
|---|---|---|---|---|---|
| Gnat2 | cone_phototransduction | 11.262 | 12.222 | -0.960 | 1/462 (0.0022) |
| Cnga3 | cone_phototransduction | 8.166 | 8.070 | +0.096 | 7/33 (0.2121) |
| Pde6c | cone_phototransduction | 11.806 | 8.635 | +3.172 | 1/462 (0.0022) |
| Opn1mw | cone_phototransduction | 11.595 | 11.656 | -0.061 | 19/231 (0.0823) |
| Opn1sw | cone_phototransduction | 12.528 | 14.946 | -2.418 | 1/462 (0.0022) |
| Guca1b | cone_phototransduction | 7.231 | 8.280 | -1.049 | 1/462 (0.0022) |
| Arr3 | cone_identity | 12.645 | 12.139 | +0.506 | 1/462 (0.0022) |
| Rxrg | cone_identity | 6.199 | 6.539 | -0.340 | 1/231 (0.0043) |
| Rho | rod | 6.400 | 9.177 | -2.777 | 1/462 (0.0022) |
| Gnat1 | rod | 3.342 | 8.560 | -5.218 | 1/462 (0.0022) |
| Pde6b | rod | 3.353 | 7.219 | -3.866 | 1/462 (0.0022) |
| Nrl | rod | 0.741 | 4.236 | -3.495 | 1/462 (0.0022) |

### Quality scores between the groups

| Score | Mean, rd1 | Mean, wild type | Difference | Exact two-sided p |
|---|---|---|---|---|
| identity | +9.422 | +9.339 | +0.083 | 5/22 (0.2273) |
| rod | +3.459 | +7.298 | -3.839 | 1/462 (0.0022) |
| rod_minus_identity | -5.963 | -2.041 | -3.922 | 1/462 (0.0022) |

### Readings outside the verdict

None of these enters the verdict.

Every retina, whatever the exclusion rules say:

| Scale | Mean, rd1 | Mean, wild type | Difference | Exact two-sided p | Assignments | Shifts not rejected at 1/20 | Leave-one-retina-out estimates | By the rule |
|---|---|---|---|---|---|---|---|---|
| Primary | 10.431 | 10.635 | -0.203 | 1/231 (0.0043) | 924 | -0.313 to -0.094 | -0.231 to -0.181, all below zero | LOWER |
| Co-primary | +1.010 | +1.296 | -0.286 | 1/462 (0.0022) | 924 | -0.424 to -0.148 | -0.315 to -0.258, all below zero | LOWER |

One outcome gene left out:

| Left out | Primary difference | Exact two-sided p | Co-primary difference | Exact two-sided p |
|---|---|---|---|---|
| Gnat2 | -0.052 | 139/462 (0.3009) | -0.135 | 1/22 (0.0455) |
| Cnga3 | -0.263 | 1/462 (0.0022) | -0.346 | 1/462 (0.0022) |
| Pde6c | -0.878 | 1/462 (0.0022) | -0.961 | 1/462 (0.0022) |
| Opn1mw | -0.232 | 1/231 (0.0043) | -0.315 | 1/462 (0.0022) |
| Opn1sw | +0.240 | 1/462 (0.0022) | +0.157 | 4/231 (0.0173) |
| Guca1b | -0.034 | 193/462 (0.4177) | -0.117 | 1/11 (0.0909) |

If the retinas of one group were the two eyes of half as many mice, for every way to pair them:

| Group paired | Scale | Mice | Pairings | Assignments | Smallest p possible | Smallest p | Largest p | Pairings with p below 1/20 |
|---|---|---|---|---|---|---|---|---|
| rd1 | primary | 3 | 15 | 84 | 1/42 (0.0238) | 1/42 (0.0238) | 1/42 (0.0238) | 15 |
| rd1 | co_primary | 3 | 15 | 84 | 1/42 (0.0238) | 1/42 (0.0238) | 1/42 (0.0238) | 15 |
| wild type | primary | 3 | 15 | 84 | 1/42 (0.0238) | 1/42 (0.0238) | 1/21 (0.0476) | 15 |
| wild type | co_primary | 3 | 15 | 84 | 1/42 (0.0238) | 1/42 (0.0238) | 1/42 (0.0238) | 15 |

## Descriptive contrast: P90 Rho-/- against P35 C57BL/6J

- P90 Rho-/-: P90 Rho-/- control cones 1 to 4 of GSE161622.
- P35 C57BL/6J: P35 C57BL/6J control cones 1 to 3 of GSE168503.

The smallest attainable two-sided p is 2/35, above 1/20. Age, strain and genotype all differ between the groups. The numbers are reported. No verdict is given.

Retinas kept: 4 of 4 P90 Rho-/- and 3 of 3 P35 C57BL/6J.
Excluded by the rules fixed in the plan: none.

| Scale | Mean, P90 Rho-/- | Mean, P35 C57BL/6J | Difference | Exact two-sided p | Assignments | Shifts not rejected at 1/20 | Leave-one-retina-out estimates | By the rule |
|---|---|---|---|---|---|---|---|---|
| Primary | 9.873 | 11.493 | -1.620 | 2/35 (0.0571) | 35 | none: the design cannot reject | -1.788 to -1.447, all below zero | no verdict |
| Co-primary | +0.756 | +1.509 | -0.753 | 2/35 (0.0571) | 35 | none: the design cannot reject | -0.877 to -0.683, all below zero | no verdict |

Difference: the first mean minus the second. Smallest p that this design can give: 2/35 (0.0571).

### Each retina

| Sample | Group | Label, well | Assigned counts | Genes detected | Primary | Identity | Co-primary | Rod | Rod minus identity | Excluded |
|---|---|---|---|---|---|---|---|---|---|---|
| GSM4911304 | RhoKO_P90 | J-R1, G05 | 4410111 | 24227 | 9.856 | 9.218 | +0.637 | 3.492 | -5.727 | no |
| GSM4911305 | RhoKO_P90 | J-R2, G06 | 3537996 | 23490 | 10.202 | 9.656 | +0.546 | 3.528 | -6.128 | no |
| GSM4911306 | RhoKO_P90 | J-R3, G07 | 4255674 | 25745 | 9.608 | 8.482 | +1.126 | 2.979 | -5.502 | no |
| GSM4911307 | RhoKO_P90 | J-R4, G08 | 4165391 | 29826 | 9.827 | 9.114 | +0.713 | 4.414 | -4.700 | no |
| GSM5144848 | C57BL6J_P35 | H1-R1, D11 | 2437910 | 21679 | 11.485 | 9.944 | +1.541 | 10.611 | +0.667 | no |
| GSM5144849 | C57BL6J_P35 | H1-R3, E01 | 3444285 | 24000 | 11.156 | 9.603 | +1.553 | 6.383 | -3.220 | no |
| GSM5144850 | C57BL6J_P35 | H1-R4, E02 | 3605375 | 20688 | 11.838 | 10.405 | +1.433 | 7.433 | -2.972 | no |

### Level of each gene in each retina, log2(cpm + 1)

| Sample | Gnat2 | Cnga3 | Pde6c | Opn1mw | Opn1sw | Guca1b | Arr3 | Rxrg | Rho | Gnat1 | Pde6b | Nrl |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| GSM4911304 | 11.273 | 7.718 | 9.192 | 11.776 | 12.056 | 7.120 | 12.416 | 6.021 | 0.749 | 6.026 | 5.297 | 1.896 |
| GSM4911305 | 11.940 | 7.709 | 9.000 | 12.286 | 12.570 | 7.709 | 12.861 | 6.451 | 2.225 | 6.330 | 5.557 | 0.000 |
| GSM4911306 | 10.478 | 7.620 | 10.048 | 11.419 | 11.328 | 6.757 | 11.608 | 5.356 | 0.304 | 5.878 | 4.615 | 1.121 |
| GSM4911307 | 11.310 | 7.994 | 9.221 | 11.942 | 11.308 | 7.190 | 12.326 | 5.903 | 1.956 | 7.426 | 5.369 | 2.903 |
| GSM5144848 | 12.573 | 7.845 | 11.198 | 12.631 | 14.928 | 9.736 | 12.976 | 6.911 | 12.939 | 11.541 | 10.474 | 7.491 |
| GSM5144849 | 12.262 | 8.162 | 11.035 | 12.663 | 14.161 | 8.654 | 12.764 | 6.442 | 8.230 | 7.740 | 6.327 | 3.236 |
| GSM5144850 | 12.989 | 8.416 | 11.396 | 13.057 | 15.605 | 9.564 | 13.409 | 7.402 | 9.412 | 8.916 | 7.177 | 4.229 |

### Count of each gene in each retina

| Sample | Gnat2 | Cnga3 | Pde6c | Opn1mw | Opn1sw | Guca1b | Arr3 | Rxrg | Rho | Gnat1 | Pde6b | Nrl |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| GSM4911304 | 10909 | 924 | 2575 | 15460 | 18774 | 609 | 24093 | 282 | 3 | 283 | 169 | 12 |
| GSM4911305 | 13893 | 737 | 1808 | 17666 | 21505 | 737 | 26314 | 306 | 13 | 281 | 163 | 0 |
| GSM4911306 | 6065 | 833 | 4501 | 11649 | 10938 | 456 | 13281 | 170 | 1 | 246 | 100 | 5 |
| GSM4911307 | 10572 | 1058 | 2481 | 16381 | 10554 | 604 | 21376 | 245 | 12 | 712 | 168 | 27 |
| GSM5144848 | 14848 | 558 | 5725 | 15460 | 76020 | 2076 | 19645 | 291 | 19143 | 7263 | 3465 | 436 |
| GSM5144849 | 16917 | 983 | 7222 | 22331 | 63091 | 1384 | 23962 | 296 | 1031 | 733 | 273 | 29 |
| GSM5144850 | 29315 | 1228 | 9715 | 30717 | 179710 | 2726 | 39202 | 606 | 2452 | 1738 | 518 | 64 |

### Without one retina

| Left out | Group | Primary difference | Co-primary difference |
|---|---|---|---|
| GSM4911304 | case | -1.614 | -0.714 |
| GSM4911305 | case | -1.729 | -0.683 |
| GSM4911306 | case | -1.531 | -0.877 |
| GSM4911307 | case | -1.604 | -0.739 |
| GSM5144848 | control | -1.624 | -0.737 |
| GSM5144849 | control | -1.788 | -0.731 |
| GSM5144850 | control | -1.447 | -0.791 |

### Each gene between the groups

Twelve tests, no correction, no verdict.

| Gene | Set | Mean level, P90 Rho-/- | Mean level, P35 C57BL/6J | Difference | Exact two-sided p |
|---|---|---|---|---|---|
| Gnat2 | cone_phototransduction | 11.250 | 12.608 | -1.358 | 2/35 (0.0571) |
| Cnga3 | cone_phototransduction | 7.760 | 8.141 | -0.380 | 4/35 (0.1143) |
| Pde6c | cone_phototransduction | 9.365 | 11.210 | -1.845 | 2/35 (0.0571) |
| Opn1mw | cone_phototransduction | 11.856 | 12.783 | -0.928 | 2/35 (0.0571) |
| Opn1sw | cone_phototransduction | 11.815 | 14.898 | -3.083 | 2/35 (0.0571) |
| Guca1b | cone_phototransduction | 7.194 | 9.318 | -2.124 | 2/35 (0.0571) |
| Arr3 | cone_identity | 12.303 | 13.050 | -0.747 | 4/35 (0.1143) |
| Rxrg | cone_identity | 5.933 | 6.918 | -0.986 | 4/35 (0.1143) |
| Rho | rod | 1.309 | 10.194 | -8.885 | 2/35 (0.0571) |
| Gnat1 | rod | 6.415 | 9.399 | -2.984 | 2/35 (0.0571) |
| Pde6b | rod | 5.209 | 7.992 | -2.783 | 2/35 (0.0571) |
| Nrl | rod | 1.480 | 4.985 | -3.505 | 2/35 (0.0571) |

### Quality scores between the groups

| Score | Mean, P90 Rho-/- | Mean, P35 C57BL/6J | Difference | Exact two-sided p |
|---|---|---|---|---|
| identity | +9.118 | +9.984 | -0.866 | 4/35 (0.1143) |
| rod | +3.603 | +8.143 | -4.539 | 2/35 (0.0571) |
| rod_minus_identity | -5.514 | -1.841 | -3.673 | 2/35 (0.0571) |

### Readings outside the verdict

None of these enters the verdict.

Every retina, whatever the exclusion rules say:

| Scale | Mean, P90 Rho-/- | Mean, P35 C57BL/6J | Difference | Exact two-sided p | Assignments | Shifts not rejected at 1/20 | Leave-one-retina-out estimates | By the rule |
|---|---|---|---|---|---|---|---|---|
| Primary | 9.873 | 11.493 | -1.620 | 2/35 (0.0571) | 35 | none: the design cannot reject | -1.788 to -1.447, all below zero | no verdict |
| Co-primary | +0.756 | +1.509 | -0.753 | 2/35 (0.0571) | 35 | none: the design cannot reject | -0.877 to -0.683, all below zero | no verdict |

One outcome gene left out:

| Left out | Primary difference | Exact two-sided p | Co-primary difference | Exact two-sided p |
|---|---|---|---|---|
| Gnat2 | -1.672 | 2/35 (0.0571) | -0.805 | 2/35 (0.0571) |
| Cnga3 | -1.867 | 2/35 (0.0571) | -1.001 | 2/35 (0.0571) |
| Pde6c | -1.575 | 2/35 (0.0571) | -0.708 | 2/35 (0.0571) |
| Opn1mw | -1.758 | 2/35 (0.0571) | -0.891 | 2/35 (0.0571) |
| Opn1sw | -1.327 | 2/35 (0.0571) | -0.460 | 4/35 (0.1143) |
| Guca1b | -1.519 | 2/35 (0.0571) | -0.652 | 2/35 (0.0571) |

If the retinas of one group were the two eyes of half as many mice, for every way to pair them:

| Group paired | Scale | Mice | Pairings | Assignments | Smallest p possible | Smallest p | Largest p | Pairings with p below 1/20 |
|---|---|---|---|---|---|---|---|---|
| P90 Rho-/- | primary | 2 | 3 | 10 | 1/5 (0.2000) | 1/5 (0.2000) | 1/5 (0.2000) | 0 |
| P90 Rho-/- | co_primary | 2 | 3 | 10 | 1/5 (0.2000) | 1/5 (0.2000) | 1/5 (0.2000) | 0 |
| P35 C57BL/6J | primary | not paired: an odd number of retinas | | | | | | |
| P35 C57BL/6J | co_primary | not paired: an odd number of retinas | | | | | | |

## What each verdict means

- `LOWER`: The primary score is lower in rd1 (difference of means below zero), the two-sided p is below 1/20, every leave-one-retina-out estimate stays below zero, and the difference on the co-primary scale is below zero as well.
- `NOT_LOWER`: The rd1 mean of the primary score is not lower: the difference of means is zero or above.
- `INDETERMINATE`: Anything else. Each failed condition is named: P_NOT_BELOW_ALPHA, LEAVE_ONE_OUT_CHANGES_SIGN, OTHER_SCALE_NOT_LOWER, or INFEASIBLE.

The rule applied to the primary score of rd1_P21_vs_BALBc_P21. The same rule with the two scales exchanged is reported for the co-primary scale. Both are reported. Neither replaces the other. The result is labelled 'strain-confounded F2' whatever the verdict.

Exclusion rules, fixed with the plan:

- `LIBRARY_BELOW_MINIMUM`: The total of assigned counts is below 500,000. At that total one count is 2 counts per million. The paper states about 6 million reads per sample, so a smaller library is a failed one.
- `CONE_IDENTITY_NOT_DETECTED`: Arr3 or Rxrg has fewer than 10 counts. Such a sample is not read as cones, and its co-primary value would rest on an empty denominator.
- `ROD_ABOVE_CONE_IDENTITY`: The rod score is more than one log2 unit above the identity score: the rod markers read at more than twice the level of the cone identity genes.

## Limits

- The groups differ in strain as well as in genotype: rd1 on FVB against BALB/c wild type. A difference between them can come from the strain. These series hold no wild-type FVB cones.
- rd1 is not rd10 and is not P23H. Nothing here carries over to another model, and nothing to people.
- Cone degeneration is under way in rd1 at P21. Lower transcripts at that age do not show a state that comes before cone death, and say nothing about whether it can be reversed.
- Possible batch between series. The groups sit in two GEO series submitted 111 days apart. The file headers name one run for all twelve files, but the day of dissection and of sorting is not reported, and two strains cannot share a litter.
- FACS purity is not reported for these samples. Other cells and loose RNA can be carried into a sort, and differently in a retina that has lost its rods. The rod score and the identity score of each retina are reported.
- Sorted cones are cones that took up the virus and still expressed the reporter. In rd1 they are surviving cones and need not be a fair sample of all cones.
- The unit is the retina and animal linkage is not reported. If two retinas of a group came from one mouse, 924 assignments overstate the evidence. The pairing reading bounds this.
- Counts per million are shares of a library. The co-primary scale removes a shift of the whole library only in so far as Arr3 and Rxrg are stable between the groups. If they fall in rd1 cones, the co-primary difference is pulled toward zero.
- Guca1b is described as expressed in rods as well. If so, rod carry-over into a wild-type sort would raise it there. The reading without Guca1b is reported.
- Opn1sw and Opn1mw vary across the mouse retina. The part of the retina that the injection reached is not reported, so the mix of cone types can differ between sorts.
- A transcript level is not a protein level, a structure or a function.
- Six retinas per group from one laboratory and one experiment. The rule gives one verdict; every other number is descriptive.
- A non-significant result is not evidence of no difference.

## After the run

Written on 2027-01-01, after the counts were read. It is no part of the plan.

Deviations from the plan: none.

**What the token says.** The rule fixed in the plan returns `LOWER` on the primary score and `LOWER` when the two scales are exchanged. The difference is small: -0.203 log2 units on the primary score (rd1 10.431, wild type 10.635; a ratio near 0.87 on the geometric mean of CPM + 1) and -0.286 on the co-primary scale. Every leave-one-retina-out estimate keeps the sign on both scales, and every way of pairing the retinas of one group into three mice keeps p below 1/20 on both scales. The token is the output of that rule on the gene list fixed in the plan. It does not say that each gene of the cascade is lower, and it does not separate genotype from strain. The label stays 'strain-confounded F2'.

**The score is a net of opposite gene differences.** These numbers are the sensitivity readings that the plan placed outside the verdict. Four of the six outcome genes are lower in rd1 and two are higher: Gnat2 -0.960, Cnga3 +0.096, Pde6c +3.172, Opn1mw -0.061, Opn1sw -2.418, Guca1b -1.049 (log2 units; exact two-sided p 1/462 for Gnat2, Pde6c, Opn1sw and Guca1b, 7/33 for Cnga3, 19/231 for Opn1mw; twelve gene tests, no correction). The two largest differences have opposite signs and each is more than ten times the difference of the score. Without Opn1sw the primary difference is +0.240 (p 1/462) and the co-primary +0.157 (p 4/231): the sign turns. Without Gnat2 the primary difference is -0.052 (p 139/462), without Guca1b -0.034 (p 193/462), without Pde6c -0.878 (p 1/462). The sign of the score depends on which genes are in the list. The list was fixed before any count was read and was not changed.

**Rod transcripts in the sorted samples.** No retina met an exclusion rule. The rod score is lower in the rd1 sorts than in the wild-type sorts (3.459 against 7.298; difference -3.839, p 1/462). Rod minus identity runs from -6.437 to -5.680 in rd1 and from -2.430 to -1.831 in wild type, below the line of +1.0 in every retina. The wild-type sorts therefore carry more rod RNA than the rd1 sorts. The cone identity score does not differ between the groups (+0.083, p 5/22). As the limits say, Guca1b is described as expressed in rods as well; no source was checked for that, before the run or after it. If it is so, part of the Guca1b difference (-1.049) can come from rod RNA in the wild-type sorts, and these data cannot assign it to cones.

**Descriptive contrast, no verdict.** P90 Rho-/- (4 retinas) against P35 C57BL/6J (3 retinas): primary score 9.873 against 11.493, difference -1.620; co-primary +0.756 against +1.509, difference -0.753; exact two-sided p 2/35 on both, the smallest value that 35 assignments allow, which is above 1/20. No verdict is given, as the plan says. The groups differ in age, in background and in series as well as in genotype. The identity score is itself lower in the Rho-/- group (-0.866, p 4/35). One wild-type retina (GSM5144848) has rod minus identity +0.667, below the line of +1.0, and was kept.

**Post hoc comparison of the two contrasts (exploratory, no test).** Read from the per-gene means already stored in the result. Nothing was recomputed, and the plan does not ask for this comparison. Gnat2, Opn1mw, Opn1sw and Guca1b are lower in the RP group in both contrasts (main: -0.960, -0.061, -2.418, -1.049; descriptive: -1.358, -0.928, -3.083, -2.124). Pde6c and Cnga3 change sign (main: +3.172 and +0.096; descriptive: -1.845 and -0.380). The mean level of Pde6c is 8.635 in BALB/c at P21 and 11.210 in C57BL/6J at P35, a difference of 2.575 between the two wild-type groups, against 11.806 in rd1 and 9.365 in Rho-/-. The mean level of Opn1sw is 14.946 and 14.898 in the two wild-type groups and 12.528 and 11.815 in the two RP groups. The four groups differ from one another in strain, age, model and series, so this comparison supports no conclusion. It shows where a strain-matched control would say most: Pde6c.

**A record of the repository that this run outdates.** `manifests/cycle5/COHORT_ELIGIBILITY.csv` lists GSE161622 with `outcomes_opened` = `no`. That was true when the table was written. Since 2027-01-01 the counts of ten control samples of GSE161622 (six rd1, four Rho-/-) and of nine control samples of GSE168503 have been read here. The table is a frozen record and was not edited; this note is the record of the change. GSE168503 is not a row of that table. The Txnip-treated samples of both series were not read.

## Novelty

No claim of novelty is made.

- Lower phototransduction transcripts in the cone clusters of RP models in single-cell data, with Gnat2, Opn1sw, Opn1mw and Guca1b named for rd10 at P21 (PMID 35413909, PMID 34799683, PMID 42990930). Label: **reported before**.
- Decline of cone opsin mRNA in rd1 whole retina relative to wild type, by quantitative PCR from P14 to P90 (PMID 31481030). Label: **reported before**.
- A retina-level contrast of physically sorted cones, rd1 against wild type, on a cone phototransduction score. Label: **unknown**.
- Higher Pde6c in sorted cones of rd1 on FVB than of BALB/c at P21, and a Pde6c level that differs between the two wild-type groups. Label: **unknown**.

The sorted-cone contrast is labelled `unknown` because a narrow search found no such report, and a narrow search cannot show that none exists. No record among the 44 from PubMed, no project among the 59 from the catalogue and no page from the two web queries reports a sorted or purified cone transcriptome that compares an RP model with wild type. Three limits of the search keep the label there. First, the PubMed queries read titles and abstracts: none of them returned the paper whose data are analysed here (PMID 33847261), whose abstract does not mention sorting or sequencing, so a comparison reported only in a full text, a figure or a supplement would be missed in the same way. Second, full-text search in PMC and in Europe PMC and the GEO DataSets search were refused by the network policy of this session. Third, the catalogue search depends on the words that submitters chose and covers only projects whose text names the retina or a photoreceptor. The records behind the two labels `reported before` are among the closest records below.

| Source | Query | Date | Status | Matched | Returned |
|---|---|---|---|---|---|
| PubMed, through the connected PubMed tool | `(cones[Title/Abstract] OR "cone photoreceptors"[Title/Abstract]) AND (sorted[Title/Abstract] OR FACS[Title/Abstract] OR "flow cytometry"[Title/Abstract] OR purified[Title/Abstract] OR "laser capture"[Title/Abstract]) AND (transcriptome[Title/Abstract] OR "RNA-seq"[Title/Abstract] OR "RNA sequencing"[Title/Abstract] OR microarray[Title/Abstract]) AND (rd1[Title/Abstract] OR rd10[Title/Abstract] OR "retinitis pigmentosa"[Title/Abstract] OR "retinal degeneration"[Title/Abstract])` | 2027-01-01 | run | 2 | 2 |
| PubMed, through the connected PubMed tool | `(cone[Title/Abstract] OR cones[Title/Abstract]) AND (sorted[Title/Abstract] OR FACS[Title/Abstract] OR purified[Title/Abstract] OR isolated[Title/Abstract] OR enriched[Title/Abstract]) AND ("gene expression"[Title/Abstract] OR transcriptome[Title/Abstract] OR transcriptomic[Title/Abstract] OR "RNA-seq"[Title/Abstract] OR "RNA sequencing"[Title/Abstract] OR microarray[Title/Abstract]) AND (rd1[Title/Abstract] OR rd10[Title/Abstract] OR P23H[Title/Abstract] OR "Rho-/-"[Title/Abstract] OR "retinitis pigmentosa"[Title/Abstract]) AND (mouse[Title/Abstract] OR mice[Title/Abstract])` | 2027-01-01 | run | 13 | 13 |
| PubMed, through the connected PubMed tool | `rd1[Title/Abstract] AND (cone[Title/Abstract] OR cones[Title/Abstract]) AND (opsin[Title/Abstract] OR phototransduction[Title/Abstract]) AND (mRNA[Title/Abstract] OR transcript[Title/Abstract] OR transcripts[Title/Abstract] OR "gene expression"[Title/Abstract] OR downregulation[Title/Abstract] OR "down-regulation"[Title/Abstract])` | 2027-01-01 | run | 4 | 4 |
| PubMed, through the connected PubMed tool | `("retinitis pigmentosa"[Title/Abstract] OR rd1[Title/Abstract] OR rd10[Title/Abstract] OR P23H[Title/Abstract]) AND (cone[Title/Abstract] OR cones[Title/Abstract]) AND ("single-cell"[Title/Abstract] OR "single cell"[Title/Abstract] OR "single-nucleus"[Title/Abstract]) AND (transcriptome[Title/Abstract] OR transcriptomic[Title/Abstract] OR transcriptomics[Title/Abstract] OR "RNA sequencing"[Title/Abstract] OR "RNA-seq"[Title/Abstract])` | 2027-01-01 | run | 22 | 22 |
| PubMed, through the connected PubMed tool | `Cepko CL[Author] AND (cone[Title/Abstract] OR cones[Title/Abstract]) AND ("retinitis pigmentosa"[Title/Abstract] OR rd1[Title/Abstract]) AND ("RNA-seq"[Title/Abstract] OR "RNA sequencing"[Title/Abstract] OR transcriptome[Title/Abstract] OR transcriptional[Title/Abstract] OR sequencing[Title/Abstract] OR transcripts[Title/Abstract])` | 2027-01-01 | run | 3 | 3 |
| PubMed, through the connected PubMed tool | `("cone photoreceptors"[Title/Abstract] OR cones[Title/Abstract]) AND (rd1[Title/Abstract] OR rd10[Title/Abstract]) AND ("RNA-seq"[Title/Abstract] OR "RNA sequencing"[Title/Abstract] OR transcriptome[Title/Abstract] OR transcriptomic[Title/Abstract] OR microarray[Title/Abstract])` | 2027-01-01 | run | 7 | 7 |
| PubMed, through the connected PubMed tool | `Pde6c[Title/Abstract] AND ("BALB/c"[Title/Abstract] OR BALB[Title/Abstract] OR strain[Title/Abstract] OR strains[Title/Abstract])` | 2027-01-01 | run | 1 | 1 |
| NCBI BioProject catalogue, local copy (GEO side) | `title, name or description names cone, cones or cone photoreceptor AND one of sort, FACS, flow cytometr, purif, isolat, enrich, laser, dissociat, reporter, GFP` | 2027-01-01 | run | 59 | 59 |
| Web search, general index | `FACS sorted cones rd1 versus wild-type RNA-seq cone phototransduction genes Opn1sw Gnat2 Pde6c downregulated "sorted cones"` | 2027-01-01 | run | 10 | 10 |
| Web search, general index | `transcriptome of purified cone photoreceptors from retinitis pigmentosa mouse model compared with wild-type cones (rd1 OR rd10 OR Rho knockout) flow-sorted cones RNA sequencing differential expression` | 2027-01-01 | run | 10 | 10 |
| GEO DataSets, NCBI E-utilities (esearch, db=gds) | `sorted cones retinitis pigmentosa transcriptome` | 2027-01-01 | blocked | not available | not available |
| PMC full text, NCBI E-utilities (esearch, db=pmc) | `sorted cones retinitis pigmentosa transcriptome` | 2027-01-01 | blocked | not available | not available |
| Europe PMC full text (REST search) | `sorted cones retinitis pigmentosa transcriptome` | 2027-01-01 | blocked | not available | not available |

- PubMed, through the connected PubMed tool, `(cones[Title/Abstract] OR "cone photoreceptors"[Title/Abstract]) AND (sorted[Title/Abstract] OR FACS[Title/Abstract] OR "flow cytometry"[Title/Abstract] OR purified[Title/Abstract] OR "laser capture"[Title/Abstract]) AND (transcriptome[Title/Abstract] OR "RNA-seq"[Title/Abstract] OR "RNA sequencing"[Title/Abstract] OR microarray[Title/Abstract]) AND (rd1[Title/Abstract] OR rd10[Title/Abstract] OR "retinitis pigmentosa"[Title/Abstract] OR "retinal degeneration"[Title/Abstract])`: Neither record is a cone transcriptome in an RP model: PMID 41354961 (organoid photoreceptor precursors sorted for transplantation) and PMID 35401812 (microglia in degenerating rat retina).
- PubMed, through the connected PubMed tool, `(cone[Title/Abstract] OR cones[Title/Abstract]) AND (sorted[Title/Abstract] OR FACS[Title/Abstract] OR purified[Title/Abstract] OR isolated[Title/Abstract] OR enriched[Title/Abstract]) AND ("gene expression"[Title/Abstract] OR transcriptome[Title/Abstract] OR transcriptomic[Title/Abstract] OR "RNA-seq"[Title/Abstract] OR "RNA sequencing"[Title/Abstract] OR microarray[Title/Abstract]) AND (rd1[Title/Abstract] OR rd10[Title/Abstract] OR P23H[Title/Abstract] OR "Rho-/-"[Title/Abstract] OR "retinitis pigmentosa"[Title/Abstract]) AND (mouse[Title/Abstract] OR mice[Title/Abstract])`: PubMed read "Rho-/-" as "rho". None of the 13 is a sorted or purified cone transcriptome comparing an RP model with wild type. Nearest by design: PMID 15326104 (rd1 whole retina) and PMID 26908598 (cone-enriched Nrl-/- retina).
- PubMed, through the connected PubMed tool, `rd1[Title/Abstract] AND (cone[Title/Abstract] OR cones[Title/Abstract]) AND (opsin[Title/Abstract] OR phototransduction[Title/Abstract]) AND (mRNA[Title/Abstract] OR transcript[Title/Abstract] OR transcripts[Title/Abstract] OR "gene expression"[Title/Abstract] OR downregulation[Title/Abstract] OR "down-regulation"[Title/Abstract])`: PMID 22674725, 19493169, 16849425 and 26283863. None reports transcript levels of isolated cones.
- PubMed, through the connected PubMed tool, `("retinitis pigmentosa"[Title/Abstract] OR rd1[Title/Abstract] OR rd10[Title/Abstract] OR P23H[Title/Abstract]) AND (cone[Title/Abstract] OR cones[Title/Abstract]) AND ("single-cell"[Title/Abstract] OR "single cell"[Title/Abstract] OR "single-nucleus"[Title/Abstract]) AND (transcriptome[Title/Abstract] OR transcriptomic[Title/Abstract] OR transcriptomics[Title/Abstract] OR "RNA sequencing"[Title/Abstract] OR "RNA-seq"[Title/Abstract])`: Includes the context records PMID 35413909 and PMID 34799683, the rd1 single-cell study PMID 36293024 and the cone metabolism study PMID 37656622. All 22 are single-cell studies read by cluster, reviews or other designs. None sorts cones for a retina-level contrast.
- PubMed, through the connected PubMed tool, `Cepko CL[Author] AND (cone[Title/Abstract] OR cones[Title/Abstract]) AND ("retinitis pigmentosa"[Title/Abstract] OR rd1[Title/Abstract]) AND ("RNA-seq"[Title/Abstract] OR "RNA sequencing"[Title/Abstract] OR transcriptome[Title/Abstract] OR transcriptional[Title/Abstract] OR sequencing[Title/Abstract] OR transcripts[Title/Abstract])`: The laboratory of the source paper: PMID 31036641, 33491671 and 22665967. The query did not return the source paper itself (PMID 33847261).
- PubMed, through the connected PubMed tool, `("cone photoreceptors"[Title/Abstract] OR cones[Title/Abstract]) AND (rd1[Title/Abstract] OR rd10[Title/Abstract]) AND ("RNA-seq"[Title/Abstract] OR "RNA sequencing"[Title/Abstract] OR transcriptome[Title/Abstract] OR transcriptomic[Title/Abstract] OR microarray[Title/Abstract])`: Two records not seen in the earlier queries, PMID 15372100 and PMID 42183349. Neither is a cone transcriptome.
- PubMed, through the connected PubMed tool, `Pde6c[Title/Abstract] AND ("BALB/c"[Title/Abstract] OR BALB[Title/Abstract] OR strain[Title/Abstract] OR strains[Title/Abstract])`: Asked after the run, because Pde6c is the gene that differs most between the groups. The one record, PMID 24456169, is about human fibroblasts. This single query found no report of a strain difference in Pde6c; it cannot show that there is none.
- NCBI BioProject catalogue, local copy (GEO side), `title, name or description names cone, cones or cone photoreceptor AND one of sort, FACS, flow cytometr, purif, isolat, enrich, laser, dissociat, reporter, GFP`: Searched in the 2,597 mouse projects whose text names the retina or a photoreceptor, out of 1,157,255 packages of bioproject.xml from ftp.ncbi.nlm.nih.gov (file of 2026-12-31, sha256 1d1f83f8d6b4dbb68aaf2aa8cadfb1e5430b688a8780f85523a2d0e3d6861a7c). 22 of the 59 also carry a degeneration term. All 59 titles and ten descriptions were read. Most titles describe other designs: development, wild-type cell types, other mutants, whole retina. Besides the two series analysed here, four series of sorted cones connected with a degeneration were followed up in the design fields of their GEO series matrices: GSE22338 (12 arrays of FACS-isolated cones of C3H rd1 mice at 110, 165 and 220 days, all rd1), GSE141601 (6 libraries of cones sorted from rd1TN-XL retinal explants, TSA against DMSO, all rd1), GSE186612 (5 libraries of CAR+ cells sorted from central and peripheral retina at P30, strain CD1, no genotype field) and GSE195895 (single cells of sorted cones of the cone-disease model Pde6c cpfl1, treated against untreated). None has an RP arm beside a wild-type arm. One more project, GSE288930, sequences single cones of wild type and of two cone-disease models (Cnga3-/- and Pde6c cpfl1) at P12; these are not RP models.
- Web search, general index, `FACS sorted cones rd1 versus wild-type RNA-seq cone phototransduction genes Opn1sw Gnat2 Pde6c downregulated "sorted cones"`: The tool reports no total: matched is the number of links returned. It led to the open texts of PMID 36293024 and PMID 31481030 (see the closest records). Other links: a mirror of the GEO record of GSE168503; PMID 28256534, 29422031, 30096325 and 34343570, which are not about cone transcriptomes in RP models (two judged by abstract, two by title); and one thesis on a host that this session cannot reach, not read.
- Web search, general index, `transcriptome of purified cone photoreceptors from retinitis pigmentosa mouse model compared with wild-type cones (rd1 OR rd10 OR Rho knockout) flow-sorted cones RNA sequencing differential expression`: The tool reports no total: matched is the number of links returned. It returned the context records PMID 35413909 and PMID 34799683, then PMID 26908598, 35315776, 32960171, 32313077 and 25489233, and one study of developing wild-type cones (PMC6607928, title only). Judged by title or abstract, none compares sorted cones of an RP model with wild type.
- GEO DataSets, NCBI E-utilities (esearch, db=gds), `sorted cones retinitis pigmentosa transcriptome`: BLOCK. The network policy of this session refuses the host eutils.ncbi.nlm.nih.gov: the proxy answered connect_rejected, HTTP 403, on 2027-01-01 at 04:58 UTC. The catalogue search above stands in for it in part.
- PMC full text, NCBI E-utilities (esearch, db=pmc), `sorted cones retinitis pigmentosa transcriptome`: BLOCK. Same host and same refusal, 2027-01-01 at 04:58 UTC. No full-text search was run.
- Europe PMC full text (REST search), `sorted cones retinitis pigmentosa transcriptome`: BLOCK. The network policy of this session refuses the host www.ebi.ac.uk: connect_rejected, HTTP 403, on 2027-01-01 at 04:58 UTC.

Records read: Titles and abstracts of the 44 distinct PubMed records behind the 52 hits of the seven queries. Titles and abstracts of nine more records reached by identifier or through the web queries (PMID 33847261, 19060896, 20576849, 33159184, 35315776, 31481030, 28256534, 29422031 and 42990930, the last without an abstract in PubMed). Five open full texts, searched by pattern and read in part, none in full: PMC8081528 (source paper), PMC13734888, PMC9603353, PMC6720080 and PMC8940176. The opening lines of four other open texts, to identify them (PMID 30096325, 34343570, 32960171, 25489233). 59 catalogue titles, ten catalogue descriptions and the design fields of four GEO series. No figure, supplement or source-data file of any paper was read.

Closest records:

- Xue Y, et al. eLife 2021;10:e66240. PMID 33847261, [doi:10.7554/eLife.66240](https://doi.org/10.7554/eLife.66240). Source of both series. In its open text (PMC8081528) the RNA-seq contrasts found by pattern search are Txnip against control within a strain. No contrast of rd1 control cones with BALB/c control cones on cascade genes was found in the matching sentences. Its figures, source data and supplements were not read, so such a contrast there is not excluded.
- Karademir D, et al. BMC Biol 2022;20(1):86. PMID 35413909, [doi:10.1186/s12915-022-01280-9](https://doi.org/10.1186/s12915-022-01280-9). Droplet single-cell RNA-seq of rd10 retina at P21. Row KAR-06 of `manifests/cycle5/measures/CONE_MEASURES.csv` holds the verified sentence: 'Several genes involved in phototransduction (Gnat2, Opn1sw, Opn1mw, Guca1b, Pde6g, Pdc) were downregulated in rd10 cones prior to the onset of their degeneration'. Read by cluster, not in sorted cones; another model.
- Tomita Y, et al. Exp Mol Med 2021;53(11):1748-1758. PMID 34799683, [doi:10.1038/s12276-021-00693-w](https://doi.org/10.1038/s12276-021-00693-w). Single-cell transcriptomics of P23H mice against wild-type littermates. Abstract: 'a significant decrease in the expression of genes associated with phototransduction, the inner/outer segment, photoreceptor cell cilium, and photoreceptor development in both rod and cone clusters'. Read by cluster; another model.
- Negueruela S, Di Guida M, Brandi P, Banfi S. Genes Dis 2027;14(3):102241. PMID 42990930, [doi:10.1016/j.gendis.2026.102241](https://doi.org/10.1016/j.gendis.2026.102241). Single-cell transcriptomics of rd10 and RHO-P347S at three stages, with public AdipoR1-/- and rd1 data. Open text (PMC13734888): in cones 'phototransduction genes such as Guca1b and Gnb1 were down-regulated', and 'Enrichment analysis revealed progressive loss of cone phototransduction pathways'. For rd1 only P17 entered the cone analysis. Read by cluster.
- Chen Y, et al. Int J Mol Sci 2022;23:12170. PMID 36293024, [doi:10.3390/ijms232012170](https://doi.org/10.3390/ijms232012170). Single-cell RNA-seq of rd1 and wild-type retina at P11, P13 and P17. Open text (PMC9603353): 'the pathways most altered in cones were related to visual perception, retinal development, phototransduction, and synaptic functions'; Pde6h 'highly up-regulated in cones at P13'; Cnga3 and Cngb3 'both down-regulated at P11 and P17'. The nearest record for rd1 cones: read by cluster, at earlier ages, on other genes than the six of this plan.
- Narayan DS, et al. BMC Neurosci 2019;20(1):46. PMID 31481030, [doi:10.1186/s12868-019-0528-2](https://doi.org/10.1186/s12868-019-0528-2). Quantitative PCR of whole Rd1 retina from P14 to P90. Open text (PMC6720080): 'the levels of both S-opsin and M/L-opsin mRNAs decreased in a relatively linear fashion from P14 until P90, at which point each mRNA was 16% of the WT level'. Whole retina, so the loss of cones and the loss of transcript in each cone are not separated.
- Busskamp V, et al. Science 2010;329(5990):413-7. PMID 20576849, [doi:10.1126/science.1190897](https://doi.org/10.1126/science.1190897). GEO series GSE22338: arrays of FACS-isolated cones from C3H rd1 retinas at 110, 165 and 220 days. Sorted RP cones with no wild-type arm in the series.
- Samardzija M, et al. Cell Death Differ 2021;28(4):1317-1332. PMID 33159184, [doi:10.1038/s41418-020-00653-3](https://doi.org/10.1038/s41418-020-00653-3). GEO series GSE141601: RNA-seq of cones sorted from rd1TN-XL retinal explants, TSA against DMSO. Sorted RP cones with no wild-type arm in the series.
- Amamoto R, Wallick GK, Cepko CL. eLife 2022;11:e76389. PMID 35315776, [doi:10.7554/eLife.76389](https://doi.org/10.7554/eLife.76389). GEO series GSE186612: RNA-seq of CAR+ cells sorted from central and peripheral retina. Open text (PMC8940176): the tissues came from 'CD1 (non-degenerating strain)' and the sequencing was done on CD1 mice, 'not rd1'. Sorted wild-type cones with no RP arm.
- Hackam AS, et al. Invest Ophthalmol Vis Sci 2004;45(9):2929-42. PMID 15326104, [doi:10.1167/iovs.03-1184](https://doi.org/10.1167/iovs.03-1184). Custom microarray of rd1 whole retina against age-matched controls at P14, P35 and P50 (abstract). Whole retina.
- Rao KN, et al. Hum Mol Genet 2016;25(7):1345-56. PMID 26908598, [doi:10.1093/hmg/ddw017](https://doi.org/10.1093/hmg/ddw017). Transcriptome of the cone-enriched Nrl-/- retina with and without Rpgr (abstract). A cone-rich whole retina, not sorted cones, and not rd1 against wild type.
- Lee SJ, et al. Cell Rep 2023;42:113054. PMID 37656622, [doi:10.1016/j.celrep.2023.113054](https://doi.org/10.1016/j.celrep.2023.113054). Single-cell RNA sequencing of photoreceptor transcriptomes in RP, read for the metabolic genes of S and L/M cones (abstract). The abstract names no model and no contrast on the cascade. Full text not read.
- Punzo C, Kornacker K, Cepko CL. Nat Neurosci 2009;12:44-52. PMID 19060896, [doi:10.1038/nn.2234](https://doi.org/10.1038/nn.2234). Cited by the source paper for lower cone opsin protein in RP cones. Abstract: four mouse models with mutations in rod-specific genes, and changes in the insulin/mTOR pathway during the period of cone death. Abstract only.

## Not checked

- Full-text search in PMC and in Europe PMC, and the GEO DataSets search: refused by the network policy of this session. ArrayExpress, BioStudies and other archives were not searched.
- Preprint servers. The connected bioRxiv tool has no keyword search.
- Figures, source data and supplements of the source paper (PMID 33847261), and the authors' own tables of differential expression in the two series, which the plan leaves unopened.
- Full texts of the search records, apart from the pattern searches named above. The thesis returned by the first web query was not reachable.
- Whether sorted cones of a strain-matched wild type exist in any archive: FVB without rd1, or rd1 on the BALB/c background.
- Strain differences in cone gene expression among FVB, BALB/c and C57BL/6J, beyond one PubMed query on Pde6c.
- Whether two retinas of a group came from one mouse. The series records do not say.
- Protein, cell counts, structure and function. These are transcript counts only.
- The Txnip-treated samples of both series: excluded by design and not read.
- GSE281959 and PRJNA1565336, with GSE355465 that the screen lists under it: held for the owner and not opened.
- An independent reimplementation. The result was computed twice by the same code, byte for byte equal; no second code base was written.

## Records

- Plan: `manifests/cycle5/sorted/plan.json`, sha256 `88c2c111a41b1856d362eb7addca858f3f212b5f1b9039cebca0eb77acd3add4`
- Result: `manifests/cycle5/sorted/result.json`
- Code and tests: `retina_cycle5/sorted_cones.py`, `tests/cycle5/test_sorted_cones.py`
- Inventory: `manifests/cycle5/sorted/sorted.sha256`
- Files read: 19 per-sample count files, each checked against its pinned size and sha256 before it was parsed. Pins: the `samples` of the plan.
