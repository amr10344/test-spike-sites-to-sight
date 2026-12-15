# Experiment 4: how decodable is the image, given which areas are online?

Planned for after experiment 3. Spec written 2026-12-07. Done 2026-12-15 in `notebooks/17_pooled_decoding.ipynb`, with the fixed-total control below added.

## Question

At each time t after image onset, how accurately can we tell which of the 118 images was shown if we decode from all the areas that have already passed their onset together, rather than from one area at a time?

This feeds a live line in the demo, such as "image identity: 9% correct from 3 areas (chance 0.85%)". Chance is 1/118 ≈ 0.85%.

## Design

Reuse experiment 1's pipeline wherever possible (`notebooks/decoding.py`):

- nearest-centroid decoder on z-scored spike counts
- cumulative windows from image onset to t, with t = 10 to 250 ms in the same steps as experiment 1
- 5 round-robin folds: the nth showing of each image goes to fold n mod 5
- block-aware shuffle null with a Bonferroni threshold, the same as in notebook 05: luck is a bell curve with the shuffles' mean and spread. The threshold is the accuracy luck exceeds only 0.05 / (number of windows) of the time.

### Pooled decoder (per mouse, per t)

1. Find the "online" set S(t): the areas whose onset in this mouse is at or before t. Use each mouse's own onsets, not the group means. |S| is the number of areas in S(t).
2. Do this twice, giving two curves:
   - with **response onset** (when the area first fires, from notebook 13)
   - with **information onset** (when the area first beats chance, from notebook 05)
3. Draw 20 units from each area in S(t) and join them into one population of 20·|S| units. Decode.
4. Repeat for 100 random draws of units. Report the median accuracy.

### Unit-count control (required)

Pooled accuracy can rise just because there are more units, even if adding areas brings nothing new. To check, for each t, decode with the same total number of units (20·|S|) drawn from a single area:

- V1
- the best single area in S(t)

The question is whether pooling across areas beats the same number of units from one area. If a single area has fewer than 20·|S| units, use all it has and say so.

### Coverage

The main analysis uses only the mice in which all 8 areas pass the 20-unit cutoff. If fewer than 3 mice qualify, stop and decide before going further. The fallbacks are:

- (a) use 10 units per area for this experiment
- (b) use all 6 mice, with each mouse contributing only the areas it has

**Count (checked 2026-12-07 from `data/derived/scene_counts_*.npz`):** 8 of the 48 mouse-areas fall below 20 units, so **3 mice qualify** (750749662, 755434585, 756029989). That is exactly the minimum, so the main analysis can go ahead without a fallback.

| Session | Areas below 20 units |
|---|---|
| 719161530 | RL 10, AL 9, PM 18 |
| 750749662 | none |
| 754312389 | LP 0, LM 14 |
| 755434585 | none |
| 756029989 | none |
| 791319847 | LGN 8, LP 9, PM 17 |

## Outputs

- `notebooks/17_pooled_decoding.ipynb`: a short notebook (15 and 16 are experiment 3, parts B and C).
- `figures/fig4_pooled.png`: accuracy against t for four curves, with chance and threshold lines, and the mean over mice with a spread. The curves are:
  - pooled, response-onset set
  - pooled, information-onset set
  - unit-matched single area, V1
  - unit-matched single area, the best area in S(t)
- `results/exp4_pooled_curves.csv`: what the demo reads. Columns: `mouse, t, curve, n_areas, n_units, median_acc`, plus `area` (the area a single-area curve used) and `threshold` (luck for that many units). Curve names end in `_response` or `_information`. `results/` is a new folder tracked by git. It is kept apart from `data/`, which git ignores.

## Before running

- Notebook 17 needs each mouse's information onsets (saved by notebook 05) and response onsets (saved by notebook 13). They are in `data/derived/` on this Mac (notebook 13 rerun 2026-12-14 with the response-onset line set from the data, matching the committed notebook); on a fresh machine, run notebooks 04, 05 and 13 first.
- Run with `OPENBLAS_CORETYPE=Haswell` if numpy's matrix-multiply check fails (see Setup in the README). The check never fails on Apple Silicon.
- Notebooks 04, 05 and 13 read notebook 02's spike counts, so on a fresh machine run 02 before them.
- **Which onsets:** information onset is `session_onset` in `e1_onsets_all_sessions.npz` (notebook 05, the strict level); response onset is `session_response_onset` in `e2_response_gap.npz` (notebook 13). Both are sessions × areas, in `project.AREAS` order.
- **NaN means never online.** In the 3 qualifying mice every area has enough units, so a NaN onset means the area never reliably beat luck (or never responded); it never joins S(t). One such case exists: LP's information onset in 755434585.
- **Recompute the luck threshold for each population size.** Notebook 05's shuffle null was built for 20 units. A pool of 20·|S| units, and each unit-matched control, needs its own shuffles, because luck's spread can change with the number of units.

## Result (notebook 17)

- With the total fixed at 40 units, the pool is behind 40 units from the best single online area (LGN or V1) in every mouse with an area online at every window from 60 ms (2 mice at 60 ms with information onsets), for both onset types: on average 1.5 to 1.6 points at 60 ms, 6 to 7 points at 250 ms.
- The 20-units-per-area pool beats the best single area only from 100 ms on (in 2 of 3 mice at 90 ms), where every single-area control is capped (52 to 82 units against 120 to 160), so that is more units, not more areas.
- Response and information onsets give nearly the same curves (LP never comes online by information onset in 755434585, so that mouse pools 7 areas instead of 8).
- Logistic regression (follow-up, 40 units, information onsets, 5 windows, 10 draws, online areas only) gives the same answer, with a wider gap from 100 ms on: the pool is behind the better of LGN and V1 in every mouse at every window, by 1.5 points at 60 ms to 7.4 at 250 ms.

## Open design points

- **The control runs out of units (resolved: the fixed 40-unit control was added).** Every V1 recording in the 3 qualifying mice has fewer than 80 units (52, 75 and 51 in sessions 750749662, 755434585 and 756029989), and 80 is what a pool of 4 areas needs. In those sessions, the V1 control stops being unit-matched once 3 to 4 areas are online. Even the largest single area (142 units, LP in 750749662) runs out by 8 areas (160 units). The comparison is fair only while |S| is small. Fix adopted: a second control at a fixed total of 40 units, split as evenly as possible across S(t), against 40 units from V1 and from the best online area with 40 or more units. It stays matched at every t, and it carries the main conclusion.
- **Three mice is a thin spread.** The figure's spread across mice rests on n = 3.

## Caveats for the write-up (results or limitations)

- **Unit count.** Pooled accuracy rises partly because there are more units, not only more areas. Report the unit-matched control next to the pooled curve. Claim a benefit from combining areas only where pooled beats the control, and say where the control was capped.
- **Coverage.** The main result comes from the 3 of 6 mice in which all 8 areas pass the 20-unit cutoff. State any fallback used.
- **Estimated onsets.** The online sets come from estimated onsets, which carry their own noise, especially LP's.
