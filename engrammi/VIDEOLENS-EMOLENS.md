# Emolens and videolens: reading emotion from the model's internal states

*[Italiano](VIDEOLENS-EMOLENS.it.md)*

Summary as of 25/12/2026. Model: Qwen4-35B-A3B running locally, with its image projector. The code and the measurements were
made by Claude Code (Opus 5.5) following my directions; the numbers come from the files in misura-firme-sane/ (RISULTATI.md).

## Why two lenses

Every memory in the affective memory carries an emotional signature. The signatures I used until December were often wrong:
anger, terror and grief on neutral or cheerful texts. The cause was the method: the signature subtracted the context, so after
an angry message every following message came out [...]. No study of human memory records emotion as a difference from
the context.

I decided two things:
- the emotion of a memory is the internal state of the model, not an assessment of the text made from outside;
- a judge can teach, but the reading comes only from the internal states.

Hence two readers with the same recipe: emolens for texts and videolens for images.

## Emolens (texts)

Emolens reads the model's states token by token, while the model processes the message, in layers 8 to 31. The states are
averaged in four groups of layers (15-22, 14-18, 15-22 with the conversation before it, 20-27) and projected onto 384
components. On top sit six small readers, each trained three times with different seeds; a final calibration decides whether
the reading is confident enough to write an emotion or whether the memory stays neutral.

The emotions are those of Plutchik's wheel: 9 families (the classic 8 plus curiosity/interest) decide whether to write, and
44 names, dyads included, decide which one.

How I got there:
1. Labels from blind judges (three different models) on 600 real memories, 3,579 conversation messages and 437 reflections;
   plus 7,450 texts written by the model itself to bring every rare emotion to at least 264 examples. These texts are used
   only to teach, never to judge.
2. An automatic evolution of the recipes (layers, number of components, training), with hundreds of measured versions.
3. The final test on 277 memories never used before, with new judges and thresholds fixed in advance.
4. A rule of mine inside the training labels: two neutral judges and one with an emotion give the mild emotion of the same
   petal. With this rule the version is called emolens (formerly "Plus2").

Results at the chosen threshold (0.26):

| memories | emotional ones with the right emotion | of which half right (dyad) | wrong among those written |
|---|---|---|---|
| 600 used in the research | 90.2% | 2.5% | 11.8% |
| 277 never used | 78.3% | 1.6% | 22.9% |

When the two highest families are close (less than 0.04 apart) and form a dyad, emolens writes the dyad.

## Videolens (images)

Emolens is trained only on texts. Given an image with no text, on 1,051 EmoSet pictures:
- 88% neutral;
- joy 125 times, always on positive pictures: no sign errors;
- no negative emotion written, not even on pictures of anger, fear or sadness.

So on images emolens is not wrong when it writes, but it sees little. Videolens is the same reader trained on the model's
states while it looks at pictures.

The teachers:
- FindingEmo: 7,171 pictures with the emotion given by people, 24 simple emotions.
- Dyads: pictures collected by hand with searches for real situations, looked at by a judge (Claude Haiku) with the 44 names,
  without knowing which dyad they had been searched for. My rule: only certified pictures stay, i.e. those where the judge
  sees their dyad; the others are set aside. Plus 41 pictures certified by me.
- EMOTIC: for the dyads still below 50 pictures, I choose candidates among its labelled people (for example Suffering and
  Pain for remorse, Yearning for hope) and the same judge certifies them.

Status on the evening of 25/12:
- 8,939 labelled pictures being read on the test server (about 5 seconds per picture). For each picture I save the states
  already projected as the reader sees them, so training needs no GPU.
- 10 dyads out of 20 have at least 50 certified pictures: curiosity, nostalgia, love, shame, despair, disapproval,
  dominance, pride, anxiety, envy. The other 10 wait for the EMOTIC candidates, which the judges are looking at.
- Videolens is trained on the emotions with at least 50 pictures; the others join when they reach that number.

## Acknowledgements

I thank Dr. Ronak Kosti and the co-authors of EMOTIC for giving me access to their archive:
https://s3.sunai.uoc.edu/emotic/

## Data sources

1. R. Kosti, J. M. Alvarez, A. Recasens, A. Lapedriza. "Context based emotion recognition using EMOTIC dataset". IEEE
   Transactions on Pattern Analysis and Machine Intelligence 42(11), 2755-2766, 2019.
2. R. Kosti, J. M. Alvarez, A. Recasens, A. Lapedriza. "Emotion recognition in context". Proceedings of the IEEE Conference on
   Computer Vision and Pattern Recognition (CVPR), 1667-1675, 2017.
3. R. Kosti, J. M. Alvarez, A. Recasens, A. Lapedriza. "EMOTIC: Emotions in Context dataset". Proceedings of the IEEE Conference
   on Computer Vision and Pattern Recognition Workshops, 61-69, 2017.
4. L. Mertens et al. "FindingEmo: An Image Dataset for Emotion Recognition in the Wild". NeurIPS 2024, Datasets and
   Benchmarks.
5. J. Yang et al. "EmoSet: A Large-scale Visual Emotion Dataset with Rich Attributes". ICCV 2023.
