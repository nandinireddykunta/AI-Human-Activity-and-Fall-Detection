"""Figures for the IEEE paper, sized for one 3.4 in column: docs/charts/p_*.png (drawn from the real design and metrics).

    python scripts/make_paper_figures.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from PIL import Image  # noqa: E402

from diagram_kit import AMBER_L, BLUE_L, GREEN_L, GREY_L, INDIGO_L, ROSE_L, Canvas, anchor  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "charts"
OUT.mkdir(parents=True, exist_ok=True)
E = json.loads((ROOT / "experiments" / "eval" / "metrics.json").read_text(encoding="utf-8"))
SHOTS = ROOT / "docs" / "screenshots"
INK = "#1b2238"


def architecture(path):
    c = Canvas(3.4, 2.5)
    S = lambda *a, **k: c.box(*a, r=0.8, **k)
    cam = S(1, 18, 8, 5, "Camera\nwebcam /\nphone / file", fc=BLUE_L, fs=5.2)
    enh = S(11, 18, 9, 5, "Low-light\nenhance\n(gamma, CLAHE)", fc=GREEN_L, fs=5.2)
    pose = S(22, 18, 11, 5, "YOLO11n-pose\n17 keypoints", fc=INDIGO_L, fs=5.2)
    feat = S(22, 10, 11, 5, "20-frame window\n123 features", fc=INDIGO_L, fs=5.2)
    rf = S(11, 10, 9, 5, "RandomForest\n6 activities", fc=INDIGO_L, fs=5.2)
    fall = S(1, 10, 8, 5, "FallDetector\nimpact + still", fc=ROSE_L, fs=5.2)
    cd = S(1, 2, 10, 5, "Alert row +\n'I'm OK' 20 s", fc=AMBER_L, fs=5.2)
    wd = S(13, 2, 10, 5, "Watchdog ->\nTelegram + SMTP", fc=AMBER_L, fs=5.2)
    ui = S(25, 2, 8, 5, "SQLite +\nReact UI", fc=GREY_L, fs=5.2)
    c.arrow(anchor(cam, "r"), anchor(enh, "l")); c.arrow(anchor(enh, "r"), anchor(pose, "l"))
    c.arrow(anchor(pose, "b"), anchor(feat, "t")); c.arrow(anchor(feat, "l"), anchor(rf, "r"))
    c.arrow(anchor(rf, "l"), anchor(fall, "r"), label="p_lying", fs=4.6, loff=(0, 1.3))
    c.arrow(anchor(fall, "b"), anchor(cd, "t"))
    c.arrow(anchor(cd, "r"), anchor(wd, "l")); c.arrow(anchor(wd, "r"), anchor(ui, "l"))
    c.save(path, shrink=0.9)


def flow(path):
    c = Canvas(3.4, 1.8)
    S = lambda *a, **k: c.box(*a, r=0.8, **k)
    b1 = S(1, 11, 9, 5, "pose + geometry\nper frame", fc=INDIGO_L, fs=5.0)
    d1 = c.diamond(16.5, 13.5, 8.5, 6.5, "down and\ndrop > 0.35 H?", fs=4.2)
    b2 = S(22.5, 11, 10, 5, "possible fall\n3 s window", fc=ROSE_L, fs=5.0)
    c.arrow(anchor(b1, "r"), (12.25, 13.5)); c.arrow((20.75, 13.5), anchor(b2, "l")); c.text(21.6, 15.0, "yes", fs=4.2)
    c.path([(16.5, 10.25), (16.5, 8.6), (5.5, 8.6), (5.5, 11)], label="no: next frame", fs=4.2, seg=1, loff=(0, -1.3))
    d2 = c.diamond(27.5, 5.2, 9.5, 5.4, "down >= 60 %,\nstill?", fs=4.2)
    c.arrow((27.5, 11), (27.5, 7.9))
    b3 = S(10, 2.4, 11, 5.6, "alert row +\n20 s 'I'm OK'\ncountdown", fc=AMBER_L, fs=4.8)
    c.arrow((22.75, 5.2), anchor(b3, "r")); c.text(22.6, 6.6, "yes", fs=4.2)
    b4 = S(1, 0.4, 7.2, 3.6, "Telegram +\nemail", fc=ROSE_L, fs=4.6)
    c.arrow((10, 4.0), (6.0, 4.0))
    c.save(path, shrink=0.9)


def results(path):
    cond = E["activity"]["conditions"]
    cls = E["activity"]["classes"]
    labels = ["Walk", "Stand", "Sit", "Lie", "Drink", "Pick up"]
    fig, ax = plt.subplots(figsize=(3.4, 2.2))
    x = np.arange(len(cls))
    w = 0.26
    for i, (k, n, col) in enumerate([("normal", "Normal", "#3f6fd1"), ("dim_enhanced", "Dim+enh.", "#2f8f5a"), ("occluded_legs", "Legs hidden", "#c8453f")]):
        ax.bar(x + (i - 1) * w, [cond[k]["per_class"][c]["f1"] * 100 for c in cls], w, color=col, label=n)
    ax.set_xticks(x, labels, fontsize=7)
    ax.set_ylim(40, 108)
    ax.set_ylabel("F1 (%)", fontsize=7.5)
    ax.tick_params(labelsize=7)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(frameon=False, fontsize=6.5, ncol=3, loc="upper center", bbox_to_anchor=(0.5, 1.02), handlelength=1, columnspacing=0.8)
    fig.savefig(path, dpi=250, facecolor="white", bbox_inches="tight")
    plt.close(fig)


def crop(src, path, box):
    im = Image.open(SHOTS / src).convert("RGB").crop(box)
    im = im.resize((900, int(900 * im.height / im.width)), Image.LANCZOS)
    im.save(path)


if __name__ == "__main__":
    architecture(OUT / "p_arch.png")
    flow(OUT / "p_flow.png")
    results(OUT / "p_results.png")
    crop("07_fall_countdown.png", OUT / "p_screen_alert.png", (240, 180, 1440, 980 - 80))
    crop("10_alerts.png", OUT / "p_screen_report.png", (250, 90, 1440, 883))
    print("done")
