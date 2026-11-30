# NOTES — hypotheses, predictions, analysis plan

## Set game (generalised) — `tasks/set-game.html`

### Background
In the card game Set, a group of cards is a "set" when every feature is all-same or all-different. Following the Set literature, the **set level** is the number of features that differ across the cards. **Jacob & Hochstein (2008)**, "Set recognition as a window to perceptual and cognitive processes", *Perception & Psychophysics* 70(7), 1165–1184, doi:10.3758/PP.70.7.1165. Classic Set search: 12 cards, 4 features × 3 values. From the abstract (full text not yet read):
- Sets whose cards *share* values on a dimension are found faster, and preferred, over sets that *span* all values. This is the level effect.
- Cards carrying the most common value on the display are searched first.
- RT falls as the number of sets on the display rises, which the authors explain with independent parallel searches racing each other.
- Central cards are slightly favoured, but how close the set cards are to each other doesn't matter.
- Individual preferences for particular dimensions did not appear to affect set identification. This is a counterpoint to H3 below.
- Training transfers to a new version of the game.
- Conclusion: similarity detection is a basic perceptual process in this task, and conceptual processes are affected by perception.

Nyamsuren & Taatgen (eye tracking plus an ACT-R model) argue that players run bottom-up (perceptual) and top-down (rule) processes in parallel. They build on Jacob & Hochstein's most-common-value strategy.

