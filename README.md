# task-games

Self-contained browser experiments for cognitive science, hosted on GitHub Pages.

- `index.html` is the landing page: the **Set Games** menu with one tile per game plus **Custom game**.
- `tasks/*.html` holds the tasks. Each is one HTML file with no build step and no dependencies.
- `NOTES.md` has the hypotheses, predictions and analysis plan.
- `tests/` has a headless simulated participant (optional, for development).

All tasks use the same conventions:
- They run on desktop (keyboard) and on phones in portrait or landscape (big tap buttons). The input used is recorded on every row.
- A setup screen leads to instructions, then practice with feedback, then test blocks with breaks in between.
- A block/trial counter and a progress bar are always shown.
- Pause and resume with **P** or the Pause button. A trial interrupted by a pause restarts, and `restartCount` records it. The task also pauses automatically if the tab is hidden. An **End session** button asks for confirmation before ending.
- Timing uses `performance.now()` and `event.timeStamp`. Stimulus onsets are locked to requestAnimationFrame, and both the intended and the actual onset times are logged.
- A CSV is downloaded after every block, with a combined `_ALL.csv` at the end and a localStorage backup. Nothing is uploaded.

---

## Set game (generalised) — `tasks/set-game.html`

Based on the card game *Set*. The card art is original.

### The rule, generalised
- Cards vary on **D** features, with **V** values per feature (3–5).
- A **set** is a group of **S** cards (3 ≤ S ≤ V) in which every active feature is either *all the same* or *all different*.
- The deck has Vᴰ cards. The classic game is D=4 (Number, Shape, Colour, Fill) with V=S=3.

There are 7 built-in visual features, each with up to 5 values:

| Feature | Values (first V are used) |
|---|---|
| Number | 1, 2, 3, 4, 5 |
| Shape | circle, triangle, square, cross, hexagon |
| Colour | vermillion, blue, green, pink, orange (Okabe–Ito) |
| Fill | solid, empty, striped, dotted, crosshatch |
| Size | large → small (linear scale 1.0 → 0.5) |
| Border | plain, dashed, dotted, double, thick |
| Background | white → grey (5 levels) |

**Adding a feature.** Add one entry to `FEATURES` (with `key`, `label` and `names(V)`), then read it in `cardSVG()` with `fv(card, 'key')`. Rule checking, trial generation, balancing, data columns and summaries are generic over D and V, so nothing else needs to change. The Feature registry section of the code shows where this goes.

Perceptual caveats with 5 values:
- Pink vs. green and orange vs. vermillion are the closest colour pairs for colour-blind viewers.
- The 5-level background and size scales are hard to tell apart.

V=3 avoids both problems. Otherwise, treat discriminability as something to check in piloting.

### Game menu
The landing page (`index.html`) is a game-style menu with four games, a **Player ID** box and **Custom game**. A blank Player ID is replaced by a random one such as `P-7K2QXM`, which is used in the file names and data.
- A tile opens `tasks/set-game.html?game=<verify|search|reveal|draw>[&pid=…]`, which starts that game with its preset settings. At the end, "Play another game" returns to the menu.
- **Custom game** opens `tasks/set-game.html?custom=1`, the full settings screen. "← Games" returns to the menu.
- Any other URL parameters also open the settings screen, prefilled. Opening `tasks/set-game.html` with no parameters shows the same menu inside the game file.

| Game | Mode | Defaults |
|---|---|---|
| **Set or Not?** | A · Verify | Classic: 3 cards; Number, Shape, Colour, Fill; 3 values; balanced levels; 4 × 48 trials |
| **Find the Set** | B · Search | Classic: 12-card board with exactly one set; 3 × 10 boards |
| **Peek & Decide** | C · Reveal | 5 cards; 5 features (Number, Shape, Colour, Fill, Border); 5 values; random sampling; 4 × 32 trials |
| **Deal till Set** | D · Draw & find | 3 features (Number, Shape, Colour); 3 values; up to 10 cards (any 10 cards of this 27-card deck contain a set); 3 × 8 rounds |

All four games use practice with feedback, feedback during test blocks, and **`pSet` = 0.05** (5% set trials). `pSet` applies to Set or Not? and Peek & Decide. Find the Set boards always contain a set, and Deal till Set uses random deals, so `pSet` has no effect in those two. Each row logs the game in a `game` column (`custom` for custom sessions).

At 5%, a default Set or Not? session has about 8 set trials out of 192, and Peek & Decide about 8 out of 128. That's enough for false-alarm and stopping measures on non-sets, but too few to estimate effects on set trials, such as the level effect. Raise `pSet` in Custom game if those matter.

