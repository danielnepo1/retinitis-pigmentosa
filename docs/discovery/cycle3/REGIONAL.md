# D04 / C3-R1 · How far can regional mixture move the ratio?

**F2 descriptive, exposed reference.** [Aramaki et al.](https://pubmed.ncbi.nlm.nih.gov/36454759/)
[methods](https://pmc.ncbi.nlm.nih.gov/articles/PMC9894165/), [GSE203481](https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE203481)
(PRJNA840925), [plan](REGIONAL_PROTOCOL.md#L1) and [result and input hashes](../../../manifests/discovery/cycle3/regional.json#L1).
The expected two-region answer came from the requester. Added checks address cell influence and
operational opsin strata. No test was reserved.

The 438 SOFT records include eight non-RNA records. The other 430 titles match CSV columns after
removing their description suffix. GEO processing lists HiSeq 3000, whereas the article reports
HiSeq 2500 for RNA sequencing. The instrument difference is unresolved. It does not affect arithmetic
on these released CPM values. Despite a tab-delimited description, the file uses commas.
All 48 P21 control columns matched tissue and title, with no expression exclusions.
Individually picked fluorescent cones, SMART-Seq v4 CPM, mm10. SOFT uses Mus taxid 10088,
C57BL/6 and Trb2Cre-het:Ai6. The article describes mixed-background crosses and developmental groups
representing at least three mice. Cell–mouse assignments, exact n, regional overlap and animal weights
remain unknown. Do not assume these reporter controls are unmodified WT or strain matched to D03.

| Region | Cells | Gnat2 | Cnga3 | Pde6c | L |
|---|---:|---:|---:|---:|---:|
| Inferior | 24 | 7628.0600 | 287.5009 | 1887.3369 | 3.372321 |
| Superior | 24 | 7294.7862 | 256.8520 | 1684.5396 | 3.471184 |

Cell-weighted arithmetic means in CPM. No missing observations among the five selected genes.
Cnga3 was zero in five cells per region. All other selected values were positive. Keep zeros before
averaging. Logging individual cells would change the question and discard observations.

For inferior means (g,c,p) and superior-minus-inferior increments (u,v,z), take
L(w) = log₂(g+uw) − ½[log₂(c+vw)+log₂(p+zw)]. Its derivative on the positive domain has the sign of
(2ucp−vgp−zgc) + w[u(vp+zc)−2vzg]. The quadratic terms cancel. Check both endpoints, any root
strictly inside and the constant case. Here L increases with no interior root. The full span is
**0.09886306647 log₂**. The ratio grid agrees within 2×10⁻¹⁵. Only decreasing superior weight
moves toward a negative shift. Dividing the span by |−0.961819| gives 0.10279 for scale only.
It is neither a disease fraction nor a calibration of CPM against droplet UMI pseudobulk.

## Added sensitivity to composition within regions

Omitting one capture at a time gives spans from **0.002976 to 0.195741**. These are influence diagnostics,
without a sampling interpretation. The two fixed profiles alone appear insufficient under the model.
Treating this point estimate as a population bound would be unwarranted.

Each region yielded two groups of 12 by within-region rank of Opn1mw/(Opn1mw+Opn1sw).
Group L in inferior low/high and superior low/high order was 3.4595, 3.3147, 3.5848 and 3.3688.
All convex mixtures span **0.270135**, about 2.73 times the simple span. Divide c and p by positive g.
A mixture maps into the convex hull of (c/g,p/g) with weights proportional to original weights times g.
Every such weight vector is attainable by dividing back by g and normalizing. L is minus half the
log₂ of the coordinate product, whose gradient never vanishes in the positive interior. All extrema
lie on edges or vertices, even for a line or point. Checking all six pairs suffices.

These halves are proxies. Both opsins can change in degeneration. Spatial coordinates within each zone,
disease stage, differential survival, total RNA weighting and protocol effects could yield other profiles.
No diseased regional bound follows. Independently labeled cones with coordinates, calibrated absolute
counts and animal IDs at the same stage would test persistence within strata. [Replay](../VERIFY.md).
