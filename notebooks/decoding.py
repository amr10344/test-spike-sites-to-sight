"""Loading, decoding and testing code shared by the decoding notebooks. Notebooks 03, 05 and 06 explain each step."""
from itertools import permutations

import numpy as np
import pandas as pd
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.linear_model import LogisticRegression

from project import DERIVED_DIR

N_IMAGES = 118
CHANCE = 1 / N_IMAGES
N_FOLDS = 5
SLOT_S = 0.2502  # one image lasts 250.2 ms (notebook 07)
LOGISTIC_C = 0.1  # inverse strength of the logistic decoder's L2 penalty (notebook 10)


def load_cumulative(session_id):
    """Spike counts from image onset up to each window end, plus the labels the decoders need.

    Returns cumulative (showings x windows x units), where cumulative[:, k, :] is the count from 0 ms
    to window_ms[k]; window_ms; image (0..117) and fold (0..4) per showing; and area (Allen acronym) per unit.
    """
    data = np.load(DERIVED_DIR / f"scene_counts_{session_id}.npz")
    image = data["image"]
    assert set(image) == set(range(N_IMAGES))  # labels 0..117, so a centroid's row number is its image
    after_onset = data["bin_edges"][:-1] >= 0
    cumulative = data["counts"][:, after_onset, :].astype(float).cumsum(axis=1)
    window_ms = np.round(data["bin_edges"][1:][after_onset] * 1000).astype(int)
    return cumulative, window_ms, image, data["area"], round_robin_folds(image)


def images_back(image, block, onset):
    """How many image slots ago the same image was last shown in the same block; NaN for its first showing there (notebook 14)."""
    back = np.full(len(image), np.nan)
    last = {}
    for i, key in enumerate(zip(image, block)):
        if key in last:
            back[i] = np.round((onset[i] - last[key]) / SLOT_S)
        last[key] = onset[i]
    return back


def follows_image(onset):
    """True where another image was on the screen just before, with no blank or block break in between (notebook 14)."""
    return np.r_[False, np.isclose(np.diff(onset), SLOT_S, atol=0.005)]


def round_robin_folds(labels):
    """Fold (0..4) per showing: the nth showing of each label goes to fold n % 5, so every fold holds each label about equally often."""
    return pd.Series(labels).groupby(labels).cumcount().values % N_FOLDS


def zscore(X, train):
    """X z-scored per unit (and window) with the mean and SD of the training showings; a unit silent in every training showing keeps SD 1, since it carries no information."""
    mean, sd = X[train].mean(axis=0), X[train].std(axis=0)
    sd[sd == 0] = 1
    return (X - mean) / sd


def rank_of_own(score, own):
    """How many images score higher than the own image, along the last axis; ties count as half. own is the own image's score, with a last axis of length 1."""
    return (score > own).sum(axis=-1) + ((score == own).sum(axis=-1) - 1) / 2  # the own image ties with itself


def nearest_centroid_accuracy(X, y, fold, picks=None):
    """Accuracy for each window: the fraction of showings whose closest centroid, built without them, is their own image.

    X is showings x windows x units. Every window is decoded separately, all at once. With picks (a list of
    unit-index arrays), each pick is decoded on its own units and the result is picks x windows. Z-scores and
    centroids are per unit, so they are computed once for all units and shared by the picks.
    """
    return nearest_centroid_correct(X, y, fold, picks).mean(axis=-1)


def nearest_centroid_correct(X, y, fold, picks=None):
    """Like nearest_centroid_accuracy, but whether each showing was named correctly: windows x showings, or picks x windows x showings."""
    unit_sets = [np.arange(X.shape[2])] if picks is None else picks
    correct = np.zeros((len(unit_sets), X.shape[1], len(y)), dtype=bool)
    for f in np.unique(fold):
        train, test = fold != f, fold == f
        Z = zscore(X, train)
        centroids = np.stack([Z[train & (y == i)].mean(axis=0) for i in range(N_IMAGES)], axis=1)  # windows x images x units
        Z_test = np.ascontiguousarray(Z[test].transpose(1, 0, 2))  # windows x test showings x units; contiguous copies make the per-pick products ~2x faster
        for p, units in enumerate(unit_sets):
            c = centroids[:, :, units]
            # Squared distance = |z|^2 - 2 z.c + |c|^2. |z|^2 is the same for every centroid, so it can't change the closest one.
            score = (c ** 2).sum(axis=2)[:, None, :] - 2 * Z_test[:, :, units] @ np.ascontiguousarray(c.transpose(0, 2, 1))
            correct[p][:, test] = score.argmin(axis=2) == y[test]  # score is windows x test showings x images
    return correct[0] if picks is None else correct


