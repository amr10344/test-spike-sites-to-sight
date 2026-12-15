# Experiment 5: could a simulated implant make V1 "say" the right image?

Planned add-on, after experiment 4. Spec written 2026-12-14. Sections 1 (data), 2 (implant, true brain, calibration) and 3 (encoders, conditions A to D) done 2026-12-15 in notebook 18. It feeds the "implant improvements" view of the demo page.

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
- g_j: the unit's gain, set so that the largest possible evoked count equals the unit's largest mean count to any natural image
- d_jk: the distance in degrees between unit j's receptive-field centre and phosphene k
- a_k: electrode k's true strength (1 on average; see "hidden truth" below)

Each simulated trial adds Poisson noise: the count is drawn with mean r_j.

The sum is the whole model. In words: each electrode drives every unit whose receptive field sits near its phosphene, all by the same amount, in proportion to current. Nothing in it knows what the image looks like.

These papers are cited from memory. Check the details before quoting them in the paper.

## Data

- **Units:** V1 units in the six experiment-1 sessions with a significant receptive field that lies on the screen. Checked 2026-12-14 from the Allen cache files on S3 (`brain_observatory_1.1_analysis_metrics.csv`, with the AllenSDK default quality filters): **308 of 445 V1 units**. Per session: 719161530: 37, 750749662: 38, 754312389: 66, 755434585: 63, 756029989: 40, 791319847: 64.
  - In that csv, the `p_value_rf` and `on_screen_rf` columns look swapped: `p_value_rf` holds True/False and `on_screen_rf` holds numbers between 0 and 1. **Checked 2026-12-15:** read through AllenSDK's `get_unit_analysis_metrics_by_session_type`, they are not swapped.
  - **Notebook 18 keeps 297 units** (34, 37, 66, 60, 38, 62 per session), starting from notebook 02's 425 V1 units so every unit has spike counts. One unit has no map and is not kept. Decoding their real 0 to 250 ms responses gives 79.5% correct: the upper bound.
- **Receptive fields:** `azimuth_rf`, `elevation_rf` (centre, degrees) and `area_rf`. These V1 units cluster in a small patch: azimuth 48 to 60°, elevation 3 to 10° (middle half). Their fields are large: median area 500 deg², about 25° across.
- **Pseudo-population:** one session has at most 66 such units, so pool the 308 units across the six mice. Match trials by image and showing number (showing n of image i in one mouse goes with showing n of image i in another). This is standard practice, but it removes correlated noise between units; say so in the write-up.
- **Decoder:** the experiment-1 nearest-centroid decoder (`notebooks/decoding.py`), trained on real responses to the 118 images in the 0 to 250 ms window. Real-response accuracy on this pool is the **upper bound**.

## Design

### The implant

- 60 electrodes. Their phosphenes sit on a 6 × 10 grid that tiles the visual-field patch covered by the 308 receptive fields, plus a margin of one σ.
- The image is shown to the implant's camera. Only the part of the image under the phosphene grid matters, because the recorded units only see that part.
- Phosphene spread σ: 5° in the main run; sweep 2.5, 5, 10°.

### Hidden truth versus what the device believes

To show what recording adds, the simulated brain differs from the device's assumptions:

- each electrode's true strength a_k is drawn from a log-normal with spread 0.5 (some electrodes are weak, some strong, some nearly dead)
- each true phosphene position is shifted from its planned grid position by a random 3° (mapping error)

A device **without recording** assumes a_k = 1 and the planned positions. A device **with recording** estimates both. It stimulates one electrode at a time, 20 test pulses each, records the 308 units (with Poisson noise), and fits a_k and p_k by least squares.

### Encoders: how the device turns image #i into currents c

