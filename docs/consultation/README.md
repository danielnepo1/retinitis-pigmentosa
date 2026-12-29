# English consultation edition 1.0

Open the [homepage](http://127.0.0.1:3000/) after following the [repository setup](../../README.md). Its first task is to help someone explain a question about retinitis pigmentosa. The educational guides are for teaching, with no personal medical inputs. No volunteers have been assessed.

## Use the site

- A visitor can open [everyday vision](http://127.0.0.1:3000/#vision), [genetics](http://127.0.0.1:3000/#genetics) or [treatment evidence](http://127.0.0.1:3000/#treatment). The drawing and street scenes are illustrations. The white ring points at a task. It does not estimate a visual field. The two microperimetry patterns are arithmetic examples.
- A clinician can use **Present in clinic** from the homepage or **Present** on a guide. Use the arrow keys or buttons, then print a summary. Audio includes transcripts. Use **Accessibility** for contrast and larger text, and **About** to clear settings and bookmarks. Presentations, practice answers and scores never leave the browser.
- Someone who reads large print, or listens to a relative, can use [the guides in large print](Large-print.html). Download the file and open it in a browser. It works offline, runs no scripts and prints each guide from a new page. It restates the three guides in shorter sentences. It is not part of the fixed pilot build.
- Someone who has just been diagnosed can begin with [Start here](../start/README.md).
- A researcher can open **Study numbers & original sources** for each trial or follow [Research](http://127.0.0.1:3000/#research) into the lab. The original [Matrix](http://127.0.0.1:3000/#anatomy), [Discovery](http://127.0.0.1:3000/#discovery), [Origins](http://127.0.0.1:3000/#origins), v1 and v2 remain available. The educational reader starts independently of their data APIs. Those tools are for research only.

### Scientific boundaries

[Published symptoms and management](https://pubmed.ncbi.nlm.nih.gov/37108642/), [perceived mobility](https://pubmed.ncbi.nlm.nih.gov/10102283/) and [genetic variant classification](https://pubmed.ncbi.nlm.nih.gov/25741868/) inform the first two guides. The gene examples illustrate different inheritance mechanisms. No visitor can enter a report or obtain an individualized interpretation.

The two treatment cases track [data/evidence.csv](../../data/evidence.csv) E01 and E04, with denominators in [data/values_by_group.csv](../../data/values_by_group.csv). The [RPE65 trial](https://pubmed.ncbi.nlm.nih.gov/28712537/) examined the change in performance on a mobility course under different lighting conditions. It cannot establish a cure or slowed degeneration. The [XIRIUS randomized comparison](https://pubmed.ncbi.nlm.nih.gov/38423215/) missed its primary efficacy endpoint. The lower-dose signal on mean sensitivity was secondary. The [registered outcome](https://clinicaltrials.gov/study/NCT03116113) counts study eyes meeting a pointwise threshold. No participant-level measurements are reproduced. D02 remains open and the retinal RNA reanalysis in D03 is exploratory.

## Supervised pilot

Use [the protocol](PILOT.md) and the separate [facilitator worksheet](Facilitator.html). Use a fresh browser profile for each volunteer. The worksheet has the answer key and should stay out of view. Keep anonymous totals outside the repository. These are three separate task assessments, one per audience. They cannot establish usability for every possible combination of tasks and audiences.

Export one self-contained HTML file outside the checkout for the volunteer. An ordinary browser can open this file offline. Linked publications and public project documentation still need internet access. This copy omits lab execution, private preview URLs and QR sharing. Keep the research server behind the existing access controls. The hosted QR code contains only the current page and its guide fragment. It cannot grant access to the private preview.

```sh
python3 -B scripts/consultation_export.py ../Retina-Lab.html
python3 -B -m unittest discover -s tests/consultation
python3 -B tests/consultation/browser.py
python3 -B tests/matrix/browser.py
```

Use the pinned Python environment and local Chromium with Playwright for the last two commands. Pass `--axe /path/to/axe.min.js` to the consultation browser check for automated accessibility checks. Keyboard, screen-reader and comprehension sessions with volunteers remain necessary. Automated checks can miss barriers. [The accessibility review](ACCESSIBILITY.md) records reading length, contrast and print size, with proposed wording for the next edition.

## Implementation and release

The project started from `07ef285e38dac997a8b67c0f36888fb19b643c18`. Its tree matches the merged base `99ef6845b3832113c46b9676c9615344363b1b15`. [learn-start.js](../../retina_matrix/web/learn-start.js) chooses the interface by fragment. [learn-content.js](../../retina_matrix/web/learn-content.js) contains the English text, sources, fixed exercises and transcripts. [learn.js](../../retina_matrix/web/learn.js) supplies the interaction and handout views. The new [edition receipt](edition-1.sha256) is restricted to the named UI, supporting editorial files, pilot and integration checks in [revision.py](../../retina_discovery/revision.py). The original frozen inventories remain in force. Preserve this receipt in later releases and add a versioned change list. Run the historical verification commands in the project instructions whenever releasing changes.

The study records and v1/v2 interfaces are unchanged. The Matrix browser regression now starts explicitly at `#anatomy`. The existing scientific server is private. All new guide assets use its existing authorization check. No tracking service, external font calls, personal data entry or third-party speech requests are used by the reader.

Source Serif 4 Latin is from Fontsource Variable 5.2.8, distributed under the [SIL OFL](../../retina_matrix/web/learn-serif-LICENSE.txt). The existing Inter font retains its [license](../../retina_lab/dashboard/inter-LICENSE.txt). QR Code Generator 2.0.4 by Kazuhiko Arase uses the [MIT license](../../retina_matrix/web/learn-qr-LICENSE.txt). The eye and triptych are original AI-generated educational illustrations, converted to WebP. See [the local narration notes](NARRATION.txt) and the repository [NOTICE](../../NOTICE).
