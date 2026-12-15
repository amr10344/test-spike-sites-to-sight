---
title: "Multi-regional decoding over time in the mouse visual system"
author: "Georgia Dawahare · Neural Data Science (DS-GA 3001.003), NYU, Fall 2026"
---

::: abstract
**Abstract.** Response latency is known to rise along the mouse visual hierarchy, but latency says when an area becomes *active*, not when its activity says *what* is on the screen. Using Neuropixels recordings from six mice in the Allen Brain Observatory, we decoded which of 118 natural images was shown from 20 simultaneously recorded units in each of eight areas (LGN, LP, V1, LM, RL, AL, PM, AM), using spikes from image onset to *t* ms. The *information onset*, the first *t* from which decoding stays above a shuffle-based chance line, rose with anatomical hierarchy score: LGN 58 ms, V1 68, LM/AL/RL 73–76, AM 88, PM 98 and LP 127 ms (36 ms per unit of score within mice; *p* = 0.066, 0.008 without LP, post hoc). The same units changed their firing 19 to 49 ms earlier (LP 75 ms), and this gap tended to grow up the hierarchy (*p* = 0.11). A recent repeat of an image shrank late cortical responses by 5–14% without making the image readable sooner, and images whose contrast lay mostly in fine detail were read later. Responding and knowing are related but separate clocks.
:::

## Introduction

**Question.** How soon after a natural image appears can each area of the mouse visual system tell which image it is, and how long after it first responds?

**Rationale.** Visual signals enter cortex through the thalamus (LGN) and spread through V1 to a set of higher visual areas that anatomy ranks into a hierarchy (Harris et al. 2019). Siegle et al. (2021) recorded all of these areas at once with Neuropixels probes and found that response latency to a flash rises with this hierarchy score (*r* = 0.95). Latency measures when an area becomes active. It does not measure when that activity carries the identity of the stimulus: the first spikes could signal only that something changed, with content arriving later, as Sugase et al. (1999) found for single neurons in macaque temporal cortex. Time-resolved decoding has tracked when identity becomes readable in human MEG (Cichy et al. 2014) and in single macaque areas (Hung et al. 2005), but those data cannot compare many identified areas recorded at the same time. Decoding studies of the Allen Neuropixels data measured *how well* each area codes natural scenes, with windows of hundreds of milliseconds or more (Xie & Sadeh 2023; Chen et al. 2024), not *how fast*.

If the areas work like a relay, each can only know the image after the areas that feed it, so information onset should rise with hierarchy rank, and it should trail each area's first response. We measured both times on the same units, presentations and mice. We then asked whether a recent repeat of the same image, or the image's spatial detail, changes when identity becomes readable.

## Methods

**Data.** We used the Allen Brain Observatory Visual Coding Neuropixels dataset (Brain Observatory 1.1), loaded with the AllenSDK. Six sessions, one mouse each, recorded all eight areas. In the natural-scenes stimulus, 118 grayscale images are each shown 50 times for 250 ms, back to back in random order, in three blocks (5,900 presentations per mouse). We used every unit the AllenSDK assigns to the eight areas after its default quality filters, and left an area out of a mouse if it had fewer than 20 units, which kept 40 of 48 mouse-areas.

**Decoding over time.** For each presentation and unit we counted spikes from image onset to *t* ms, *t* = 10, 20, …, 250 ms, so each window contains the previous one. A nearest-centroid decoder z-scored each unit on the training presentations, averaged each image's training presentations into a centroid, and assigned each test presentation to the closest centroid. Five folds were dealt round-robin (the *n*th showing of each image in fold *n* mod 5), so slow drift within a session affects every fold equally. Each mouse-area was decoded from 100 random picks of 20 units, so areas with more units had no advantage. Chance is 1/118 = 0.85%.

**Information onset.** We shuffled the image labels within each stimulus block (preserving drift) and decoded again, 20 times per mouse-area, fitted a normal distribution to the shuffled accuracies, and set the threshold at its upper 1 − 0.05/25 point (Bonferroni over 25 windows): 1.30%. A pick's information onset is the first window from which accuracy stays above the threshold through 250 ms; an area's onset is the median over picks.

**Response onset and gap.** For the same 100 picks we computed, in 2 ms bins, each unit's mean firing over all presentations as a z-score against the 20 ms before onset (images run back to back, so there is no gray baseline). Summing the 20 squared z-scores counts decreases in firing as much as increases. A pick's response onset is the start of the first run of three bins above a line that each area's picks cross in only 0.27% of bins 0–20 ms after onset, before any area can respond. The gap is information onset minus response onset, per mouse and area.

**Relation to the hierarchy.** We regressed each measure on the anatomical hierarchy score of Siegle et al. (2021), with one intercept per mouse, so a mouse that is slow in every area does not affect the slope. The *p*-value comes from reassigning the eight scores to the areas in all 8! = 40,320 ways. To ask whether response strength explains a trend, we added the log of each mouse-area's median peak *z* as a second predictor.

