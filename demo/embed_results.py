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


def mean_over(rows, keys, measure, complete=None):
    """Mean of measure per group of keys; with complete, only groups that have that many rows (e.g. every mouse)."""
    groups = defaultdict(list)
    for r in rows:
        if r[measure] not in ("", "nan"):
            groups[tuple(r[k] for k in keys)].append(float(r[measure]))
    return [dict(zip(keys, k), **{measure: str(sum(v) / len(v)), "n": str(len(v))})
            for k, v in groups.items() if complete is None or len(v) == complete]


data = {name: table(read(name)) for name in TABLES}
# experiment 4: mean over the 3 mice with every area recorded, at windows where all 3 have the curve
data["exp4_pooled_curves"] = table(mean_over(read("exp4_pooled_curves"), ["curve", "t"], "median_acc", complete=3))
# experiment 5: mean over the 118 images
data["exp5_conditions"] = table(mean_over(read("exp5_conditions"), ["condition", "sigma", "n_electrodes", "decoder"], "accuracy"))

page = PAGE.read_text()
block = "// RESULTS-DATA-START (written by demo/embed_results.py from results/; do not edit by hand)\nconst RES=" + \
        json.dumps(data, separators=(",", ":")) + ";\n// RESULTS-DATA-END"
new, n = re.subn(r"// RESULTS-DATA-START.*?// RESULTS-DATA-END", lambda m: block, page, flags=re.S)
assert n == 1, f"expected one RESULTS-DATA block in {PAGE.name}, found {n}"
PAGE.write_text(new)
print(f"embedded {len(data)} tables ({len(block) / 1024:.0f} KB) in {PAGE.relative_to(ROOT)}")
