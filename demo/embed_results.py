"""Paste the results/ tables the results tab draws into demo/index.html, between the RESULTS-DATA markers.

Run from the repo root after the notebooks that write results/ have run: python demo/embed_results.py
The page stays one self-contained file (it opens from disk, where a browser blocks reading other files).
"""
import csv
import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS, PAGE = ROOT / "results", ROOT / "demo" / "index.html"
TABLES = ["e1_accuracy_curves", "e1_onsets", "e2_flash_latency", "e2_response_gap", "pca_share", "pca_k80",
          "e3_repeat_fade_points", "e3_repeat_fade_fits", "e3_repeat_onsets", "e3_gratings_ratio",
          "A_speed_reliability", "B_fine_detail_curves", "C_fine_detail_curves", "D_fine_detail_curves"]


def value(text):
    try:
        x = float(text)
    except ValueError:
        return text if text not in ("", "nan", "NaN") else None
    return None if x != x else round(x, 4)


def table(rows):
    cols = list(rows[0])
    return {"cols": cols, "rows": [[value(r[c]) for c in cols] for r in rows]}


def read(name):
    with open(RESULTS / f"{name}.csv", newline="") as f:
        return list(csv.DictReader(f))


def mean_over(rows, keys, measure, complete=None, spread=None):
    """Mean of measure per group of keys; with complete, only groups with that many rows (e.g. every mouse);
    with spread, also the lowest and highest value of that column in the group."""
    groups = defaultdict(list)
    for r in rows:
        if value(r[measure]) is not None:
            groups[tuple(r[k] for k in keys)].append(r)
    out = []
    for k, g in groups.items():
        if complete is None or len(g) == complete:
            row = dict(zip(keys, k), **{measure: str(sum(float(r[measure]) for r in g) / len(g))})
            if spread:
                row.update({f"{spread} min": min((r[spread] for r in g), key=float), f"{spread} max": max((r[spread] for r in g), key=float)})
            out.append(row)
    return out


data = {name: table(read(name)) for name in TABLES}
# experiment 4: mean over the mice with every area recorded, at windows where all of them have the curve
pooled = read("exp4_pooled_curves")
data["exp4_pooled_curves"] = table(mean_over(pooled, ["curve", "t"], "median_acc", complete=len({r["mouse"] for r in pooled}),
                                             spread="n_units"))
# experiment 5: mean over the 118 images
data["exp5_conditions"] = table(mean_over(read("exp5_conditions"), ["condition", "sigma", "n_electrodes", "decoder"], "accuracy"))

# the columns the results tab reads: a renamed column fails here, not as a blank tab
NEEDS = {"e1_accuracy_curves": ["area", "window (ms)", "accuracy (%)", "accuracy SEM", "current image, 20 picks (%)", "previous image, 20 picks (%)"],
         "e1_onsets": ["area", "hierarchy score", "onset (ms)", "onset minus mouse average (ms)", "SEM", "mice"],
         "e2_flash_latency": ["area", "units", "latency (ms): 25th", "latency (ms): median", "latency (ms): 75th"],
         "e2_response_gap": ["area", "mice", "response (ms)", "information (ms)", "gap (ms)"],
         "pca_share": ["area", "components (k)", "share of full accuracy"], "pca_k80": ["area", "window (ms)", "k80", "mice"],
         "e3_repeat_fade_points": ["window", "area", "images back", "change (%)", "SEM"],
         "e3_repeat_fade_fits": ["window", "area", "far", "drop", "tau (images)", "tau low", "tau high", "tau reported",
                                 "drop at d=2, observed (%)", "hierarchy score"],
         "e3_repeat_onsets": ["area", "onset, recent (ms)", "onset, baseline (ms)", "Δ (ms)"],
         "e3_gratings_ratio": ["area", "gratings back", "same / orthogonal", "fit"],
         "A_speed_reliability": ["area", "images kept", "speed: reliability"],
         "B_fine_detail_curves": ["window_ms", "coarse third: rank score above guessing", "fine third: rank score above guessing",
                                  "fine share vs rank score above guessing: r", "fine share vs rank score above guessing: p"],
         "C_fine_detail_curves": ["window_ms", "half A: r", "half B: r"],
         "D_fine_detail_curves": ["window_ms", "logistic regression, picks 1-5: r"],
         "exp4_pooled_curves": ["curve", "t", "median_acc", "n_units min", "n_units max"],
         "exp5_conditions": ["condition", "sigma", "n_electrodes", "decoder", "accuracy"]}
for name, cols in NEEDS.items():
    missing = set(cols) - set(data[name]["cols"])
    assert data[name]["rows"] and not missing, f"{name}: empty or missing columns {sorted(missing)}"
curves = {r[0] for r in data["exp4_pooled_curves"]["rows"]}
assert {"pooled40_response", "best40_response", "pooled_response", "best_matched_response"} <= curves, "exp4: a pooling curve is missing"

page = PAGE.read_text()
block = "// RESULTS-DATA-START (written by demo/embed_results.py from results/; do not edit by hand)\nconst RES=" + \
        json.dumps(data, separators=(",", ":")) + ";\n// RESULTS-DATA-END"
new, n = re.subn(r"// RESULTS-DATA-START.*?// RESULTS-DATA-END", lambda m: block, page, flags=re.S)
assert n == 1, f"expected one RESULTS-DATA block in {PAGE.name}, found {n}"
PAGE.write_text(new)
print(f"embedded {len(data)} tables ({len(block) / 1024:.0f} KB) in {PAGE.relative_to(ROOT)}")
