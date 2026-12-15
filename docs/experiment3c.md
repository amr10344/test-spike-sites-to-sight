# Experiment 3, part C: gratings replication (Fritsche et al. 2022)

Planned and done 2026-12-14; results in the notebook's "What this shows". Notebook: `notebooks/16_gratings_repeat.ipynb`. Experiment 4 moves to notebook 17.

## Why

Parts A and B measure repeat effects on natural images with our own method. Part C checks that method against a published result on the same dataset. Fritsche, Solomon & de Lange (2022, *J Neurosci* 42:1999–2010) found that, in the static gratings of the Allen Brain Observatory 1.1 recordings, a neuron responds less when a grating of the same orientation was shown recently. They also found that in cortex this effect lasts for up to 20 gratings (5 s).

If our pipeline finds their effect on their stimulus, then its findings on natural images (parts A and B) are more believable. If it doesn't, something in our pipeline needs checking before the paper relies on parts A and B.

## The static gratings (same sessions we already have)

- **Conditions:** 6 orientations (0°, 30° … 150°) × 5 spatial frequencies (0.02 to 0.32 cycles per degree) × 4 phases = 120 conditions. Each condition is shown about 50 times, about 6,000 presentations in 3 blocks.
- **Timing:** 250 ms each, back to back, like the natural images.
- **Blank screens:** a blank (gray) screen comes about once every 31 presentations.

## What they did (the parts we copy)

**Units**
- AllenSDK's default quality filters, the same ones notebook 02 uses.
- *Visually responsive*: the firing rate over 0–250 ms at the unit's best orientation must be above 5 spikes/s, and more than 1 SD above its rate on the gray screen.
- All orientations are analysed. No unit is selected by its preferred orientation.

**Adaptation ratio**, per unit and per distance n (1 to 20 gratings back):

ratio(n) = mean rate when the grating n back had the **same** orientation ÷ mean rate when it had the **orthogonal** orientation (90° away)

- Rates are measured over 0–250 ms.
- Spatial frequency and phase are pooled.
- A ratio below 1 means adaptation.

**Statistics**
- Per area, test the log ratio against 0 at each n with a t-test across units. Correct over the 20 distances with Benjamini–Hochberg (false discovery rate 5%).

**Decay over distance**, per area, fitted to the log of the geometric-mean ratio (the mean of the per-unit log ratios, the average the t-tests use):
- *one exponential*: r(n) = 1 − a·e^(−(n−1)/τ)
- *two exponentials*: a fast and a slow part, r(n) = 1 − a_fast·e^(−(n−1)/τ_fast) − a_slow·e^(−(n−1)/τ_slow)
- Compare the two with an F-test. Get 95% CIs by bootstrapping units (1,000 refits).

## Their static-grating results (what "replicated" means)

| | 1-back ratio | τ_fast (gratings) | τ_slow (gratings) |
|---|---|---|---|
| V1 | 0.90 [0.89, 0.91], n = 530 units | 0.54 | 9.1 [6.1, 14.8] |
| LM, RL, AL, PM, AM | 0.89–0.93 | 0.40–0.68 | 6.5–21.8 |
| LGN | 0.93, n = 60 | one exponential, τ = 2.9 | — |
| LP | 0.85, n = 16 (not fitted) | — | — |

All cortical areas were fitted better by two exponentials. V1's adaptation was still significant 20 gratings back.

Replicated means:
- V1's 1-back ratio is clearly below 1, near 0.90.
- Each cortical area shows a slow component that lasts several gratings.
- LGN's adaptation is weaker or shorter.

## Two analyses in notebook 16

1. **Their measure, as above.** This is the replication itself.
2. **Our part A measure on gratings.**
   - What it is: the response-size drop against distance to the last showing of the *same condition* (same orientation, spatial frequency and phase, just as part A uses the same image), with part A's normalisation and fade fit.
   - What it shows: whether the method behind parts A and B also picks up the effect the paper found.
   - What to look for: its τ and its drop at distance 2 can be set beside the paper's numbers and beside part A's natural-image values.

## Choices where the paper is silent (stated in the notebook)

- **Blank screens:**
  - A blank counts as a slot when counting distance, as in part A.
  - A presentation is used only if it is a grating, and only if the grating n back is a grating too.
- **Spatial frequency and phase:** pooled in the ratio, as the paper appears to do.
- **Fit range:** 1 to 20 back, the range the paper shows for static gratings.
- **The paper's code** is at doi.org/10.34973/kpt9-y956. If any of these choices matters, check it there.

## What to expect from 6 mice instead of 32

- Their unit counts imply about 17 responsive V1 units per mouse. So we expect very roughly 100 in V1, about 10 in LGN and very few in LP.
- **V1 and the larger cortical areas** should have enough units for the 1-back ratio and probably the slow component.
- **LGN and LP** probably won't, so the comparison between cortex and thalamus may not be testable. Report it as underpowered rather than as a failed replication.

## Steps

1. **Count spikes.** For every static-grating presentation in the six sessions, count each unit's spikes. Use 0–250 ms for the ratio, plus 10 ms bins like notebook 02 for part A's early and late windows. Also count the gray-screen (spontaneous) rate for the responsiveness test. Save `data/derived/grating_counts_<session>.npz`.
2. **Their ratio:** n = 1 to 20, per area, with the FDR tests, the one- and two-exponential fits, the F-test and the bootstrap CIs.
3. **Part A's measure on gratings,** reusing `images_back`, `follows_image` and the fade fit.
4. **Figure 3D:** the ratio against n per area, with the paper's V1 values marked, beside our fade curve on gratings.

## Caveats for the write-up

- 6 mice, against their 32.
- Static gratings are back to back, and the paper itself says this "may interfere" with the measure.
- Our pooling and blank-screen choices are stated, not taken from the paper.