def nearest_centroid_ranks(X, y, fold, picks):
    """Like nearest_centroid_accuracy, but for every showing: how many wrong images' centroids are closer than its own image's.

    0 means the decoder's first choice was right; 117 means its own image came last. Ties count as half. Returns
    picks x windows x showings (float, because of the halves).
    """
    ranks = np.zeros((len(picks), X.shape[1], len(y)))
    for f in np.unique(fold):
        train, test = fold != f, fold == f
        Z = zscore(X, train)
        centroids = np.stack([Z[train & (y == i)].mean(axis=0) for i in range(N_IMAGES)], axis=1)
        Z_test = np.ascontiguousarray(Z[test].transpose(1, 0, 2))
        rows = np.arange(test.sum())
        for p, units in enumerate(picks):
            c = centroids[:, :, units]
            score = (c ** 2).sum(axis=2)[:, None, :] - 2 * Z_test[:, :, units] @ np.ascontiguousarray(c.transpose(0, 2, 1))
            own = score[:, rows, y[test]][:, :, None]  # windows x test showings x 1: the distance score of each showing's own image
            ranks[p][:, test] = rank_of_own(-score, -own)  # a lower distance score is closer, so negate it
    return ranks


def logistic_accuracy(X, y, fold, C):
    """Accuracy for each window, like nearest_centroid_accuracy for one set of units, with logistic regression as the decoder.

    One multinomial logistic regression per fold and window, on unit counts z-scored with the training showings, with an L2
    penalty on the weights: half their sum of squares, divided by C, added to the total error over the training showings.
    """
    correct = np.zeros(X.shape[1])
    for f in np.unique(fold):
        train, test = fold != f, fold == f
        Z = zscore(X, train)
        for k in range(X.shape[1]):
            model = LogisticRegression(C=C, max_iter=1000).fit(Z[train, k], y[train])
            correct[k] += (model.predict(Z[test, k]) == y[test]).sum()
    return correct / len(y)


def poisson_accuracy(X, y, fold, picks, pseudocount=0.1):
    """Accuracy for each pick and window (picks x windows), with a Poisson naive Bayes decoder on raw spike counts (notebook 20).

    Each image's expected count per unit is its mean over the training showings, nudged by pseudocount so that a unit silent
    for an image in training doesn't rule that image out. A test showing goes to the image under which its counts are most
    likely if every unit fires independently with Poisson noise: the largest sum over units of count * log(rate) - rate.
    X may hold anything counted from spikes per unit (summed windows, or 10 ms bins flattened as extra "units").
    """
    correct = np.zeros((len(picks), X.shape[1], len(y)), dtype=bool)
    for f in np.unique(fold):
        train, test = fold != f, fold == f
        n = np.bincount(y[train], minlength=N_IMAGES)
        rate = np.stack([X[train & (y == i)].sum(axis=0) for i in range(N_IMAGES)], axis=1)  # windows x images x units, summed
        rate = (rate + pseudocount) / (n[None, :, None] + 1)
        X_test = np.ascontiguousarray(X[test].transpose(1, 0, 2))  # windows x test showings x units
        for p, units in enumerate(picks):
            r = rate[:, :, units]
            score = X_test[:, :, units] @ np.log(r).transpose(0, 2, 1) - r.sum(axis=2)[:, None, :]  # windows x showings x images
            correct[p][:, test] = score.argmax(axis=2) == y[test]
    return correct.mean(axis=-1)


def lda_accuracy(X, y, fold):
    """Accuracy for each window, with linear discriminant analysis (notebook 20).

    Unlike nearest-centroid, LDA learns how units vary together: it measures distance to each image's centroid after
    accounting for the covariance shared by all images, estimated with Ledoit-Wolf shrinkage toward a diagonal so that
    it stays stable with about 40 training showings per image.
    """
    correct = np.zeros(X.shape[1])
    for f in np.unique(fold):
        train, test = fold != f, fold == f
        Z = zscore(X, train)
        for k in range(X.shape[1]):
            model = LinearDiscriminantAnalysis(solver="lsqr", shrinkage="auto").fit(Z[train, k], y[train])
            correct[k] += (model.predict(Z[test, k]) == y[test]).sum()
    return correct / len(y)