1. **Brightness code (today's standard).** c_k = the image's mean brightness under phosphene k, scaled to 0 to 1. Orion-style systems work this way.
2. **Decoder-judged code (needs recording).** The device uses its model of the brain to pick c that makes the predicted response closest to the decoder's centroid for image i. The model is linear in c, so this is a bounded least-squares problem (`scipy.optimize.lsq_linear` with bounds 0 to 1). A margin version, which also pushes the response away from the nearest wrong centroid, is optional.

### Conditions

| | Device's model of the brain | Encoder |
|---|---|---|
| A. Today | assumed (a = 1, planned positions) | brightness |
| B. + mapping and calibration | fitted from recording | brightness |
| C. + better code, no recording | assumed | decoder-judged |
| D. + both | fitted from recording | decoder-judged |

For each condition and each of the 118 images: simulate 50 trials from the **true** brain, decode each trial, and report top-1 accuracy and the rank of the correct image.

### Drift (step 2 of the page)

After calibration, redraw a_k with 30% change and shift positions a further 1° (months of drift). Compare "keep the old calibration" against "recalibrate from recording". Run this for D only.

### Controls (required)

- **Gaming the judge.** The decoder-judged code is optimised against the same decoder that scores it, so it could exploit the decoder's quirks rather than make a good V1 pattern. Optimise against centroids from half the real trials, then score with (a) centroids from the other half and (b) the logistic-regression decoder from notebook D. Report (b) as the main number for C and D.
- **Location shuffle.** Shuffle the units' receptive-field centres and rerun D. If accuracy stays high, the result comes from something other than retinotopy, which would be a bug.
- **Upper bound.** Decoding real responses of the same 308 units, as above.

## Outputs

- `notebooks/18_implant_simulation.ipynb` (17 is experiment 4).
- `figures/fig5_implant.png`: accuracy for A to D, with chance, a shuffle-control bar and the upper-bound line; drift panel beside it.
- `results/exp5_conditions.csv`: `condition, sigma, image, accuracy, median_rank`.
- `results/exp5_image19.json`: for image #19, each condition's 60 currents c_k and true phosphene positions. The demo's live renderer draws the "current" panel from A and the "improved" panel from D.

## Before running

- Run with `OPENBLAS_CORETYPE=Haswell` if numpy's matrix-multiply check fails (see Setup in the README).
- **Receptive-field frame (confirmed 2026-12-15).** AllenSDK adds fixed offsets when it turns the Gabor grid into degrees, so `azimuth_rf` = Gabor *x* + 50° and `elevation_rf` = Gabor *y* + 10°, where *x* and *y* are degrees from the screen centre. Notebook 18 checks this on the pilot session (median offset 50.0°, 10.6°). The natural scenes fill the middle of the screen, so a field sits at (`azimuth_rf` − 50, `elevation_rf` − 10) degrees from the image centre, up positive. The kept fields cluster from −2 to 10° across and −8 to 0° up (middle half). This assumes the scenes and the Gabors are warped the same way on the screen; near the centre, where the fields are, any difference is small.
- **Swapped columns:** not swapped when read through AllenSDK (see Data).

## Open design points

- **Time window.** The model uses one 0 to 250 ms count. Stimulation skips the retina and LGN, so evoked responses come earlier than image responses, and a burst of inhibition usually follows. A later version could model time; experiment 1's onsets already give the page's timing step.
- **What the "improved" picture shows.** A brightness-coded phosphene image is a fair picture of what a user would see. A decoder-judged pattern may not look like the image at all, even when V1 "says" the right image. The page should say this rather than pretend the improved picture is a percept.
- **One patch of visual field.** The recorded units cover about 25° × 15°, so the implant only "sees" a small part of each image. Some images will have little structure there.

## Caveats for the write-up

- **The stimulation model is a hypothesis.** It is supported for location (Chen 2020) and non-selectivity (Histed 2009), but it ignores axon activation far from the tip, current spread that depends on layer, and adaptation.
- **Mouse, not human.** Mouse V1 has coarser retinotopy and mixed orientation tuning, and Orion sits on the human cortical surface rather than in it.
- **Pseudo-population.** Units pooled across mice share no noise correlations.
- **The decoder is a stand-in for perception.** "The decoder reads #19" is not "the user sees a bird".
