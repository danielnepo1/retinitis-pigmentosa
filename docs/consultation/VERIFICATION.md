# English consultation pilot · verification record

The starting release and review procedure are in [the edition notes](README.md). The scientific baseline is the tree shared by `07ef285` and the merge `99ef684`. The first consultation build is identified by [edition-1.sha256](edition-1.sha256). No participant was recruited, contacted or scored. Nothing here authorizes clinical use.

## Automated scenarios

| Intended audience | What was exercised | What has yet to be observed |
|---|---|---|
| People with RP and their families | Play and stop the narration, read the transcript, compare three visual tasks, switch contrast and type size, and answer a practice question | Whether someone can transfer that explanation to an unfamiliar situation using their preferred assistive technology |
| Clinicians and residents | Open the presentation, advance and return, compare result categories and genes, and print a handout | Whether a clinician can explain uncertainty and limits to a family within two minutes |
| Specialists and researchers | Switch studies, inspect outcome definitions and original source links, test equal mean gains against different responder patterns and reach the lab | Whether an independent reviewer can assess a new headline and identify the correct limits from the original studies |

Hosted and offline walkthroughs passed in headless Chromium at 320 and 1280 CSS pixels. The hosted test also exercised transitions to Discovery and back. The portable reader ran with networking disabled. External studies require connectivity. No student, clinician, researcher or patient responses were simulated as evidence.

A width sweep from 320 to 1440 CSS pixels found clipping of an optic nerve label and crowding of the numerical exercise. After correction, the sweep found no horizontal page overflow in normal and enlarged high-contrast layouts. The axe-core 4.10.3 automated checks reported no violations under the tested A and AA rules on the seven hosted educational views. This does not establish WCAG conformance. Real screen readers, magnifiers, audio comprehension, touchscreen use and varied browsers need supervised testing.

Both A4 and Letter exports fit one page per handout and two pages for the blank facilitator worksheet in the test browser. Worksheet checks used artificial counts to test the independent thresholds, critical stop, invalid totals, CSV round trip and blank state. These values are absent from the kit. Any future volunteer results must stay outside version control.

## Reproducibility

The five project verification commands passed. Nine pre-existing test suites plus the consultation tests yielded 345 passes and six skips. The skipped Matrix checks require external imaging or electrophysiology files. Original OCT, automated OCT and ERG reports were not recomputed. The historical Lab comparison passed at absolute tolerance 1e-10 on the available Python 3.12.14 environment. Exact byte identity in the historical runtime remains unverified. The current trajectory and reanalysis checks matched. The four published Scientist audits and the existing claims checker passed.

Run the [browser and unit checks](README.md) before a new edition. The next step is a supervised [volunteer pilot](PILOT.md) using one fixed copy. Revise any ambiguous wording or access barrier before expanding. Reassess changed materials with fresh groups.