def logistic_ranks(X, y, fold, C):
    """Like logistic_accuracy, but for every showing: how many wrong images score higher than its own image.

    The same models as logistic_accuracy; the score of an image is the model's decision value for it (the softmax of these
    gives the probabilities, so the order is the same). 0 means the decoder's first choice was right. Ties count as half.
    Returns windows x showings (float).
    """
    ranks = np.zeros((X.shape[1], len(y)))
    for f in np.unique(fold):
        train, test = fold != f, fold == f
        Z = zscore(X, train)
        rows = np.arange(test.sum())
        for k in range(X.shape[1]):
            model = LogisticRegression(C=C, max_iter=1000).fit(Z[train, k], y[train])
            assert np.array_equal(model.classes_, np.arange(N_IMAGES))
            score = model.decision_function(Z[test, k])  # test showings x images
            own = score[rows, y[test]][:, None]
            ranks[k, test] = rank_of_own(score, own)
    return ranks


def sustained_onset(curve, threshold, window_ms):
    """Time of the first window from which the curve stays at or above the threshold to the end, or NaN if the last window is below.

    curve may also hold many curves (last axis = windows); then the result has one onset per curve. A curve that is all NaN
    (an area left out) gets the first window, not NaN, so callers mask left-out areas themselves, as session_onsets does.
    """
    below = np.asarray(curve) < threshold
    after_last_below = below.shape[-1] - np.argmax(below[..., ::-1], axis=-1)  # the window after the last one below
    first_kept = np.where(below.any(axis=-1), after_last_below, 0)
    # np.where computes both outcomes, so the clamp keeps the unused index in range for curves whose last window is below.
    onset = np.where(below[..., -1], np.nan, np.asarray(window_ms, float)[np.minimum(first_kept, below.shape[-1] - 1)])
    return float(onset) if onset.ndim == 0 else onset


def session_onsets(accuracy, threshold, window_ms):
    """Each session's onset per area (sessions x areas) from accuracy curves (sessions x areas x picks x windows).

    The onset of each pick is found with sustained_onset, then median_onset takes the median over picks. threshold is one
    value, or one per session. NaN where the area was left out (NaN accuracy) or half or more of the picks never stay above luck.
    """
    threshold = np.broadcast_to(threshold, accuracy.shape[:1])
    onset = np.full(accuracy.shape[:3], np.nan)
    for s, a in zip(*np.nonzero(~np.isnan(accuracy[:, :, 0, 0]))):
        onset[s, a] = [sustained_onset(curve, threshold[s], window_ms) for curve in accuracy[s, a]]
    return median_onset(onset)


def median_onset(onset):
    """Median over picks (last axis), counting a pick with no onset as later than every window; NaN when that is half of them or more."""
    m = np.median(np.nan_to_num(onset, nan=np.inf), axis=-1)
    return np.where(np.isfinite(m), m, np.nan)


def time_to_half(curve, window_ms):
    """First time an accuracy curve gets halfway from chance to its last value, interpolating linearly between windows."""
    half = CHANCE + (curve[-1] - CHANCE) / 2
    k = np.argmax(curve >= half)
    if k == 0:
        return float(window_ms[0])
    return float(np.interp(half, curve[k - 1:k + 1], window_ms[k - 1:k + 1]))


def shuffle_within_blocks(labels, block, rng):
    """The labels shuffled only among showings from the same recording block, so each block keeps its own mix of images."""
    shuffled = labels.copy()
    for b in np.unique(block):
        shuffled[block == b] = rng.permutation(labels[block == b])
    return shuffled


def within_mouse_slopes(y, predictors):
    """Least-squares slopes of y on the predictors (all sessions x areas), each mouse with its own baseline.

    Points where y or any predictor is NaN are left out. Returns one slope per predictor.
    """
    assert y.ndim == 2  # sessions x areas: the row number is what tells the mice apart
    keep = ~np.isnan(y) & np.all([~np.isnan(x) for x in predictors], axis=0)
    mouse = np.nonzero(keep)[0]
    baselines = (mouse[:, None] == np.unique(mouse)).astype(float)  # one column per mouse: 1 for its points, 0 elsewhere
    design = np.column_stack([baselines] + [x[keep] for x in predictors])
    coefficients = np.linalg.lstsq(design, y[keep], rcond=None)[0]
    return coefficients[baselines.shape[1]:]


def permutation_p(y, scores, statistic):
    """Two-sided p-value of statistic(y, scores) over every way of reassigning the per-area scores to the areas in y.

    y is sessions x areas; only areas with a value in some session take part. Each reassignment applies to every session.
    """
    areas = np.flatnonzero(~np.isnan(y).all(axis=0))
    observed = statistic(y, scores)
    shuffled = scores.copy()
    null = []
    for order in permutations(areas):
        shuffled[areas] = scores[list(order)]
        null.append(statistic(y, shuffled))
    return np.mean(np.abs(null) >= abs(observed) - 1e-9)  # the tolerance keeps the real assignment from losing to rounding