### Modes
**A · Verify.** S cards appear in a row, and the participant answers *Set* (J or tap) or *Not a set* (F or tap).
- `level` is the number of features that are all-different for a set, or the number that break the rule for a non-set (1 = near-miss).
- **Card sampling** (setup option):
  - *Balanced levels* (the default in Verify): each level is used equally often for sets and for non-sets. On a non-set, each feature that doesn't break the rule is randomly all-same or all-different.
  - *Random*: sets are drawn uniformly from all possible sets, and non-sets uniformly from all non-set groups. Levels then follow the natural distribution. For classic Set that's 10 / 30 / 40 / 20 % for levels 1–4, for sets and non-sets alike.
  - Balanced levels leak a cue when cards are seen one at a time. Any two cards of a set differ on exactly the set's level, so the number of features on which two cards differ predicts set vs. non-set. In testing, P(set) ranged from 0.41 to 0.65 depending on that number. Random sampling removes the cue: P(set) was 0.50 for every number, because the pair is a uniform random pair in both classes.
- `pSet` sets the proportion of set trials. It can be one value or a list cycled over test blocks (e.g. `0.2,0.6`). Practice uses the first value. The value used in each block is logged in the `pSet` column of every row.
- Defaults: 4 blocks × 48 trials, 12 practice trials, 500 ms ITI (blank), 500 ms fixation, then the cards stay up until a response or a 10 s timeout.

**B · Search.** A board of N cards (default 12) appears, with exactly one set (or at least one, if that option is unticked).
- The participant selects S cards by tapping, clicking, or pressing the key shown on each card. Esc clears the selection.
- A full selection is checked automatically. A wrong selection is logged and cleared, and the search continues until the set is found or the timeout runs out (60 s).
- The planted set is balanced over `level` = the number of its features that are all-different.
- Boards are built by planting a set and then adding random cards that don't create another set. The setup screen refuses settings that can't work, such as a board larger than the deck, or more cards than an exactly-one-set board allows.
- Defaults: 3 blocks × 10 boards, 3 practice boards.

**C · Reveal.** The S cards are dealt **face down**. The **Draw card** button (or Space) turns over the next card, left to right. The order is random because the cards are shuffled. Cards stay face up once turned. The participant can answer *Set* (J) or *Not a set* (F) **at any point**, even before turning any card over.
- Trials are generated as in Verify. Card sampling defaults to *random* here (see above).
- `rtAfterLast` is the time from the last turned card appearing to the response. If people work out the completing card in advance, it should be short and flat across levels. If they compare the cards only after all are shown, it should grow with level, as RT does in Verify.
- When feedback is on, any cards still face down are turned over after the response.
- Defaults: 4 blocks × 32 trials, 8 practice trials, 30 s timeout.
- The key derived measure is `determinedAt`: how many of the cards turned over, in the participant's own order, were needed before the answer was logically certain. That happens when all S cards are shown, or when a feature is already broken among the cards shown. `decidedWhenDetermined = 0` marks a response given before that point, i.e. a guess.
- With S = V = 3, two cards never settle the answer, so a correct early answer is always a guess. With S ≥ 4, a non-set can become certain before every card is shown. This makes S ≥ 4 the interesting regime for optimal stopping. With 4 values and sets of 4, three random cards pass every feature only about 4% of the time. So after three consistent cards, P(set) ≈ pSet / (pSet + 0.04 × (1 − pSet)), and `pSet` controls how much the fourth card is worth turning.

**D · Draw & find.** Each round starts with an empty table. **Draw card** (or Space) deals the next card from a shuffled deck, up to *Max cards* (default 21). The participant selects S face-up cards as soon as they see a set. Selection works as in Search: tap or click, or press the key on the card, and Esc clears.
- A correct set ends the round. A wrong selection is logged and cleared, and the round continues.
- If all cards are out and there's no set, the participant presses **No set** (Enter).
- Card sequences are random (no planted set). In classic Set any 21 cards contain a set, so a round can always be solved. With larger decks, the setup accepts any max ≤ deck size, and **No set** handles rounds without one.
- Logged per round: `setAvailableAt`, the draw at which a set first existed on the table (simulated mean ≈ 8.2 cards for classic Set), and `extraDraws`, the cards drawn after that point (sets missed).
- Also logged: `nSetsAvailable`, `availableLevels` (the levels of all sets on the table at the claim), the claimed set's level (`selNDiff`), draw times and when each card was shown, and `rtAfterLast`.
- The time between successive draws, plotted against the number of cards on the table, measures the cost of checking. The k-th card adds C(k−1, S−1) new candidate sets.
- `level` holds `setAvailableAt` in this mode.
- Defaults: 3 blocks × 8 rounds, 2 practice rounds, 120 s per round.

The setup screen also has a **random seed**, which is logged. The same seed reproduces the same trial sequence.

### URL parameters
Every setup field can be pre-filled from the URL, for example:
`tasks/set-game.html?pid=P07&mode=search&features=count,shape,color&V=3&S=3&blocks=2&trials=12&seed=42&feedback=0`

