# Multi-regional decoding over time in the mouse visual system

We ask how early after a natural image appears each part of the mouse visual system carries enough spikes to tell which image it was. We use the Allen Visual Coding Neuropixels dataset. The paper is in `paper/` (`paper.pdf`).

## Summary (QDAFI)

**Question.** How soon after a natural image appears can each area of the mouse visual system tell which image it is, and how long after it first responds?

**Data.**
- Allen Visual Coding Neuropixels (Brain Observatory 1.1): 6 mice, all 8 areas (LGN, LP, V1, LM, RL, AL, PM, AM).
- 118 natural images, each shown 50 times for 250 ms, back to back.
- Spikes counted from image onset to *t* ms, for *t* = 10–250 ms.

**Analysis.**
- Decoding: nearest-centroid with 5 round-robin folds, on 100 random picks of 20 units per area.
- Information onset: the first window that stays above a block-shuffled chance threshold of 1.30% (chance is 0.85%).
- Response onset: when the same 20 units first change their firing. The gap is information onset minus response onset.
- Hierarchy tests: within-mouse slopes against the anatomical hierarchy score, with *p*-values from all 40,320 ways of reassigning the scores.
- Further analyses: repeats (response size and decoding timing, with a gratings replication), pooling across areas, a simulated implant, PCA dimensions, and image content (notebooks A–D).

**Findings.**
- **Experiment 1 (decoding over time):** information onset rises with hierarchy score: LGN 58 ms; V1, LM, AL and RL 68–76; AM 88; PM 98; LP 127. That is 36 ms per unit of score, *p* = 0.066, or 0.008 without LP (chosen post hoc). It holds with 10 or 40 units, with only still periods, and with logistic regression.
- **Experiment 2 (response onset and gap):** firing changes 19–49 ms before the image can be named (LP 75 ms). The gap tends to grow up the hierarchy (*p* = 0.11), and part of it is built in, because the response test is more sensitive than the decoder.
- **Experiment 3 (repeats):** a repeat two images earlier shrinks the late cortical response by 5–14%, fading over 2–5 s. Repeats are named less often by 250 ms, but not sooner. Fritsche et al. (2022) replicates on gratings in V1.
- **Experiment 4 (pooling):** pooling all online areas (20 units each) reaches 50% correct by 250 ms, against 36% for the best single area, because it has more units. With the total fixed at 40 units, spreading them across areas does worse than the best single area (21% vs 27% at 250 ms), with either decoder.
- **Experiment 5 (simulated implant, repository only):** the brightness code is at chance. A code chosen with the decoder as judge reaches 4.8%, about 5.6 times chance. Recording-based calibration helps only with 240 or more small phosphenes, reaching up to 15%, against 87% for real vision.
- **PCA:** identity starts in 2–4 dimensions at 80 ms and spreads to 5–10 by 250 ms, with no hierarchy trend.
- **Image content (A–D):** images with more fine detail are recognized a few ms later (+0.12, *p* = 0.009), which accounts for the edge result. Two separate halves of the units and logistic regression both show it.

**Interpretation.**
- The timing of information, not just of spikes, follows the hierarchy, loosely. LM, AL and RL come online with V1, which fits parallel rather than serial routing.
- Early spikes say *that* something changed. Identity builds over the next 19–49 ms (75 in LP), coarse first and fine later, along a growing number of dimensions.
- Adaptation changes how much an area knows, not when it starts knowing.
- Other decoders: both decoders used are linear models of spike counts, and they agree on onsets, so more flexible decoders should raise accuracy without moving onsets much. A decoder that uses spike timing within the window is the one most likely to find identity earlier. The fine-detail lag is the result most likely to depend on the decoder.

**Contributions.**
- **Georgia Dawahare:** the project and its question; the decoding pipeline; experiments 1–5 and the PCA analysis; Figures 1–3 and 4A–B; the demo; review and merging of A–D; the paper.
- **Albin Rahman:** the image-content question and notebooks A–D, built on that pipeline (the mouse view, the speed measure, the shuffle test, the coarse-to-fine bands and the C/D checks); the demo's fine-detail view; revisions to the paper's image-content, other-decoders and declarations sections.
- Both authors reviewed and corrected each other's analyses.

