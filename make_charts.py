"""Result charts for the CareWatch documents -> docs/charts/ (matplotlib, 150 dpi).

    python scripts/make_charts.py

Reads only experiments/metrics.json (ml/train.py) and experiments/eval/metrics.json (ml/eval.py).
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "charts"
OUT.mkdir(parents=True, exist_ok=True)
T = json.loads((ROOT / "experiments" / "metrics.json").read_text(encoding="utf-8"))
E = json.loads((ROOT / "experiments" / "eval" / "metrics.json").read_text(encoding="utf-8"))

INK = "#1b2238"
BLUE = "#3f6fd1"
ORANGE = "#e08a1e"
GREEN = "#2f8f5a"
ROSE = "#c8453f"
PURPLE = "#7a4fb5"
GREY = "#9aa5ba"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": GREY, "axes.labelcolor": INK, "text.color": INK,
                     "xtick.color": INK, "ytick.color": INK, "axes.spines.top": False, "axes.spines.right": False})

CLASSES = E["activity"]["classes"]
LABELS = [c.replace("_", " ").capitalize() for c in CLASSES]
COND = E["activity"]["conditions"]
COND_NAMES = [("normal", "Normal light", BLUE), ("dim_no_enhancement", "Dim, no enhancement", GREY),
              ("dim_enhanced", "Dim + enhancement", GREEN), ("occluded_legs", "Legs occluded", ROSE)]


def save(fig, name):
    fig.savefig(OUT / name, dpi=150, facecolor="white", bbox_inches="tight")
    plt.close(fig)
    print("wrote", name)


def confusion():
    cm = np.array(T["confusion_matrix"])
    fig, ax = plt.subplots(figsize=(6.2, 5.2))
    ax.imshow(cm, cmap="Blues", vmin=0, vmax=cm.max())
    for i in range(6):
        for j in range(6):
            ax.text(j, i, cm[i, j], ha="center", va="center", fontsize=9, color="white" if cm[i, j] > 150 else INK)
    ax.set_xticks(range(6), LABELS, rotation=30, ha="right")
    ax.set_yticks(range(6), LABELS)
    ax.set_xlabel("Predicted")
    ax.set_ylabel("True")
    ax.set_title(f"Activity confusion matrix, {T['test_windows']} held-out windows (accuracy {T['test_accuracy'] * 100:.2f} %)", fontsize=9.5)
    for s in ax.spines.values():
        s.set_visible(False)
    save(fig, "01_activity_confusion.png")


def conditions():
    fig, ax = plt.subplots(figsize=(6.6, 3.6))
    x = np.arange(len(COND_NAMES))
    acc = [COND[k]["accuracy"] * 100 for k, _, _ in COND_NAMES]
    f1 = [COND[k]["macro_f1"] * 100 for k, _, _ in COND_NAMES]
    b1 = ax.bar(x - 0.19, acc, 0.38, color=BLUE, label="Accuracy")
    b2 = ax.bar(x + 0.19, f1, 0.38, color=ORANGE, label="Macro-F1")
    for b in list(b1) + list(b2):
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.5, f"{b.get_height():.1f}", ha="center", fontsize=8)
    ax.set_xticks(x, [n for _, n, _ in COND_NAMES])
    ax.set_ylim(60, 95)
    ax.set_ylabel("%")
    ax.set_title("Activity recognition under four conditions (1,500 windows each)", fontsize=9.5)
    ax.legend(frameon=False, loc="upper right", ncol=2)
    save(fig, "02_condition_accuracy.png")


def per_class():
    fig, ax = plt.subplots(figsize=(7.4, 3.9))
    x = np.arange(6)
    w = 0.2
    for i, (k, n, col) in enumerate(COND_NAMES):
        v = [COND[k]["per_class"][c]["f1"] * 100 for c in CLASSES]
        bars = ax.bar(x + (i - 1.5) * w, v, w, color=col, label=n)
        for b in bars:
            ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.6, f"{b.get_height():.0f}", ha="center", fontsize=6.5)
    ax.set_xticks(x, LABELS)
    ax.set_ylim(40, 108)
    ax.set_ylabel("F1 (%)")
    ax.set_title("Per-class F1 by condition", fontsize=9.5)
    ax.legend(frameon=False, ncol=4, loc="upper center", fontsize=7.5, bbox_to_anchor=(0.5, 1.0))
    save(fig, "03_per_class_f1.png")


def fall_scenarios():
    by = E["fall"]["by_scenario"]
    names = list(by)
    vals = [by[k]["alerts"] for k in names]
    n = [by[k]["n"] for k in names]
    cols = [GREEN if by[k]["is_fall"] else ROSE for k in names]
    fig, ax = plt.subplots(figsize=(7.0, 3.8))
    bars = ax.bar(range(len(names)), vals, color=cols)
    for b, v, m in zip(bars, vals, n):
        ax.text(b.get_x() + b.get_width() / 2, v + 1.2, f"{v}/{m}", ha="center", fontsize=8)
    ax.set_xticks(range(len(names)), [k.replace("_", "\n") for k in names], fontsize=7.5)
    ax.set_ylim(0, 92)
    ax.set_ylabel("alerts raised (of 80)")
    ax.set_title(f"Alerts per scenario: falls (green, want high) vs non-falls (red, want low)\nsensitivity {E['fall']['sensitivity'] * 100:.2f} %, specificity {E['fall']['specificity'] * 100:.2f} %", fontsize=9)
    save(fig, "04_fall_scenarios.png")


def fall_latency():
    d = E["fall"]["detection_latency_s"]
    keys = ["mean", "median", "p95", "max"]
    fig, ax = plt.subplots(figsize=(5.6, 3.4))
    bars = ax.bar(keys, [d[k] for k in keys], color=[BLUE, GREEN, ORANGE, ROSE])
    for b, k in zip(bars, keys):
        ax.text(b.get_x() + b.get_width() / 2, d[k] + 0.15, f"{d[k]:.2f} s", ha="center", fontsize=8.5)
    ax.axhline(E["fall"]["confirm_window_s"], color=INK, ls="--", lw=1)
    ax.text(3.45, E["fall"]["confirm_window_s"] + 0.15, "3 s confirmation window", ha="right", fontsize=8)
    ax.set_ylabel("seconds from impact to confirmed fall")
    ax.set_ylim(0, max(d.values()) + 1.5)
    ax.set_title("Impact-to-confirmation latency (640 simulated sequences)", fontsize=9.5)
    save(fig, "05_fall_latency.png")


def person_detection():
    p = E["activity"]["person_detection_rate"]
    keys = [("normal", "Normal", BLUE), ("dark", "Darkened", GREY), ("dark_enh", "Darkened + enhanced", GREEN)]
    fig, ax = plt.subplots(figsize=(5.4, 3.4))
    bars = ax.bar([n for _, n, _ in keys], [p[k] * 100 for k, _, _ in keys], color=[c for _, _, c in keys])
    for b in bars:
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.5, f"{b.get_height():.1f} %", ha="center", fontsize=8.5)
    ax.set_ylim(70, 104)
    ax.set_ylabel("person found (% of test images)")
    ax.set_title("Pose-model person detection rate", fontsize=9.5)
    save(fig, "06_person_detection.png")


def latency_budget():
    L = E["latency"]
    conf = E["fall"]["detection_latency_s"]["mean"]
    cd = L["countdown_s"]
    fig, ax = plt.subplots(figsize=(7.0, 2.6))
    ax.barh([0], [conf], color=ROSE, label=f"confirmation (mean) {conf:.2f} s")
    ax.barh([0], [cd], left=[conf], color=ORANGE, label=f"'I'm OK' countdown {cd} s")
    ax.barh([0], [1.2], left=[conf + cd], color="white", edgecolor=GREY, hatch="//", label="delivery: not measured")
    ax.text(conf + cd + 0.7, 0.45, f"{conf + cd:.2f} s before delivery", ha="center", fontsize=8)
    ax.set_yticks([])
    ax.set_xlabel("seconds after impact")
    ax.set_xlim(0, 28)
    ax.set_title("Impact-to-alert time budget (Telegram/Gmail delivery time not measured: keys not configured)", fontsize=8.8)
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.45), ncol=3, fontsize=8)
    save(fig, "07_latency_budget.png")


if __name__ == "__main__":
    confusion(); conditions(); per_class(); fall_scenarios(); fall_latency(); person_detection(); latency_budget()
