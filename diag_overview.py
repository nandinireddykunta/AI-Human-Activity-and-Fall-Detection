"""System architecture and high-level workflow for CareWatch (from backend/app/main.py, services/monitor.py, services/alerts.py)."""
from __future__ import annotations

from diagram_kit import AMBER_L, BLUE_L, GREEN_L, GREY_L, INDIGO, INDIGO_L, ROSE_L, Canvas, anchor


def architecture(out, compact=False):
    c = Canvas(11.5, 6.4)
    c.text(57.5, 61, "CareWatch system architecture", fs=11, bold=True)
    # sources
    c.zone(2, 8, 17, 48, "Camera source", fs=7)
    cam = c.box(4, 36, 13, 10, "Webcam\nindex 0", fc=BLUE_L, fs=7)
    c.box(4, 22, 13, 10, "Phone\nIP Webcam", fc=BLUE_L, fs=7)
    c.box(4, 10, 13, 9, "Video file\n(sample)", fc=BLUE_L, fs=7)
    # backend
    c.zone(23, 8, 62, 48, "FastAPI backend (port 8208) - monitor thread", fs=7.5)
    g = c.box(25, 38, 12, 11, "Grabber\n(newest frame\nonly)", fc=GREEN_L, fs=6.6)
    lo = c.box(40, 38, 12, 11, "Low-light\ncheck + CLAHE\n(mean < 80)", fc=GREEN_L, fs=6.6)
    po = c.box(55, 38, 13, 11, "PoseEstimator\nYOLO11n-pose\n17 keypoints", fc=INDIGO_L, fs=6.6)
    ac = c.box(55, 22, 13, 11, "ActivityRecognizer\n20-frame window\n123 features + RF", fc=INDIGO_L, fs=6.3)
    fd = c.box(70, 22, 13, 11, "FallDetector\nimpact -> 3 s\nconfirmation", fc=ROSE_L, fs=6.6)
    wd = c.box(70, 38, 13, 11, "Monitor loop\nsegments, warnings,\nstate for UI", fc=GREEN_L, fs=6.3)
    al = c.box(40, 22, 13, 11, "Alert row +\n'I'm OK'\ncountdown (20 s)", fc=AMBER_L, fs=6.6)
    aw = c.box(25, 22, 12, 11, "AlertWatchdog\n(0.25 s poll)\ndispatch", fc=AMBER_L, fs=6.6)
    c.box(25, 10, 58, 8, "REST API: auth, monitor, alerts, contacts, reports, settings, metrics (JWT bearer)", fc="white", fs=7)
    c.arrow(anchor(g, "r"), anchor(lo, "l")); c.arrow(anchor(lo, "r"), anchor(po, "l"))
    c.arrow(anchor(po, "b"), anchor(ac, "t"))
    c.arrow(anchor(ac, "r"), anchor(fd, "l"), label="p_lying", fs=6)
    c.arrow(anchor(fd, "t"), anchor(wd, "b"))
    c.arrow(anchor(fd, "b"), (76.5, 20)); c.line((76.5, 20), (46.5, 20)); c.arrow((46.5, 20), anchor(al, "b"))
    c.arrow(anchor(al, "l"), anchor(aw, "r"))
    c.arrow((17, 41), anchor(g, "l"))
    # storage and outside
    c.box(88, 36, 22, 12, "SQLite\nusers, contacts, settings,\nsegments, alerts, warnings", fc=GREY_L, fs=6.3)
    c.arrow(anchor(wd, "r"), (88, 43), label="", fs=6)
    c.box(88, 8, 22, 10, "React UI (port 5208)\npolls /monitor/state\nskeleton only", fc=BLUE_L, fs=6.3)
    c.arrow((85, 14), (88, 13), both=True)
    c.box(88, 22, 22, 10, "Telegram Bot API\n+ Gmail SMTP\n(snapshot attached)", fc=ROSE_L, fs=6.3)
    c.path([(25, 27), (21, 27), (21, 5), (99, 5), (99, 22)], label="photo + text to each active contact", fs=6, seg=2, loff=(0, 1.5))
    c.save(out)


def workflow(out):
    c = Canvas(11.5, 3.9)
    c.text(57.5, 37, "High-level workflow", fs=11, bold=True)
    steps = [("Camera\nframe", BLUE_L), ("Enhance if\nmean grey < 80", GREEN_L), ("YOLO11n-pose\n17 keypoints", INDIGO_L), ("20-frame window\n123 features", INDIGO_L),
             ("RandomForest\nactivity label", INDIGO_L), ("FallDetector\nimpact + stillness", ROSE_L), ("'I'm OK'\ncountdown", AMBER_L), ("Telegram +\nemail alert", ROSE_L)]
    w, gap, x = 11.2, 2.9, 3
    bx = []
    for i, (t, col) in enumerate(steps):
        b = c.box(x, 17, w, 12, t, fc=col, fs=6.3, bold=False)
        bx.append(b)
        if i:
            c.arrow(anchor(bx[i - 1], "r"), anchor(b, "l"))
        x += w + gap
    c.box(33, 3, 28, 8, "Timeline segments, daily report,\ninactivity warnings (SQLite)", fc=GREY_L, fs=6.5)
    c.arrow(anchor(bx[4], "b"), (47, 11))
    c.box(66, 3, 28, 8, "Live skeleton view for the caregiver\n(privacy mode: no video stored)", fc=GREY_L, fs=6.5)
    c.arrow(anchor(bx[2], "b"), (70, 11))
    c.text(57.5, 33, "If the person presses 'I'm OK' during the countdown, the alert is cancelled and nothing is sent", fs=6.5, italic=True)
    c.save(out)
