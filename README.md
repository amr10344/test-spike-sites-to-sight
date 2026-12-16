# Multi-regional decoding over time in the mouse visual system

We ask how early after a natural image appears each part of the mouse visual system carries enough spikes to tell which image it was. We use the Allen Visual Coding Neuropixels dataset.

## Draft QDAFI

- **Q:** How soon after a natural image appears can each area of the mouse visual system tell which image it is?
- **D:** We measure how accurately a decoder identifies which of 118 natural images was shown (y), using spikes from only the first t milliseconds after the image appears (x, from 10 to 250 ms). We do this separately for the thalamus (LGN, LP) and six visual cortex areas, in Allen Neuropixels recordings.
- **A:** Assumption: if visual areas work like a relay, an area can only know what's on screen after the areas feeding it do, and neurons' response delays already grow step by step along the hierarchy (Siegle et al. 2021). Prediction: the time at which image identity becomes readable should grow with each area's rank in the hierarchy, and may lag behind response onset, because the first spikes may signal only that something changed, not what it is.
- **F (predicted):** information arrives first in LGN and V1 and later in higher areas, trailing each area's first spikes by some tens of milliseconds.
- **F (found so far, notebooks 05, 06 and 13):** LGN is first (58 ms, mean over mice). V1, LM, AL and RL follow close together (68 to 76 ms, too close to order), PM and AM come later (88 to 98 ms), and LP is latest (127 ms, from 3 of 4 mice; in the fourth it never beat luck). Within each mouse, going from V1 to AM adds about 29 ms, but with all 8 areas this trend is borderline (*p* = 0.066; 0.008 without LP, which was left out after seeing it). The image becomes readable about 20 to 50 ms after each area's firing first changes (75 ms in LP). That gap tends to grow up the hierarchy, but not significantly (*p* = 0.11 to 0.15; 0.022 without LP's single 210 ms onset, again chosen after seeing it).
- **F (found, experiments 3 to 5, notebooks 14 to 18):**
  - *Repeats (3):* seeing the same image two images earlier makes the late response (80 to 250 ms) 5 to 14% smaller in all six cortical areas, fading with a time constant of 7 to 21 images (2 to 5 s); the thalamus barely shows it. No shift in when a repeat becomes readable is detected (mean onset shift −2.5 ms, *p* = 0.66; the test would catch a 9 ms shift only half the time, so shifts of up to about 10 ms can't be ruled out), but by 250 ms it is named less often (0.8 points fewer correct, *p* = 0.001). On static gratings, Fritsche et al.'s (2022) result replicates in V1 (same-orientation response 0.89 of orthogonal, paper 0.90; slow fade 9.3 gratings, paper 9.1), and the natural-image measure finds a similar fade on gratings (in V1; less so area by area).
  - *Pooling (4):* combining the areas already online doesn't help. With 40 units in total, units spread across the online areas decode worse than 40 units from the best single area (LGN or V1), in all 3 mice with every area recorded, from 60 to 70 ms on; pooling looks better only when it simply has more units.
  - *Implant (5, add-on):* in a model where stimulation drives V1 units by where their receptive fields are, today's brightness code is at chance. A code chosen with the decoder as judge reaches about 5 times chance (4 to 5%, against 87% for real vision); recording-based calibration adds to it only with 240 or more small phosphenes (up to 15%).
- **I:** If confirmed, the timing of information, not just of spikes, follows the hierarchy. If higher areas turn out as fast as V1, that would fit the thalamus feeding several cortical areas in parallel rather than one chain. Experiments 3 and 4 add that a recent repeat shrinks the late response and makes the image slightly harder to name by 250 ms, without a detectable change in when it first becomes readable; and that, for a fixed number of units and a linear decoder, the best single area (LGN or V1) beats a mix of the online areas: the other areas carry less per unit, and whatever they add doesn't make up for it.

## Planned experiments

1. **Decoding over time (core):** decoding accuracy against time after image onset, per area. Done: notebooks 03 to 11.
2. **Latency and jitter:** when each area first fires after a flash, how much that varies, and how far image identity trails it. Done: notebooks 12 and 13.
3. **Repeats:** whether seeing an image a few presentations earlier changes response size (part A) and decoding timing (part B), plus a replication of Fritsche et al. (2022) with static gratings (part C, spec: `docs/experiment3c.md`). Done: notebooks 14 to 16. A recent repeat shrinks the late cortical response (by 5 to 14%, with a time constant of 2 to 5 s) and makes the image slightly harder to name by 250 ms, but no shift in when it becomes readable is detected; the grating replication matches the paper in V1.
4. **Pooled decoding (after experiment 3):** how well the image can be decoded at each moment from all the areas that are already online, compared with the same number of units from one area. Spec: `docs/experiment4.md`. Done: notebook 17. With the total fixed at 40 units, spreading them across the online areas decodes worse than 40 units from the best single area (LGN or V1), in all 3 mice with every area recorded, from 60 ms on (70 ms for one mouse with information onsets, when its first area comes online); pooling only looks better when it simply has more units. Logistic regression gives the same answer.
5. **Simulated implant (add-on):** a modelled 60-electrode implant stimulating V1. Can the decoder read which image it tried to show, and how much do recording-based calibration and a decoder-judged stimulation code help? Spec: `docs/experiment5.md`. Done: notebook 18. Under a location-only stimulation model, today's brightness code is at chance; a code chosen with the decoder as judge gets about 5 times chance (4 to 5%, against 87% for real vision). Recording-based calibration helps only with many small phosphenes (240 or more electrodes, σ ≤ 5°), reaching 15% with 960 electrodes at σ = 2.5°.

## Setup

```
conda env create -f environment.yml
conda activate spike-sites-to-sight
jupyter lab
```

If a notebook stops with "numpy's matrix multiply gives wrong answers on this CPU", quit Jupyter and start it again with `OPENBLAS_CORETYPE=Haswell jupyter lab`. (numpy 1.23's built-in math library has a bug on some newer Intel processors that silently gives wrong results.)

If you made the environment before, run `conda env update -f environment.yml` after pulling, so it picks up new packages (scikit-learn, from notebook 10 on).

Then open `notebooks/01_check_session.ipynb`. The first run downloads about 2.2 GB into `data/` (gitignored); notebook 02 downloads the other five sessions (about 13 GB; about 15 GB in all).

## Layout

- `environment.yml`: the conda environment
- `docs/experiment3c.md`: plan for experiment 3, part C (gratings replication of Fritsche et al. 2022)
- `docs/experiment4.md`: plan for experiment 4 (pooled decoding across online areas)
- `docs/experiment5.md`: plan and result for experiment 5 (simulated implant, decoder as judge)
- `notebooks/project.py`: settings the notebooks share (sessions, areas, cache location)
- `notebooks/decoding.py`: the nearest-centroid and logistic regression decoders (and the right image's rank for every showing), data loading, timing measures and the shuffle and hierarchy tests the decoding notebooks share
- `notebooks/01_check_session.ipynb`: loads one session and checks the facts the plan depends on
- `notebooks/02_spike_counts.ipynb`: counts spikes in 10 ms bins for every natural-image presentation in all six sessions and saves them to `data/derived/`
- `notebooks/03_pilot_decoding.ipynb`: pilot of experiment 1, decoding the image from LGN and V1 over growing time windows
- `notebooks/04_decoding_all_areas.ipynb`: experiment 1, decoding over time in all eight areas of all six sessions (20 units each, 100 random picks); saves the accuracies to `data/derived/`
- `notebooks/05_information_onset.ipynb`: experiment 1, when each area first beats luck (shuffled-label threshold), with time to half, within and across sessions; saves the onsets to `data/derived/`
- `notebooks/06_hierarchy.ipynb`: experiment 1, whether onset grows with each area's anatomical hierarchy score (Siegle et al. 2021), within each mouse, with firing rate as a control
- `notebooks/07_previous_image.ipynb`: experiment 1 control, how much each area still carries the previous image, and whether same-image repeats shift the onsets; saves the previous-image accuracy to `data/derived/`
- `notebooks/08_unit_counts.ipynb`: experiment 1 control, onsets and the hierarchy trend with 10 and 40 units per area instead of 20
- `notebooks/09_running.ipynb`: experiment 1 control, onsets and the hierarchy trend using only showings when the mouse was still, against a matched random set
- `notebooks/10_logistic_regression.ipynb`: experiment 1 with logistic regression as the decoder (penalty chosen on the pilot session), compared with nearest-centroid on the same units; saves the results to `data/derived/` (about 40 minutes)
- `notebooks/11_figure1.ipynb`: draws the paper's Figure 1 (accuracy over time, onset against hierarchy, previous vs current image) from saved results; writes `figures/fig1.pdf` and `figures/fig1.png`
- `notebooks/12_flash_latency.ipynb`: experiment 2, part 1: response latency and spike-timing jitter to full-field flashes, per area and per unit; checks against Siegle et al. (2021); saves the flash counts, latencies and per-unit table to `data/derived/`; writes `figures/fig2ab.pdf` and `.png`
- `notebooks/13_response_gap.ipynb`: experiment 2, part 2: response onset to natural images per unit and area, the gap to experiment 1's information onset within each mouse, and Figure 2C (`figures/fig2c.pdf` and `.png`); saves each unit's PSTH, the onsets and gaps (`e2_response_gap.npz`) and a per-unit table to `data/derived/`
- `notebooks/14_repeat_size.ipynb`: experiment 3, part A: how much a recent repeat of the same image shrinks each area's early (30-80 ms) and late (80-250 ms) response, and how fast that fades with distance (τ); writes Figure 3A and 3B (`figures/fig3ab.pdf` and `.png`) and saves the fits to `data/derived/` (about 10 minutes)
- `notebooks/15_repeat_timing.ipynb`: experiment 3, part B: whether a recent repeat (2 to 5 images back) makes the image readable sooner, against far showings of the same image as a matched baseline; writes Figure 3C (`figures/fig3c.pdf` and `.png`) and saves the results to `data/derived/` (about 17 minutes)
- `notebooks/16_gratings_repeat.ipynb`: experiment 3, part C: replication of Fritsche et al. (2022) on the static gratings (the same ÷ orthogonal adaptation ratio, 1 to 20 gratings back, with one- and two-exponential fits), and part A's fade measure on exact grating repeats; saves the grating counts and results to `data/derived/` and writes Figure 3D (`figures/fig3d.pdf` and `.png`); reads notebook 02's spike counts and notebook 14's fits, so run those first (about 11 minutes the first time, then 7)
- `notebooks/17_pooled_decoding.ipynb`: experiment 4: the image decoded from all areas online at each moment (by response or information onset), against the same number of units from one area and against a fixed 40 units, with a logistic-regression follow-up; writes `results/exp4_pooled_curves.csv` and Figure 4 (`figures/fig4_pooled.pdf` and `.png`); reads notebook 02's spike counts and the onsets of notebooks 05 and 13, so run 02, 04, 05 and 13 first (about 15 minutes)
- `notebooks/18_implant_simulation.ipynb`: experiment 5: a simulated implant stimulating the V1 units with on-screen receptive fields (pooled over the six mice); brightness and decoder-judged codes, with and without recording-based calibration, scored by nearest-centroid and logistic decoders; location shuffle, drift, and a sweep over phosphene spread and electrode count; saves the pooled units to `data/derived/`, writes `results/exp5_conditions.csv`, `results/exp5_image19.json` and Figure 5 (`figures/fig5_implant.pdf` and `.png`); reads notebook 02's spike counts, so run 02 first (about 4 minutes)
- `notebooks/19_pca_dimensions.ipynb`: dimension reduction: experiment 1's decoder restricted to the first k principal components of the image centroids, the number of components needed for 80% of each area's accuracy (k80) over time and against the hierarchy, with an accuracy-matched check; saves `data/derived/pca_dimensions.npz` and writes `figures/fig6_pca.pdf` and `.png`; reads notebook 02's spike counts and notebook 04/05's picks and threshold (about 10 minutes on 4 cores)
- `notebooks/image_features.py`: properties of the natural images (brightness, contrast, edges at pixel and mouse scale, dark share, orientation bias, distinctiveness, screen change between images, contrast in coarse, medium and fine spatial-frequency bands), measured on the images as shown and blurred to mouse acuity
- `notebooks/image_speed.py`: per-image decoding speed (time to half from the measured guessing level) and the shuffle tests that notebooks A to D share
- `notebooks/A_image_properties.ipynb`: the first of the lettered notebooks A to D, an added question rather than one of the planned experiments: whether some images become readable sooner than others, and whether the image properties predict it, alone, at equal response strength and with the other properties held fixed; also whether a bigger screen change from the previous image speeds up a single showing. Uses notebook 04's units; saves per-image and per-showing rank scores and the image properties to `data/derived/` (about 25 minutes)
- `notebooks/B_coarse_to_fine.ipynb`: B: which scale of detail goes with later reading (contrast split into coarse, medium and fine spatial-frequency bands), and how the lag unfolds over time; reads A's results and saves the band contrasts to `data/derived/`, and the numbers the demo's fine-detail view plays to `results/` (about 5 minutes)
- `notebooks/C_unit_halves.ipynb`: C: A and B's main tests repeated with each area's units split into two halves with no unit in common; saves the halves' rank scores to `data/derived/` and the over-time curves the demo draws to `results/` (about 5 minutes)
- `notebooks/D_logistic_regression.ipynb`: D: the same tests with the logistic regression decoder (notebook 10's penalty, 5 picks), against nearest-centroid on the same picks; saves the rank scores to `data/derived/` and the over-time curves the demo draws to `results/` (about 40 minutes the first time, then 2)
- `demo/index.html`: the visualizations page for the talk (onsets demo with its edge-case views, and the implant sim with the encoding pipeline). One self-contained file: open it in a browser and edit it directly. The 3D mouse brain loads three.js from a CDN; offline it falls back to a 2D map
- `paper/`: the paper in LaTeX (`paper.tex`, `references.bib`); `paper/build.sh` runs latexmk and writes `paper/paper.pdf`
- `figures/`: figures for the paper and talk
- `results/`: small result tables the demo reads (tracked by git, unlike `data/`)
- `data/`: Allen cache and derived arrays (not tracked by git)
