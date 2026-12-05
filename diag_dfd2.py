"""DFD level 2: P4 fall detection decomposed (services/fall.py + Monitor.raise_fall_alert + AlertWatchdog)."""
from __future__ import annotations

from diagram_kit import AMBER_L, BLUE_L, GREEN_L, GREY_L, INDIGO_L, ROSE_L, Canvas, anchor


def dfd2(out):
    c = Canvas(11.5, 4.8)
    c.text(57.5, 46, "DFD level 2 - process P4 (fall detection) and P5 (alert dispatch)", fs=9.5, bold=True)
    a = c.box(2, 22, 16, 13, "From P2/P3\nkeypoints,\np_lying", fc=BLUE_L, fs=6.8)
    p1 = c.box(23, 22, 17, 13, "P4.1\nBody geometry:\ncentre, torso angle,\nbox aspect", fc=INDIGO_L, fs=6.3)
    p2 = c.box(45, 22, 17, 13, "P4.2\nImpact test: 'down'\n+ drop > 0.35 H\nwithin 1.2 s", fc=ROSE_L, fs=6.3)
    p3 = c.box(67, 22, 17, 13, "P4.3\nConfirmation 3 s:\ndown >= 60 %,\nstill < 0.35 H/s", fc=ROSE_L, fs=6.3)
    p4 = c.box(89, 22, 22, 13, "P5.1\nCreate alert row +\nsnapshot, deadline\n= now + 20 s", fc=AMBER_L, fs=6.3)
    c.arrow(anchor(a, "r"), anchor(p1, "l")); c.arrow(anchor(p1, "r"), anchor(p2, "l"), label="geometry", fs=6)
    c.arrow(anchor(p2, "r"), anchor(p3, "l"), label="possible_fall", fs=6); c.arrow(anchor(p3, "r"), anchor(p4, "l"), label="fall", fs=6)
    c.rect(23, 6, 17, 8, fc=GREY_L, ec="#44506b"); c.text(31.5, 10, "H: median upright\nbody height (15 s)", fs=6)
    c.arrow((31.5, 14), (31.5, 22), both=True)
    c.path([(75.5, 35), (75.5, 42), (53.5, 42), (53.5, 35)], label="recovered (stands 1 s)", fs=6, seg=1, loff=(0, 1.6))
    s = c.box(89, 4, 22, 11, "P5.2 AlertWatchdog:\ndeadline passed ->\nsend Telegram + email", fc=AMBER_L, fs=6.3)
    c.arrow(anchor(p4, "b"), anchor(s, "t"), label="D3 alerts", fs=6, loff=(7, 0))
    ok = c.box(67, 4, 17, 11, "P5.3 'I'm OK'\nstatus -> cancelled", fc=GREEN_L, fs=6.5)
    c.arrow((55, 9.5), (67, 9.5), label="POST /alerts/{id}/ok", fs=6, loff=(0, 2))
    c.text(75.5, 1.5, "sets D3 status = cancelled", fs=6, italic=True)
    c.save(out)