Among all possible sets in the classic deck, about 10% have level 1, 30% level 2, 40% level 3 and 20% level 4. The task can either **balance** level (equal cells, so the level effect isn't confounded with how often each level occurs) or **sample at random** (natural statistics). Balancing creates a statistical cue when cards are seen one at a time: P(set | number of features on which two cards differ) ranged from 0.41 to 0.65. Random sampling removes it: P(set) was 0.50 for every number (tested over 4,000 generated trials). Use random sampling for Reveal, and balanced or random for Verify depending on whether equal cells or natural statistics matter more.

The generalised version (D features, V values, sets of S) lets the same rule be tested at different relational loads. Varying S beyond 3 also changes the logic: with S = V = 3, any two cards determine the third card that completes the set; with S = 4 they no longer do.

### Hypotheses and predictions
**Verify mode (A)**
- **H1 (level effect, sets).** Correct "Set" RTs increase with the number of all-different features, and accuracy decreases. *Prediction:* a positive RT slope over level 1…D, with level D the slowest.
- **H2 (near-miss effect, non-sets).** Non-sets that break the rule on only one feature (`nBroken = 1`) are the hardest to reject: they get the most false "Set" responses and the slowest correct rejections. *Prediction:* the false-alarm rate decreases with `nBroken`. Correct-rejection RT also decreases with `nBroken` if participants stop checking at the first violated feature (self-terminating check), and stays flat if they check every feature (exhaustive check).
- **H3 (feature-specific costs).** Not all features cost the same. Number and colour may be checked faster than fill, size or background. *Prediction:* when a single feature is all-different (level 1) or broken (`nBroken = 1`), RT depends on which feature it is (see `diffFeatures` and `brokenFeatures`).
- **H4 (load).** With more active features (larger D), RT increases roughly linearly per feature, which would suggest serial checking of features. For a fixed D, it also increases with V and S.

**Search mode (B)**
- **H5.** Time to find the set increases with the level of the planted set, and boards with higher-level targets get more wrong selections beforehand.
- **H6 (similarity-driven search).** Wrong selections tend to share values with each other, so they have low `selNDiff`. They are near-misses that break the rule on few features (low `selBrokenFeatures` count).

**Reveal mode (C)**: information sampling and the speed–accuracy trade-off.
- **H7 (sampling to certainty).** Most responses come at or after `determinedAt`, so participants sample until the answer is logically fixed. The guess rate (`decidedWhenDetermined == 0`) is low and is higher under time pressure (a shorter timeout).
- **H8 (early stopping on violations).** With S ≥ 4, participants stop as soon as a broken feature is visible. *Prediction:* for non-sets, `nRevealed` is close to `determinedAt` and below S, and it falls as `nBroken` rises (more broken features mean a violation appears sooner). For sets, `nRevealed` = S.
- **H9 (cost of checking).** The time between successive reveals (from `revealTimes`) grows with the number of cards already shown and with D, because each new card has to be checked against every visible card on every feature.
- **H10 (guessing from priors).** With S = V = 3, early answers can only be guesses. Their direction should follow `pSet` (bias toward "Set" when `pSet` > .5). Test this with a per-block `pSet` list, e.g. `0.2,0.6`.
- **H11 (predict-then-match).** With S = V = 3, if people work out the completing card from the first two, `rtAfterLast` is short and flat across levels. If they compare all the cards after the last one appears, it grows with level, as RT does in Verify.
- **H12 (adaptive stopping on "probably a set").** With S = V = 4 and random sampling, three consistent cards mean P(set) ≈ pSet / (pSet + 0.04(1 − pSet)). People should turn the 4th card more often when `pSet` is low (e.g. 0.2, where P(set) ≈ 0.86) than when it is high (0.6, ≈ 0.97).

**Draw & find mode (D)**: sequential search, where the participant builds the board.
- **H13 (missed sets).** Sets are often not claimed on the draw at which they first appear. `extraDraws` > 0 on a substantial share of rounds, and more often when the first available set has a higher level (Jacob & Hochstein's similarity advantage).
- **H14 (search load).** The time before each draw grows with the number of cards on the table. Exhaustive checking predicts growth with C(k−1, 2), i.e. roughly quadratic in k. Similarity-restricted checking predicts slower growth.
- **H15 (which set is found).** When several sets are on the table, the claimed set has a lower level than the average available set (`selNDiff` < mean of `availableLevels`).
- **H16 (most-common-value strategy needs the full board).** The most-common-value strategy needs a full board to be visible. Comparing Search with Draw, the most-common-value bias in Search should be weaker or later in Draw, where the board builds up gradually.

### Note on the menu defaults (`pSet` = 0.05)
With sets this rare, Set or Not? and Peek & Decide mostly measure how well people reject non-sets: false alarms by `nBroken`, and stopping in Peek & Decide. Rare sets also encourage a strong "not a set" bias. Hit rates rest on about 8 set trials per session, so H1 (the level effect for sets) and H10–H12 need higher `pSet` values, set in Custom game or with a per-block list. In Peek & Decide (5 cards, 5 values), three consistent cards give P(set) ≈ 0.05 / (0.05 + 0.95 × p₃), where p₃ is the chance that three random non-set cards look consistent. With 5 values and 5 features, p₃ = (13/25)⁵ ≈ 0.04, so P(set) ≈ 0.58. Even at 5% the remaining cards are clearly worth turning. That makes the default a reasonable test of whether people check to the end.

### Analysis plan
Use test blocks only, and rows with `interrupted == 0`.

- **Exclusions:**
  - RTs under 200 ms, and trials that timed out (accuracy analyses count timeouts as errors).
  - Participants whose overall Verify accuracy is below 60%, or below 50% of boards found in Search.
  - Note any session with `restartCount` > 5.
- **Verify:**
  - Fit a log-RT mixed model on correct trials: `log(rt) ~ level * trialType + (1 + level | pid)`. Run it for sets (level = nDiff) and non-sets (level = nBroken) together or separately.
  - Fit a logistic mixed model for accuracy with the same fixed effects.
  - Compute signal-detection measures (d′ and criterion) per participant, both overall and by `nBroken`.
  - **Key tests:** the slope of level for sets (H1) and the slope of `nBroken` for false alarms (H2).
  - For H3, add the identity of the single differing or broken feature as a factor on level-1 / `nBroken = 1` trials.
- **Reveal:**
  - Analyse `nRevealed` with a Poisson or ordinal model: `nRevealed ~ trialType * level + (1 | pid)`.
  - Analyse the guess rate (`decidedWhenDetermined == 0`) with a logistic mixed model.
  - Compare `nRevealed − determinedAt` on non-set trials, where 0 means an optimal stop.
  - Fit a mixed model for the interval between reveals, by reveal index and D.
  - Report accuracy separately for determined and guessed responses (the latter should be near the base rate).
- **Draw:**
  - Analyse `rowType == 'board'` rows.
  - Model `extraDraws` (Poisson or binary > 0) on the level of the first available set and on `setAvailableAt`.
  - Fit a mixed model of the inter-draw interval (from `revealTimes`) on k, with competing predictors k vs. C(k−1, 2), using only draws made before a set was available.
  - Compare claimed vs. available set levels within rounds that had more than one set available.
- **Search:**
  - Analyse `rowType == 'board'` rows: `log(timeToFind) ~ level + (1 + level | pid)`, Poisson or negative-binomial models for `wrongBefore`, and a logistic model for `found`.
  - For H6, use `rowType == 'selection' & selIsSet == 0` rows and compare `selNDiff` with its distribution in random S-card groups from the same boards. The board can be rebuilt from `cardCodes` + `targetPositions` per row, or by re-running with the same `seed`.
- **Across D/V/S:** stack the files from all configurations (every row carries `nFeatures`, `nValues`, `setSize` and `features`) and add these as between-session factors.
- **Timing QC:**
  - Report the distribution of `onsetError` and `frameMs` by device (`touchCapable`, `userAgent`).
  - Report `inputType` per participant, and check that conclusions hold within key-only and touch-only subsets.

### Power / sanity check
A simulated participant was run through the full default Verify session (4 × 48 test trials, desktop), with a built-in RT slope of 120 ms per feature and noise SD 50 ms. The task recovered slopes of 121 ms per feature for sets (95% bootstrap CI 109–133) and 126 ms for non-sets (95% CI 115–138), with all 8 cells balanced at 24 trials. This only shows that the logging and design work end to end and that the cell counts are adequate. Real RT variability is far larger, so plan sample size from pilot data. As a working target, about 30 participants × 192 trials should detect a 50–100 ms per-level slope.

### Open questions / possible extensions
- An ACT-R-style comparison of whether features are checked serially or in parallel, by manipulating D within participants.
- An odd-one-out variant: show S−1 cards plus candidates and ask for the card that completes the set. This needs S = V.
- With V = 4 or 5, test whether "all different" gets harder as S grows while V stays fixed.