**Controls and extensions.** We repeated the decoding with 10 and 40 units, with only presentations when the mouse was still, and with L2-regularized logistic regression (*C* = 0.1), and decoded the *previous* image from the same windows. For flash latency we used the first run of three 2 ms bins above baseline + 3 SD. For repeats we grouped presentations by how many images back the same image last appeared (2–5 back against 51 or more), and fitted exponential decays to early (30–80 ms) and late (80–250 ms) response sizes. For image content we computed, per image, the time to reach half its 250 ms rank score, and correlated it with seven image properties and with the share of mouse-visible contrast in fine detail (0.16–0.5 cycles/degree), with shuffle tests. <span class="todo">[Dimension reduction (PCA), notebook 19: method sentence to add.]</span> Code: github.com/georgia-dawahare/spike-sites-to-sight.

## Results

### Image identity becomes readable in rough hierarchy order

Every area named the image above chance by 250 ms (Fig. 1A): V1 15.6% correct, LM 12.9, AL 11.2, PM 8.8, AM 8.5, LGN 8.3, RL 6.8 and LP 2.6%. Information onset rose with hierarchy score (Fig. 1B): LGN 58 ms, V1 68, LM 73, AL 74, RL 76, AM 88, PM 98 and LP 127 ms (mean over mice). Within mice that is 36 ms per unit of score (*p* = 0.066); without LP, *p* = 0.008, but LP was set aside only after it proved the outlier. The order is loose in the middle. LGN was never later than V1 and AM never earlier, but LM, AL and RL fell within one 10 ms window of V1 and went either way across mice.

The trend survived every control. With 10 or 40 units the slope was 30–36 ms. Still presentations gave the same slope as a matched random set (38 vs 39 ms), with onsets about 3 ms later in all six mice. Logistic regression named more images after about 100 ms (V1 18.8% vs 15.4% at 250 ms) but gave identical onsets in 29 of 39 mouse-areas and the same slope (39 vs 38 ms). Firing rate did not explain the trend. Because images run back to back, the previous image remained decodable in every area, peaking at 60–90 ms and overtaken by the current image at about 130 ms (Fig. 1C); dropping same-image repeats left onsets essentially unchanged.

