# Accessibility review of the consultation guides

This review covers English consultation edition 1.0. It asks one question: can a person with low vision, or a person listening to a relative, follow these guides?

The text of the guides, the pilot protocol and the facilitator page are locked by the [edition receipt](edition-1.sha256). This review changes none of them. It lists proposals for the next edition. The owner decides, and a new edition needs a new receipt.

No volunteer took part. Every number below comes from reading or measuring the files.

## What already works

- Text contrast is strong. The table shows the measured ratios.
- The audio has a transcript, and the transcript is always visible.
- The page respects a system setting for reduced motion and for forced colors.
- The scenarios are fictional, and the guides ask for no personal information.

| Text | Contrast ratio against its background |
|---|---|
| Guide body text | 16.34 |
| Guide paragraphs | 9.02 |
| Guide small text | 6.38 |
| Violet text and links | 7.49 |
| Paragraphs with High contrast on | 18.88 |
| Facilitator page, small text | 8.66 |
| Facilitator page, stop notice | 10.92 |

A higher number is easier to see. Black on white is 21.

## What this change adds

[The guides in large print](Large-print.html) restate the three guides on one page.

- Base text is larger, and it grows with the reader's own browser setting.
- Sentences are short, for listening as well as reading.
- Text is black on white. It turns white on black if the device is set to dark.
- Printed text is 18 points. Each guide starts on a new sheet.
- Every guide ends by naming who decides: the person, the ophthalmologist and the genetics team.
- It opens with four tips for reading aloud.

It is not part of the fixed pilot build. Using it in the pilot is the owner's decision.

## Proposals for the locked files

### 1. Shorten the three longest sentences

`learn-content.js` has 145 punctuated sentences, transcripts included, with a mean of 11.0 words. Three sentences have more than 25 words. All three describe treatment studies. No number or limit changes in the proposals.

**[learn-content.js](../../retina_matrix/web/learn-content.js), line 194.** Now, 31 words: "In people with changes in both copies of RPE65 and enough viable retina, the treated group improved more on a mobility course under different lighting levels than controls after one year."

Proposed: *This study included people with changes in both copies of RPE65 and enough viable retina. After one year, the treated group improved more than controls on a mobility course under different lighting levels.*

**[learn-content.js](../../retina_matrix/web/learn-content.js), line 212.** Now, 26 words: "In males with RPGR-related X-linked RP, researchers looked for a gain of at least 7 dB at five or more of 16 points after a year."

Proposed: *This study included males with RPGR-related X-linked RP. Researchers looked for a gain of at least 7 dB after a year. The gain had to appear at five or more of 16 points.*

**[learn-content.js](../../retina_matrix/web/learn-content.js), line 216.** Now, 30 words: "The main efficacy question was what proportion of study eyes gained at least 7 decibels (dB) at 5 or more of 16 central points at 12 months compared with baseline."

Proposed: *The main efficacy question was what proportion of study eyes met a set gain at 12 months. The gain was at least 7 decibels (dB) over baseline, at 5 or more of 16 central points.*

The recorded transcripts, lines 228 to 234, have sentences of up to 25 words. Changing them means recording the audio again, so they are left as they are.

### 2. Make the printed handout larger

The handout prints small, and its closing reminder prints smallest.

- [learn.css](../../retina_matrix/web/learn.css), line 2047: "font-size: 12pt" sets the main text.
- [learn.css](../../retina_matrix/web/learn.css), line 2055: "font-size: 10pt" sets the source line and the closing reminder.

Proposed: offer a large-print handout at 18 points. In the standard handout, print the closing reminder at the same size as the main text. The [verification record](VERIFICATION.md) says each handout fits one page in the test browser, so page breaks need a new check.

### 3. Name who decides

[learn.js](../../retina_matrix/web/learn.js), line 321, closes the handout: "Educational examples only. Ask a qualified clinician about individual findings."

Proposed: *Educational examples only. Decisions about your eyes, your tests and any treatment belong with you, your ophthalmologist and your genetics team.*

### 4. Say "we are not testing you"

A person with vision loss may hear "test" and expect an eye test. The pilot invitation is in [PILOT.md](PILOT.md), line 11: "We are testing the website."

Proposed: *We are testing the website. We are not testing you or your eyesight. Taking part is your choice and will not affect your care. We will use made-up examples. Please do not share personal information. We count only group totals, so we cannot find or remove your answer later. You can stop at any time. May we begin?*

This is consent wording. It needs whatever local ethics review the pilot requires before anyone uses it.

### 5. Follow the reader's own settings

The guides offer **Larger text** and **High contrast** as buttons. They do not react when the device already asks for more contrast or for dark colors. Proposed: turn on High contrast when the device asks for it.

## What nobody has checked yet

- No screen reader, magnifier or voice reader was used with the large-print page.
- Nobody with RP has read it.
- Automated checks cannot tell whether a sentence is kind or clear.

People with RP should judge these pages before anyone relies on them.
