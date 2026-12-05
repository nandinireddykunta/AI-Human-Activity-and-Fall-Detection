"""DFD level 1 for CareWatch (processes P1-P6, stores D1-D4)."""
from __future__ import annotations

from diagram_kit import AMBER_L, BLUE_L, GREEN_L, GREY_L, INDIGO, INDIGO_L, ROSE_L, Canvas, anchor


def store(c, x, y, w, h, t):
    c.rect(x, y, w, h, fc=GREY_L, ec="#44506b", lw=1.0)
    c.text(x + w / 2, y + h / 2, t, fs=6.3)


def dfd1(out):
    c = Canvas(11.5, 6.0)
    c.box(1, 40, 14, 11, "Camera", fc=BLUE_L, fs=7.5, bold=True)
    c.box(1, 8, 14, 11, "Person", fc=BLUE_L, fs=7.5, bold=True)
    c.box(100, 40, 14, 11, "Caregiver", fc=BLUE_L, fs=7.5, bold=True)
    c.box(100, 8, 14, 11, "Telegram /\nSMTP", fc=ROSE_L, fs=7, bold=True)
    p1 = c.box(21, 38, 17, 14, "P1\nCapture + enhance\nframes", fc=INDIGO_L, fs=6.8)
    p2 = c.box(43, 38, 17, 14, "P2\nPose estimation\n(17 keypoints)", fc=INDIGO_L, fs=6.8)
    p3 = c.box(65, 38, 17, 14, "P3\nActivity recognition\n(123 features, RF)", fc=INDIGO_L, fs=6.5)
    p4 = c.box(65, 18, 17, 14, "P4\nFall detection\n+ confirmation", fc=ROSE_L, fs=6.8)
    p5 = c.box(43, 18, 17, 14, "P5\nCountdown +\nalert dispatch", fc=AMBER_L, fs=6.8)
    p6 = c.box(83, 8, 14, 12, "P6\nReports +\nwarnings", fc=GREEN_L, fs=6.8)
    c.arrow((15, 45), anchor(p1, "l"), label="frames", fs=6)
    c.arrow(anchor(p1, "r"), anchor(p2, "l"), label="frames", fs=6)
    c.arrow(anchor(p2, "r"), anchor(p3, "l"), label="keypoints", fs=6)
    c.arrow(anchor(p3, "b"), anchor(p4, "t"), label="p_lying", fs=6, loff=(6, 0))
    c.arrow(anchor(p4, "l"), anchor(p5, "r"), label="fall event", fs=6)
    store(c, 21, 20, 17, 8, "D3  alerts")
    c.arrow((43, 24), (38, 24), label="alert row", fs=6, loff=(0, 2.2))
    c.path([(15, 12), (46, 12), (46, 18)], label="'I'm OK'", fs=6.3, seg=0, loff=(0, 1.8))
    c.path([(57, 18), (57, 4), (107, 4), (107, 8)], label="photo + text", fs=6, seg=1, loff=(0, 1.8))
    store(c, 100, 24, 14, 8, "D1  contacts\nD2  settings")
    c.arrow((107, 32), (107, 40), both=True)
    store(c, 83, 24, 14, 9, "D4  activity_\nsegments,\nwarnings")
    c.path([(82, 46), (90, 46), (90, 33)], label="labels", fs=6, seg=0, loff=(0, 1.6))
    c.arrow((90, 24), (90, 20))
    c.path([(97, 14), (98.5, 14), (98.5, 43), (100, 43)], fs=6)
    c.path([(73.5, 52), (73.5, 57), (107, 57), (107, 51)], label="skeleton, activity, fall state", fs=6.3, seg=1, loff=(0, 1.8))
    c.save(out)