The parameters are `pid`, `mode` (verify|search|reveal|draw), `features`, `V`, `S`, `blocks`, `trials`, `practice`, `nPractice`, `feedback`, `pSet`, `fixationMs`, `itiMs`, `timeoutS`, `boardSize`, `exactlyOne`, `sampling` (balanced|random), `maxCards`, `seed` and `dlBlocks`.

### Data
Files are named `<pid>_set-game-<mode>_<yyyymmdd-HHMMSS>_{practice|block1…|ALL}.csv`. If the session is ended early, the unfinished block is also saved as `_blockN_partial.csv`. Every row repeats the full set of session and condition columns, so files from different sessions can simply be stacked.

| Column group | Columns |
|---|---|
| Session | `pid, sessionId, task, version, mode, nFeatures, nValues, setSize, features, deckSize, nBlocks, trialsPerBlock, practiceOn, nPractice, feedbackOn, pSetList, sampling, maxCards, fixationMs, itiMs, timeoutMs, boardSize, exactlyOne, seed, sessionStart, userAgent, screenW/H, viewportW/H, touchCapable, frameMs` |
| Trial | `phase (practice/test), block, pSet` (this block's value), `trialInBlock, trialGlobal, restartCount, pauseMsTotal, interrupted, trialType (set/nonset/board/draw), level, rowType, attempt` |
| Timing (ms, `performance.now` clock) | `fixOnset, intendedOnset, renderFrame, actualOnset, onsetError` (actual − intended) |
| Stimulus (Verify/Reveal: the group; Search: the target set; Draw: all cards on the table) | `cards` (readable labels), `cardCodes` (value indices per feature), `isSet, nSame, nDiff, nBroken, sameFeatures, diffFeatures, brokenFeatures` |
| Response | `response, correct, rt` (from `actualOnset`), `inputType` (key/mouse/touch/pen), `responseTime, timedOut` |
| Reveal / Draw | `nRevealed` (cards turned/drawn), `revealOrder` (Reveal), `revealTimes` (press time of each draw), `revealShownTimes` (frame each card appeared), both relative to `actualOnset` and `\|`-separated; `revealInputs, rtAfterLast` |
| Reveal only | `determinedAt, decidedWhenDetermined` |
| Draw only | `setAvailableAt, extraDraws, nSetsAvailable, availableLevels` (plus the Search selection columns) |
| Search only | `selected, selectedCodes, selIsSet, selNDiff, selBrokenFeatures, tapTimes, tapInputs, targetPositions, nSetsOnBoard, found, wrongBefore, timeToFind` |

`rowType` tells you what each row is:
- `trial` is one Verify or Reveal trial.
- `selection` is one submitted group of S cards in Search or Draw.
- `timeout` means the board timed out.
- `board` is a per-board (Search) or per-round (Draw) summary row. Filter `rowType=='board'` for board-level analysis.

In Search and Draw, selection rows recorded before a pause are kept, with `interrupted=1`.

**Timing note.** `actualOnset` is the timestamp of the animation frame on which the cards are first presented. Stimuli are drawn one frame early so that this frame matches the intended time, which puts `onsetError` within about ±1 frame in testing. `frameMs` is the median frame interval measured at the start of the session.

### Summary screen
- **Verify:** a table of accuracy and median correct RT for each condition, a plot of RT against `level` for sets and non-sets, and a confusion matrix of responses against the truth.
- **Reveal:** the same table as Verify plus the mean number of cards turned over and the % of guesses. It also plots the mean number of cards turned over against `level`, and shows the confusion matrix.
- **Draw:** a table of rounds, % found, the mean card at which a set appeared vs. the mean cards drawn at the claim, % claimed with no extra draws, wrong selections, and the level of claimed vs. available sets. It also plots the median time before each draw against the number of cards on the table.
- **Search:** a table by `level` (found %, median time to find, wrong picks per board) and a plot of time to find against `level`.

### Testing
`tests/sim_participant.py` runs a simulated participant with Playwright, using Chrome on desktop or an emulated iPhone in portrait or landscape. It answers through real key presses and taps, and it can test pause/resume, hidden-tab auto-pause and End session. Example:

```
pip install playwright && playwright install chromium
python tests/sim_participant.py out/ verify desktop "pid=SIM&seed=1" --pause --shots
python tests/sim_participant.py out/ search phone "pid=SIM&mode=search&seed=1" --pause --shots
python tests/sim_participant.py out/ reveal phone "pid=SIM&mode=reveal&V=4&S=4&seed=1" --pause --shots
python tests/sim_participant.py out/ draw desktop "pid=SIM&mode=draw&seed=1" --pause --shots
```

`window.SETTASK` is a read-only test hook that exposes the current trial to the simulated participant. Participants never see it.
