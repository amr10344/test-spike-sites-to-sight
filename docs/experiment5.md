# Experiment 5: could a simulated implant make V1 "say" the right image?

Add-on, after experiment 4. Spec written 2026-12-14. **Done 2026-12-15 in notebook 18** (results below). It feeds the "implant improvements" view of the demo page.

## Question

Picture a 60-electrode cortical implant (Orion's electrode count) stimulating mouse V1. If we model what that stimulation does to the V1 units we recorded, can our image decoder tell which of the 118 images the implant was trying to show? And how much better does it do when the implant can **record**? Recording lets the implant (a) measure what each electrode really does, and (b) pick its stimulation pattern with the decoder as the judge.

Chance is 1/118 ≈ 0.85%.

## Why a model is needed, and which one

The Allen mice were shown images; they were never electrically stimulated. So the step "stimulation → neuron activity" has to be assumed. We use a **location-only model**, grounded in two results:

- **Where:** stimulating a site makes a phosphene where that site's receptive fields are. Chen et al. 2020 (*Science*, 1,024 electrodes in monkey V1) predicted phosphene positions from the receptive fields at each electrode.
- **Which neurons:** microstimulation activates a sparse, scattered set of neurons, whatever they are tuned to (Histed, Bonin & Reid 2009, *Neuron*). So stimulation cannot make orientation- or ON/OFF-specific patterns the way an image does.

**Model.** Electrode k has a phosphene at visual-field position p_k with spread σ. With current c_k between 0 and 1, the evoked spike count of unit j in the 0 to 250 ms window is

  r_j = b_j + g_j · Σ_k a_k · c_k · exp(−d_jk² / 2σ²)

- b_j: the unit's baseline count (mean count to the gray screen, or the lowest image mean)
- g_j: the unit's gain, a fixed share s of its range: g_j = s · (ceiling_j − b_j), where the ceiling is the unit's largest mean count to any natural image. s is the same for every unit and implant, set once so that in the main implant (60 electrodes, σ = 5°, planned grid, a = 1) the median unit reaches its ceiling with every electrode at full current (s = 0.18). r_j is capped at the ceiling.
  - **Changed 2026-12-15.** The first version set each unit's gain so that *all* electrodes at full current reach its ceiling. That made each electrode weaker as electrodes were added (so test pulses drowned in noise in the 960-electrode sweep), and gave units no phosphene reaches gains up to 10³⁰. The fixed share keeps one electrode's effect the same whatever the count.
- d_jk: the distance in degrees between unit j's receptive-field centre and phosphene k
- a_k: electrode k's true strength (1 on average; see "hidden truth" below)

Each simulated trial adds Poisson noise: the count is drawn with mean r_j.

The sum is the whole model. In words: each electrode drives every unit whose receptive field sits near its phosphene, all by the same amount, in proportion to current. Nothing in it knows what the image looks like.

These papers are cited from memory. Check the details before quoting them in the paper.

## Data

- **Units:** V1 units in the six experiment-1 sessions with a significant receptive field that lies on the screen. Checked 2026-12-14 from the Allen cache files on S3 (`brain_observatory_1.1_analysis_metrics.csv`, with the AllenSDK default quality filters): **308 of 445 V1 units**. Per session: 719161530: 37, 750749662: 38, 754312389: 66, 755434585: 63, 756029989: 40, 791319847: 64.
  - In that csv, the `p_value_rf` and `on_screen_rf` columns look swapped: `p_value_rf` holds True/False and `on_screen_rf` holds numbers between 0 and 1. **Checked 2026-12-15:** read through AllenSDK's `get_unit_analysis_metrics_by_session_type`, they are not swapped.
  - **Notebook 18 keeps 297 units** (34, 37, 66, 60, 38, 62 per session), starting from notebook 02's 425 V1 units so every unit has spike counts. One unit has no map and is not kept. Decoding their real 0 to 250 ms responses gives 79.5% correct: the upper bound.
- **Receptive fields:** `azimuth_rf`, `elevation_rf` (centre, degrees) and `area_rf`. These V1 units cluster in a small patch: azimuth 48 to 60°, elevation 3 to 10° (middle half). Their fields are large: median area 400 deg², about 23° across.
- **Pseudo-population:** one session has at most 66 such units, so pool the 297 units across the six mice. Match trials by image and showing number (showing n of image i in one mouse goes with showing n of image i in another). This is standard practice, but it removes correlated noise between units; say so in the write-up.
- **Decoder:** the experiment-1 nearest-centroid decoder (`notebooks/decoding.py`), trained on real responses to the 118 images in the 0 to 250 ms window. Real-response accuracy on this pool is the **upper bound**.

## Design

### The implant

- 60 electrodes. Their phosphenes sit on a 6 × 10 grid that tiles the visual-field patch covered by the 297 receptive fields, plus a margin of one σ.
- The image is shown to the implant's camera. Only the part of the image under the phosphene grid matters, because the recorded units only see that part.
- Phosphene spread σ: 5° in the main run; sweep 2.5, 5, 10°.
- Electrode count: 60 in the main run; sweep 60, 240, 960 (grids of 6 × 10, 12 × 20, 24 × 40 over the same patch), crossed with the σ sweep. Added 2026-12-15.

### Hidden truth versus what the device believes

To show what recording adds, the simulated brain differs from the device's assumptions:

- each electrode's true strength a_k is drawn from a log-normal with spread 0.5 (some electrodes are weak, some strong, some nearly dead)
- each true phosphene position is shifted from its planned grid position by a random 3° (mapping error)

A device **without recording** assumes a_k = 1 and the planned positions. A device **with recording** estimates both. It stimulates one electrode at a time, 20 test pulses each, records the 297 units (with Poisson noise), and fits a_k and p_k by least squares.

### Encoders: how the device turns image #i into currents c

1. **Brightness code (today's standard).** c_k = the image's mean brightness under phosphene k, scaled to 0 to 1. Orion-style systems work this way.
2. **Decoder-judged code (needs recording).** The device uses its model of the brain to pick c that makes the predicted response closest to the decoder's centroid for image i. The model is linear in c (below the ceiling cap), so this is a bounded least-squares problem (`scipy.optimize.lsq_linear` with bounds 0 to 1, exact `bvls` method: the default stops at 100 steps short of the best currents with hundreds of electrodes). A margin version, which also pushes the response away from the nearest wrong centroid, is optional.

### Conditions

| | Device's model of the brain | Encoder |
|---|---|---|
| A. Today | assumed (a = 1, planned positions) | brightness |
| B. + mapping and calibration | fitted from recording | brightness |
| C. + better code, no recording | assumed | decoder-judged |
| D. + both | fitted from recording | decoder-judged |

For each condition and each of the 118 images: simulate 50 trials from the **true** brain, decode each trial, and report top-1 accuracy and the rank of the correct image.

### Drift (step 2 of the page)

After calibration, redraw a_k with 30% change and shift positions a further 1° (months of drift). Compare "keep the old calibration" against "recalibrate from recording". Run this for D only, for the main implant and for 960 electrodes at σ = 2.5° (where recording matters most).

### Controls (required)

- **Gaming the judge.** The decoder-judged code is optimised against the same decoder that scores it, so it could exploit the decoder's quirks rather than make a good V1 pattern. Optimise against centroids from half the real trials, then score with (a) centroids from the other half and (b) the logistic-regression decoder from notebook D. Report (b) as the main number for C and D.
- **Location shuffle.** Shuffle the units' receptive-field centres and rerun D. If accuracy stays high, the result comes from something other than retinotopy, which would be a bug.
  - **Outcome (2026-12-15):** D kept about 70% of its accuracy (4.2% to 3.1%). Read after the fact as not a bug: the decoder-judged code never looks at the image, and nearby units barely share image preferences, so it steers groups of units rather than drawing a map. This departs from the criterion above, and the notebook says so.
- **Upper bound.** Decoding real responses of the same 297 units, as above.

## Outputs

- `notebooks/18_implant_simulation.ipynb` (17 is experiment 4).
- `figures/fig5_implant.png` (and `.pdf`): accuracy for A to D and D shuffled, with chance and the upper-bound lines; drift panel; sweep panel (D and C by σ and electrode count).
- `results/exp5_conditions.csv`: `condition, sigma, n_electrodes, decoder, image, accuracy, median_rank` (`decoder` is centroid or logistic).
- `results/exp5_image19.json`: for image #19, each condition's 60 currents c_k, the planned and true phosphene positions, true strengths, and each condition's accuracy for that image. The demo's live renderer draws the "current" panel from A and the "improved" panel from D.

## Before running

- Run with `OPENBLAS_CORETYPE=Haswell` if numpy's matrix-multiply check fails (see Setup in the README).
- **Receptive-field frame (confirmed 2026-12-15).** AllenSDK adds fixed offsets when it turns the Gabor grid into degrees, so `azimuth_rf` = Gabor *x* + 50° and `elevation_rf` = Gabor *y* + 10°, where *x* and *y* are degrees from the screen centre. Notebook 18 checks this on the pilot session (median offset 50.0°, 10.6°). The natural scenes fill the middle of the screen, so a field sits at (`azimuth_rf` − 50, `elevation_rf` − 10) degrees from the image centre, up positive. The kept fields cluster from −2 to 10° across and −8 to 0° up (middle half). This assumes the scenes and the Gabors are warped the same way on the screen; near the centre, where the fields are, any difference is small.
- **Swapped columns:** not swapped when read through AllenSDK (see Data).

## Result (notebook 18)

Logistic decoder; chance 0.85%, real vision 87% from the same 297 units.

- **Brightness code (A, B): chance** in every setting (0.5 to 1.1%). A unit's response barely follows the brightness over its field (median correlation 0.14 across images).
- **Decoder-judged code: about 5.6 times chance for C (4.8%) and 5 for D (4.2%)** in the main implant. Scored by a different decoder, it does better, so it is not gaming its judge. Shuffling field centres between units lowers it (C 3.5%, D 3.1%; with the centroid decoder C does not drop) but leaves it well above chance: nearby units barely share image preferences (0.14 against 0.04 for far pairs).
- **More, smaller phosphenes help, and only then does recording pay:** D rises to 9.0% (240 electrodes) and 14.6% (960) at σ = 2.5°, and to 6.1% and 7.1% at σ = 5°; flat near 3.3% at σ = 10°. C stays at 2.9 to 5.1% everywhere. Recording helps with 240 or more electrodes at σ ≤ 5°, makes no difference with 60, and hurts at σ = 10° with 960 (3.2% against 4.3%). With 240 or more electrodes, the pattern fits the 3° mapping error measured against the phosphene size σ.
- **Drift has no clear cost:** in the main implant the old calibration predicts responses 3 times worse, but D's accuracy moves by at most 1.4 points (main implant 4.2%, 5.0%, 4.5%; at 960 electrodes and σ = 2.5° 14.6% before, 13.2% old calibration, 14.3% recalibrated, with no drop for the centroid decoder).

## Open design points

- **Time window.** The model uses one 0 to 250 ms count. Stimulation skips the retina and LGN, so evoked responses come earlier than image responses, and a burst of inhibition usually follows. A later version could model time; experiment 1's onsets already give the page's timing step.
- **What the "improved" picture shows.** A brightness-coded phosphene image is a fair picture of what a user would see. A decoder-judged pattern may not look like the image at all, even when V1 "says" the right image. The page should say this rather than pretend the improved picture is a percept.
- **One patch of visual field.** The recorded units cover about 25° × 15°, so the implant only "sees" a small part of each image. Some images will have little structure there.

## Caveats for the write-up

- **The stimulation model is a hypothesis.** It is supported for location (Chen 2020) and non-selectivity (Histed 2009), but it ignores axon activation far from the tip, current spread that depends on layer, and adaptation.
- **Mouse, not human.** Mouse V1 has coarser retinotopy and mixed orientation tuning, and Orion sits on the human cortical surface rather than in it.
- **Pseudo-population.** Units pooled across mice share no noise correlations.
- **The decoder is a stand-in for perception.** "The decoder reads #19" is not "the user sees a bird".
