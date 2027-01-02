# Accessibility review of the consultation guides

This review covers English consultation edition 1.0. It asks one question: can a person with low vision, or a person listening to a relative, follow these guides?

The text of the guides, the pilot protocol and the facilitator page are locked by the [edition receipt](edition-1.sha256). This review measures them and changes none of them.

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

## What could be easier

These are measurements. Possible changes are discussed in [issue 18](https://github.com/danielnepo1/retinitis-pigmentosa/issues/18), outside this review. None has been approved.

- **Long sentences.** `learn-content.js` has 145 punctuated sentences, transcripts included, with a mean of 11.0 words. Three have more than 25 words. All three describe treatment studies: [learn-content.js](../../retina_matrix/web/learn-content.js), lines 194, 212 and 216, with 31, 26 and 30 words.
- **Small print on paper.** The handout prints its main text at 12 points: [learn.css](../../retina_matrix/web/learn.css), line 2047: "font-size: 12pt". The source line and the closing reminder print at 10 points: line 2055: "font-size: 10pt".
- **Device settings.** The guides offer **Larger text** and **High contrast** as buttons. They do not react when the device already asks for more contrast or for dark colors.

## What nobody has checked yet

- No screen reader, magnifier or voice reader was used with the large-print page.
- Nobody with RP has read it.
- Automated checks cannot tell whether a sentence is kind or clear.

People with RP should judge these pages before anyone relies on them.