## Experiments and notebooks

1. **Decoding over time (core):** notebooks 03 to 11.
2. **Latency, jitter and the response gap:** notebooks 12 and 13.
3. **Repeats:** response size (14), decoding timing (15) and the gratings replication (16, spec: `docs/experiment3c.md`).
4. **Pooled decoding:** notebook 17 (spec: `docs/experiment4.md`).
5. **Simulated implant (add-on):** notebook 18 (spec: `docs/experiment5.md`).
- **Dimension reduction:** notebook 19.
- **Image content (added question):** notebooks A to D.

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
- `notebooks/20_decoder_comparison.ipynb`: experiment 1 with Poisson naive Bayes and shrinkage LDA on the first 20 picks, each with its own shuffle threshold; compares discrimination latency, accuracy, hierarchy slope, and gap with nearest-centroid; saves `results/e6_decoder_comparison.csv` and `data/derived/e6_decoders.npz` and writes `figures/fig7_decoders.pdf` and `.png` (about 50 minutes on 4 cores)
- `notebooks/21_figure4cd.ipynb`: redraws notebook B's coarse-vs-fine panels from `results/B_fine_detail_curves.csv` in the paper's figure style; writes `figures/fig4cd.pdf` and `.png` (seconds)
- `notebooks/image_features.py`: properties of the natural images (brightness, contrast, edges at pixel and mouse scale, dark share, orientation bias, distinctiveness, screen change between images, contrast in coarse, medium and fine spatial-frequency bands), measured on the images as shown and blurred to mouse acuity
- `notebooks/image_speed.py`: per-image decoding speed (time to half from the measured guessing level) and the shuffle tests that notebooks A to D share
- `notebooks/A_image_properties.ipynb`: the first of the lettered notebooks A to D, an added question rather than one of the planned experiments: whether some images become readable sooner than others, and whether the image properties predict it, alone, at equal response strength and with the other properties held fixed; also whether a bigger screen change from the previous image speeds up a single showing. Uses notebook 04's units; saves per-image and per-showing rank scores and the image properties to `data/derived/` (about 25 minutes)
- `notebooks/B_coarse_to_fine.ipynb`: B: which scale of detail goes with later reading (contrast split into coarse, medium and fine spatial-frequency bands), and how the lag unfolds over time; reads A's results and saves the band contrasts to `data/derived/`, and the numbers the demo's fine-detail view plays to `results/` (about 5 minutes)
- `notebooks/C_unit_halves.ipynb`: C: A and B's main tests repeated with each area's units split into two halves with no unit in common; saves the halves' rank scores to `data/derived/` and the over-time curves the demo draws to `results/` (about 5 minutes)
- `notebooks/D_logistic_regression.ipynb`: D: the same tests with the logistic regression decoder (notebook 10's penalty, 5 picks), against nearest-centroid on the same picks; saves the rank scores to `data/derived/` and the over-time curves the demo draws to `results/` (about 40 minutes the first time, then 2)
- `demo/index.html`: the page for the talk and the supplementary material. The visualizations tab has the onsets demo with its edge-case views and the implant sim with the encoding pipeline; the results tab (`#results`) has one card per experiment, with its findings redrawn from `results/`. One self-contained file: open it in a browser and edit it directly. The 3D mouse brain loads three.js from a CDN; offline it falls back to a 2D map
- `demo/embed_results.py`: pastes the `results/` tables into `demo/index.html` for the results tab; run it from the repo root after rerunning a notebook that writes to `results/`
- `paper/`: the paper in LaTeX (`paper.tex`, `references.bib`); `paper/build.sh` runs latexmk and writes `paper/paper.pdf`
- `figures/`: figures for the paper and talk
- `results/`: small result tables the demo reads (tracked by git, unlike `data/`). Notebooks 11 to 19 and A to D each write the numbers behind their figure here, in a cell after the figure
- `data/`: Allen cache and derived arrays (not tracked by git)