![**Figure 1. Image identity becomes readable later in higher areas.** **(A)** Decoding accuracy for 118 images against the end of the counting window, 20 units per area; mean ± SEM over mice; dotted line, chance. **(B)** Information onset relative to each mouse's mean, against hierarchy score; mean ± SEM over mice; dashed line, within-mouse slope. **(C)** Current (solid) and previous (dashed) image decoded from the same windows in V1 and AM.](../figures/fig1.png){.fig1}

### Firing changes 20 to 50 ms before the image can be named

::: {.sidefig}
![**Figure 2. Response first, then information.** Open circles: response onset of the decoder's 20-unit picks. Filled: information onset (Fig. 1). The bar is the gap. Mean ± SEM over mice (n at right).](../figures/fig2c.png)
:::

To full-field flashes, single-unit latency rose from LGN 49 ms to PM 72 ms (18 ms per unit of score, *p* = 0.036), reproducing Siegle et al.'s order, but higher areas also responded more weakly and with response strength held fixed the slope fell to 4 ms (*p* = 0.46). With 5,900 presentations instead of 150, natural images gave a cleaner measure. The decoder's own 20-unit picks first changed their firing at LGN 39, AL 43, RL 44, LM 45, V1 46, PM 49, LP 51 and AM 52 ms (Fig. 2): 10 ms per unit of score (*p* = 0.034; 8.5 ms, *p* = 0.052, at equal response strength). The direction held for every way of setting the response line we tried (9–13 ms), but its *p*-value ranged from 0.004 to 0.12. Of units that responded, 35% first fired *less* after an image change.


In every mouse and area the image was named well after firing first changed. The mean gap was LGN 19 ms, V1 23, LM 28, AL 31, RL 32, AM 36, PM 49 and LP 75 ms, and no mouse-area had a gap under 16 ms. Of the 36 ms per unit of score by which information onset rises, about 10 ms is the response starting later and 26 ms a longer gap. The gap trend was not significant (*p* = 0.11; 21 ms, *p* = 0.15, at equal response strength), and became so only without LP's single 210 ms onset (*p* = 0.022, post hoc). The absolute gap depends on how sensitive each test is; comparing it between areas, under the same rules everywhere, is the sturdier result.

<span class="todo">[PCA result, notebook 19: one paragraph to add.]</span>

### History and content shape what an area knows

**Repeats.** When the same image had appeared two images earlier, the late (80–250 ms) response was 5–14% smaller in all six cortical areas (V1 13.9%, PM 13.5, AL 12.7, LM 10.2, AM 7.9, RL 5.2), fading with a time constant of 7–21 images (1.7–5.2 s; Fig. 3A, B). The early drop was brief, LGN showed little and LP none, and there was no hierarchy trend (*p* = 0.69). The same measure replicated Fritsche et al. (2022) on static gratings (V1 same/orthogonal ratio 0.89 vs their 0.90; slow time constant 9.3 vs 9.1 gratings). Repeats were not readable sooner: information onset shifted by −2.5 ms on average (*p* = 0.66; a shift of about 13 ms would likely have been detected). At 250 ms they were named less often (0.81 points, *p* = 0.001), consistent with their smaller response.

**Image content.** Images differed reliably in how soon they became readable (split-half reliability about 0.55). Contrast did not predict speed (*r* = −0.01). Images whose visible contrast lay mostly in fine detail were read later (partial *r* = +0.13, *p* = 0.003, the test fixed in advance), positive in 6 of 8 areas and 5 of 6 mice. They trailed most at 90–160 ms (Fig. 3C, D), and the result held in two disjoint halves of each area's units and with logistic regression. Coarse contrast leaned the other way (−0.11, *p* = 0.021).

![**Figure 3. Recent history and fine detail delay or weaken identity.** **(A)** Early and late response after a repeat, relative to a fresh showing, against images since the last showing; lines are exponential fits. **(B)** Time constant of the late drop per cortical area against hierarchy score (95% CI). **(C)** Rank score over time for the most-coarse and most-fine thirds of images. **(D)** Correlation of fine-detail share with rank score and with progress toward the final value, per window; dots, *p* < 0.05.](fig3_repeats_detail.png){.wide}

**Pooling areas.** In the three mice with all eight areas, 40 units spread across the areas already online decoded worse than 40 units from the best single area (LGN early, V1 later) at every window from 60 ms on, 20% against 27% at 250 ms, with either decoder.

## Discussion

**Interpretation.** The timing of *information*, not only of spikes, follows the mouse visual hierarchy, but loosely. LGN names an image first and V1 about 10 ms later; LM, AL and RL become informative within about one window of V1, which fits V1 sending its output to several areas in parallel rather than through a chain, and parallels the overlapping onsets of macaque areas (Schmolesky et al. 1998). AM, PM and LP come later. In every area the first change in firing precedes identity by 20 to 50 ms: early spikes say that *something* changed, while the information that separates 118 images builds over the next few tens of milliseconds, as Sugase et al. (1999) described for single macaque neurons. The fine-detail result fits the same picture of coarse structure first and fine structure later. Recent history adds a second, slower influence: a repeat seconds earlier weakens late cortical responses and final accuracy without moving onset, so adaptation changes how much an area knows, not when it starts knowing.

These are measurements of readout by a linear decoder from 20 units, and are lower bounds on what the brain could extract. For a visual prosthesis that reads or writes cortex, the practical lesson is that a signal must be judged by when it carries content, not when it first evokes a response.

**Limitations.** Six mice is few for comparing eight areas; several *p*-values sit near 0.05, and the strongest exclude LP post hoc. LP responds weakly to these images and its timing rests on three or four mice. Both onsets depend on thresholds, and the response line removes the worst false onsets without equalising false-alarm rates across areas. Higher areas respond more weakly; we controlled for peak *z*, but strength and timing may not separate fully. The image-content result is correlational, since the stimulus images were not filtered, and was not predicted in advance. Images were shown back to back, so early windows mix two images.

**Conclusion.** How fast an area *responds* and how fast it *knows* are related but different quantities, and the second follows the hierarchy more steeply than the first.

## References

::: refs
Chen Y, Beech P, Yin Z, et al. (2024). Decoding dynamic visual scenes across the brain hierarchy. *PLOS Comput Biol* 20:e1012297.

Cichy RM, Pantazis D, Oliva A (2014). Resolving human object recognition in space and time. *Nat Neurosci* 17:455–462.

Fritsche M, Solomon SG, de Lange FP (2022). Brief stimuli cast a persistent long-term trace in visual cortex. *J Neurosci* 42:1999–2010.

Harris JA, Mihalas S, Hirokawa KE, et al. (2019). Hierarchical organization of cortical and thalamic connectivity. *Nature* 575:195–202.

Hung CP, Kreiman G, Poggio T, DiCarlo JJ (2005). Fast readout of object identity from macaque inferior temporal cortex. *Science* 310:863–866.

Schmolesky MT, Wang Y, Hanes DP, et al. (1998). Signal timing across the macaque visual system. *J Neurophysiol* 79:3272–3278.

Siegle JH, Jia X, Durand S, et al. (2021). Survey of spiking in the mouse visual system reveals functional hierarchy. *Nature* 592:86–92.

Sugase Y, Yamane S, Ueno S, Kawano K (1999). Global and fine information coded by single neurons in the temporal visual cortex. *Nature* 400:869–873.

Xie Y, Sadeh S (2023). Computational assessment of visual coding across mouse brain areas and behavioural states. *Front Comput Neurosci* 17:1269019.
:::
