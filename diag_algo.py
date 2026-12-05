"""Fall-detection flowchart with the real thresholds of services/fall.py."""
from __future__ import annotations

from diagram_kit import AMBER_L, GREEN_L, GREY_L, INDIGO_L, ROSE_L, Canvas, anchor


def flowchart(out):
    c = Canvas(11.5, 7.4)
    t = c.terminal(30, 70, 27, 5, "New frame (t, keypoints)")
    b1 = c.box(17, 58, 26, 7, "Geometry: centre, torso angle,\nbox aspect; 'down' = angle > 50\nor aspect < 0.4 or p_lying > 0.6", fc=INDIGO_L, fs=6.2)
    d1 = c.diamond(30, 47, 28, 9, "down AND drop > 0.35 H\n(or tipped > 60 deg\nfrom < 30 deg, drop > 0.15)", fs=5.8)
    c.arrow(anchor(t, "b"), anchor(b1, "t")); c.arrow(anchor(b1, "b"), (30, 51.5))
    c.arrow((16, 47), (6, 47)); c.text(11, 49.3, "no", fs=6.5)
    c.path([(6, 47), (6, 70), (16.5, 70)])
    p = c.box(17, 31, 26, 8, "possible_fall: impact_t = t\n(window opens)", fc=ROSE_L, fs=6.5)
    c.arrow((30, 42.5), anchor(p, "t")); c.text(33, 40.5, "yes", fs=6.5)
    d2 = c.diamond(30, 21, 26, 9, "stands (up) for 1 s\nor down < 30 %?", fs=6)
    c.arrow(anchor(p, "b"), (30, 25.5))
    c.arrow((17, 21), (6, 21)); c.text(11.5, 23.3, "yes: recovered", fs=6.2)
    c.path([(6, 21), (6, 47)], head=False)
    d3 = c.diamond(70, 21, 30, 10, "elapsed >= 3 s AND down >= 60 %\nAND (still < 0.35 H/s\nor elapsed >= 9 s)?", fs=5.8)
    c.arrow((43, 21), (55, 21)); c.text(49, 23.2, "no", fs=6.5)
    c.path([(70, 26), (70, 31), (47, 35), ], head=False) if False else None
    c.path([(70, 26), (70, 33.5), (43, 33.5)], label="not yet", fs=6.2, seg=0, loff=(5, 0))
    f = c.box(58, 4, 24, 8, "CONFIRMED fall\nlatency = elapsed", fc=ROSE_L, fs=6.8, bold=True)
    c.arrow((70, 16), anchor(f, "t")); c.text(73, 14, "yes", fs=6.5)
    a = c.box(88, 4, 24, 11, "Alert row (pending) +\nsnapshot; deadline =\nnow + countdown (20 s)", fc=AMBER_L, fs=6.3)
    c.arrow((82, 8), (88, 8))
    c.diamond(100, 26, 22, 9, "'I'm OK' pressed\nbefore deadline?", fs=6)
    c.arrow((100, 15), (100, 21.5))
    c.box(88, 38, 24, 8, "status = cancelled\n(nothing sent)", fc=GREEN_L, fs=6.3)
    c.arrow((100, 30.5), (100, 38)); c.text(103, 34, "yes", fs=6.3)
    c.box(88, 54, 24, 9, "Watchdog: Telegram photo +\nGmail email to active contacts\nstatus = sent / undelivered", fc=AMBER_L, fs=6)
    c.path([(111, 26), (113.5, 26), (113.5, 58.5), (112, 58.5)], label="no", fs=6.3, seg=0, loff=(0, 1.8))
    c.text(60, 62, "After confirmation the detector waits for 5 s\nupright before re-arming.", fs=6.3, italic=True)
    c.save(out)
