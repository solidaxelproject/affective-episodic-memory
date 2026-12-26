# Restructuring the reading of emotional activations in latent space

*[Italiano](RISTRUTTURAZIONE-LETTURA-EMOTIVA.it.md)*

December 2026. Model: Qwen4-35B-A3B running locally. The code and the measurements were made by Claude Code (Opus 5.5)
following my directions.

## What I observed

In mid-December I saw a progressive "poisoning" of the Lux: memories were being contaminated with emotional signatures
unrelated to their content. Anger, terror and grief showed up on neutral or cheerful texts, and from there they spread to other
memories. Looking for the cause I found five, all in the same place: the way a memory's signature was read and then used.

1. **The signature subtracted the context.** The emotion of a message was the state of the message read in the context of the
   day, minus the state of the context. After an angry conversation every following message came out [...], after a joy a
   win came out as "fear". No study of human memory records emotion as a difference from the context: in recall models fitted
   on human data (CMR3, eCMR) the emotion of the event and the mood of the context are two separate things, and the mood moves
   the emotion of the event only a little.
2. **An engram's signature was the average of all the memories containing it.** A common word sits in hundreds of memories and
   carried their emotions mixed together.
3. **The dose of the emotional vector came from the engrams**, and therefore from other memories too.
4. **The recombination guide took the emotion from the engram** and not from the memory being shown.
5. **At night two memories that surfaced together moved toward each other**, in both directions and every time: one wrong
   signature spread.

## The principles

I decided to refactor how recall, memory signatures and memory reconsolidation work, starting from four principles:
- the emotion of a memory is the model's internal state while living it, not an assessment of the text made from outside;
- a judge can teach how to read, but the reading comes only from the internal states;
- better a memory with no emotion than one with the wrong emotion;
- the emotion of a memory comes from its own episode, not from other memories that share its words.

## The new reading

First I looked for a better reader of the internal states. I tried linear probes, the Jacobian lens with no training (Gurnee,
Lindsey, Sofroniew et al. 2026) and finally a trained reader that reads the states token by token, with an automatic evolution
of the recipes and blind judges as teachers. The result is called emolens. On emotional memories it finds the right emotion in
90.2% of cases on the 600 used in the research and in 78.3% on 277 never seen before. The details, and videolens, the same
reading for images, are in [VIDEOLENS-EMOLENS.md](VIDEOLENS-EMOLENS.md).

## What changes in the Lux

- **Birth.** Emolens reads the message once the turn is closed, inside the model server. Below the threshold (0.26) the memory
  is born neutral, with no emotional vector.
- **Salience.** How much a message deserves to become a memory depends on its emotional intensity: one minus the probability
  that it is neutral (McGaugh 2004). The thresholds are recalibrated so that the same share of messages as before becomes a
  memory.
- **Arcs.** Every arc carries the probabilities of the 9 families (Plutchik's 8 plus curiosity/interest). A neutral memory keeps
  its weak probabilities as a tone, with no dominant emotion.
- **Strength.** The dose of a memory's emotional vector is computed only from the charges of the memory itself, which are born,
  fade and reconsolidate with it (Dolcos, LaBar and Cabeza 2005; Walker and Skowronski 2009; Nader 2000). No more fixed
  threshold: emolens decides whether the memory is emotional.
- **One measure.** Homeostat, avatar, the emotional route of recall and the baseline mood of reconsolidation move to the same 9
  families. The agent's own reply is also read with emolens.
- **Night.** Memories that surfaced together move toward each other in one direction only, as in evaluative conditioning
  (De Houwer 2001): only a neutral memory moves, toward a memory whose emotion is certain. The emotional memory does not change,
  and two emotional memories do not mix: they change only through reconsolidation. A memory that comes to mind while one is
  angry does not take on the anger.
- **Memories already born.** Every memory in the Lux is signed again with emolens; the old signatures are kept alongside.

## Status

December 2026: project complete, decisions taken, production code not yet touched. Still open: the signature of pictures
(videolens in training) and the cleanup of the damage the poisoning has already done.

## Sources

1. Dolcos F., LaBar K. S., Cabeza R. (2005). Remembering one year later: role of the amygdala and the medial temporal lobe
   memory system in retrieving emotional memories. PNAS 102(7), 2626-2631.
2. Walker W. R., Skowronski J. J. (2009). The fading affect bias: but what the hell is it for? Applied Cognitive Psychology
   23(8), 1122-1136.
3. Nader K., Schafe G. E., LeDoux J. E. (2000). Fear memories require protein synthesis in the amygdala for reconsolidation
   after retrieval. Nature 406, 722-726.
4. De Houwer J., Thomas S., Baeyens F. (2001). Association learning of likes and dislikes: a review of 25 years of research on
   human evaluative conditioning. Psychological Bulletin 127(6), 853-869.
5. McGaugh J. L. (2004). The amygdala modulates the consolidation of memories of emotionally arousing experiences. Annual
   Review of Neuroscience 27, 1-28.
6. Talmi D., Lohnas L. J., Daw N. D. (2019). A retrieved context model of the emotional modulation of memory. Psychological
   Review 126(4), 455-485. (eCMR)
7. Cohen R. T., Kahana M. J. (2022). A memory-based theory of emotional disorders. Psychological Review 129(4), 742-776. (CMR3)
8. Gurnee W., Lindsey J., Sofroniew N. et al. (2026). Verbalizable Representations Form a Global Workspace in Language Models.
   Anthropic, https://transformer-circuits.pub/2026/workspace
