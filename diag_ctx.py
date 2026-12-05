"""DFD level 0 (context) for CareWatch."""
from __future__ import annotations

from diagram_kit import BLUE_L, INDIGO, INDIGO_L, ROSE_L, Canvas


def dfd0(out):
    c = Canvas(11.5, 4.6)
    cx, cy = 57.5, 24
    c.ellipse(cx, cy, 27, 22, "CareWatch\n(pose, activity,\nfall detection,\nalerts, reports)", fc=INDIGO_L, ec=INDIGO, fs=8)
    c.box(2, 26, 19, 14, "Camera\n(webcam / phone / file)", fc=BLUE_L, fs=7.5, bold=True)
    c.box(2, 6, 19, 14, "Person being\nmonitored", fc=BLUE_L, fs=7.5, bold=True)
    c.box(94, 26, 19, 14, "Caregiver\n(web UI)", fc=BLUE_L, fs=7.5, bold=True)
    c.box(94, 6, 19, 14, "Telegram Bot API\n+ Gmail SMTP", fc=ROSE_L, fs=7.5, bold=True)
    c.arrow((21, 33), (45, 29), label="video frames", fs=6.3, loff=(0, 2.2))
    c.arrow((21, 13), (46, 19), label="presses 'I'm OK'", fs=6.3, loff=(-1, -2.2))
    c.arrow((70, 29), (94, 33), label="skeleton, activity, fall state,\nreports, alert history", fs=6.3, loff=(0, 3.4))
    c.arrow((94, 36), (70, 31.5), label="login, contacts, settings", fs=6.3, loff=(1, 3))
    c.arrow((69, 19), (94, 13), label="fall alert + snapshot", fs=6.3, loff=(0, -2.5))
    c.arrow((94, 9), (68, 16.5), label="delivery result / error", fs=6.3, loff=(3, -2.5))
    c.text(57.5, 1.5, "Context level: video is processed in memory; only keypoints, labels, alerts and one snapshot per alert leave the pipeline.", fs=6.3, italic=True)
    c.save(out)
