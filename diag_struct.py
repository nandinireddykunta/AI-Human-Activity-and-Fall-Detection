"""ER, UML class, use-case and sequence diagrams for CareWatch (db.py models; services/*.py classes; routes/*.py)."""
from __future__ import annotations

from diagram_kit import AMBER_L, BLUE_L, GREEN_L, GREY_L, INDIGO, INDIGO_L, INK, LINE, ROSE_L, Canvas, anchor


def entity(c, x, y, w, name, fields, fc):
    h = 5.6 + 3.1 * len(fields)
    c.box(x, y, w, h, "", fc="white", r=1.0)
    c.box(x, y + h - 4.6, w, 4.6, name, fc=fc, fs=7, bold=True, r=1.0)
    for i, f in enumerate(fields):
        c.text(x + 1.2, y + h - 7.4 - 3.1 * i, f, fs=5.7, ha="left")
    return {"x": x, "y": y, "w": w, "h": h}


def er(out):
    c = Canvas(11.5, 7.2)
    w = 31
    users = entity(c, 2, 36, w, "users", ["PK id", "name", "email (unique)", "password_hash", "created_at"], BLUE_L)
    warn = entity(c, 42, 44, w, "warnings", ["PK id", "kind, activity", "started_at, ended_at", "minutes", "FK user_id -> users.id"], ROSE_L)
    alerts = entity(c, 42, 2, w, "alerts", ["PK id", "kind (fall|test), status", "impact_at, detected_at, deadline", "resolved_at, resolved_by, sent_at",
                                            "detection_latency_ms, dispatch_ms", "snapshot, details JSON, channels JSON"], AMBER_L)
    contacts = entity(c, 83, 46, w, "contacts", ["PK id", "name, relation", "email", "telegram_chat_id", "active"], GREEN_L)
    segs = entity(c, 83, 24, w, "activity_segments", ["PK id", "activity (indexed)", "start, end", "seconds"], INDIGO_L)
    sett = entity(c, 83, 5, w, "settings", ["PK key", "value (text)"], GREY_L)
    c.arrow(anchor(warn, "l"), (33, 54), label="N : 1", fs=6.5)
    c.path([(33, 54), (33, 54)], head=False)
    c.text(7, 31, "Logical links without a foreign key (the design keeps them loose):", fs=6, ha="left", italic=True)
    c.text(7, 27.5, "- alerts.channels JSON stores one result per active contact", fs=6, ha="left")
    c.text(7, 24, "- settings rows hold room, privacy, thresholds, monitor_running", fs=6, ha="left")
    c.text(7, 20.5, "- activity_segments feed the daily report", fs=6, ha="left")
    c.text(7, 8, "6 tables, 1 foreign key (warnings.user_id -> users.id).", fs=6.8, ha="left", bold=True)
    c.save(out)


def cls(c, x, y, w, name, attrs, meths, fc):
    n = len(attrs) + len(meths)
    h = 5.0 + 2.9 * n + 3.0
    c.box(x, y, w, h, "", fc="white", r=0.8)
    c.box(x, y + h - 5, w, 5, name, fc=fc, fs=6.8, bold=True, r=0.8)
    yy = y + h - 7.6
    for a in attrs:
        c.text(x + 1, yy, a, fs=5.5, ha="left"); yy -= 2.9
    c.line((x, yy + 1.2), (x + w, yy + 1.2), lw=0.6)
    for m in meths:
        c.text(x + 1, yy - 0.6, m, fs=5.5, ha="left"); yy -= 2.9
    return {"x": x, "y": y, "w": w, "h": h}


def uml(out):
    c = Canvas(11.5, 7.6)
    mon = cls(c, 2, 38, 29, "Monitor", ["grabber: Grabber", "estimator, recognizer", "fall: FallDetector", "running, jpeg"],
              ["start(source)", "stop(persist)", "record(label, seconds)", "_loop()", "raise_fall_alert(img, ev, s)", "get_state()"], GREEN_L)
    grab = cls(c, 2, 14, 29, "Grabber", ["cap: VideoCapture", "frame (newest only)"], ["loop()", "latest()"], BLUE_L)
    pe = cls(c, 37, 55, 26, "PoseEstimator", ["model: YOLO11n-pose", "imgsz = 480"], ["detect(frame, conf)", "main_person(people)"], INDIGO_L)
    ar = cls(c, 37, 34, 26, "ActivityRecognizer", ["bundle: RF + classes", "window (20 frames)", "smoothed probs"], ["update(t, k)"], INDIGO_L)
    fd = cls(c, 37, 2, 26, "FallDetector", ["confirm_seconds = 3.0", "drop_ratio = 0.35", "drop_window = 1.2", "still_speed = 0.35", "state: normal|possible|confirmed"],
             ["update(t, k, p_lying)", "body_height(fallback)", "reset()"], ROSE_L)
    ft = cls(c, 69, 58, 26, "features (module)", [], ["body_geometry(k)", "frame_features(k)  # 57", "window_features(w)  # 123"], GREY_L)
    wd = cls(c, 69, 36, 26, "AlertWatchdog", ["stop_flag"], ["loop()  # 0.25 s", "dispatch(alert_id)", "dispatch_async(id)"], AMBER_L)
    db = cls(c, 69, 4, 26, "ORM models (db.py)", ["User, Contact, Setting", "ActivitySegment, Alert", "InactivityWarning"], ["init_db()", "get_db()"], GREY_L)
    c.arrow((31, 66), (37, 66), label="uses", fs=6, loff=(0, 2))
    c.arrow((31, 52), (37, 46), label="uses", fs=6, loff=(0, 2)); c.arrow((31, 44), (37, 24), label="uses", fs=6, loff=(-1, 2))
    c.arrow((16.5, 38), (16.5, 32.5), label="owns", fs=6, loff=(4, 0))
    c.path([(63, 44), (66, 44), (66, 66), (69, 66)])
    c.path([(63, 10), (66.5, 10), (66.5, 62), (69, 62)])
    c.arrow(anchor(wd, "b"), anchor(db, "t"), label="reads / writes", fs=6, loff=(7, 0))
    c.text(2, 9, "Monitor creates Alert rows through raise_fall_alert();", fs=6, ha="left", italic=True); c.text(2, 5.5, "AlertWatchdog is started in app.main startup.", fs=6, ha="left", italic=True)
    c.save(out)


def usecase(out):
    c = Canvas(11.5, 6.6)
    c.box(26, 2, 62, 62, "", fc="#f7f8fb", ls="--", r=3)
    c.text(57, 61, "CareWatch system", fs=8, bold=True)
    left = ["Log in (JWT)", "Start / stop monitoring", "View live skeleton + activity", "Manage emergency contacts", "Configure settings",
            "View alert history", "View daily report", "View model performance", "Record training clip"]
    right = ["Receive fall countdown", "Press 'I'm OK'", "Send Telegram / email alert"]
    lp, rp = [], []
    for i, u in enumerate(left):
        cy = 54 - i * 5.9
        c.ellipse(46, cy, 30, 4.8, u, fs=6.2)
        lp.append((46, cy))
    for i, u in enumerate(right):
        cy = 50 - i * 20
        c.ellipse(76, cy, 22, 6.0, u, fs=6.2, fc=AMBER_L if i == 2 else INDIGO_L, ec=LINE if i == 2 else INDIGO)
        rp.append((76, cy))
    c.box(3, 24, 16, 14, "Caregiver\n(web UI user)", fc=BLUE_L, fs=7.5, bold=True)
    c.box(97, 44, 16, 12, "Person being\nmonitored", fc=BLUE_L, fs=7.5, bold=True)
    c.box(97, 4, 16, 14, "Telegram Bot\n+ Gmail SMTP", fc=ROSE_L, fs=7, bold=True)
    for x, y in lp:
        c.line((19, 31), (x - 15, y), lw=0.6)
    c.line((97, 50), (87, rp[0][1]), lw=0.7)
    c.line((97, 46), (rp[1][0] + 11, rp[1][1] + 1), lw=0.7)
    c.line((97, 11), (rp[2][0] + 11, rp[2][1]), lw=0.7)
    c.save(out)


def sequence(out):
    c = Canvas(11.5, 7.0)
    names = ["Camera /\nGrabber", "Monitor\nloop", "Pose\nEstimator", "Activity\nRecognizer", "Fall\nDetector", "SQLite\n(alerts)", "Alert\nWatchdog", "Telegram /\nSMTP"]
    xs = [9 + i * 14 for i in range(8)]
    for x, n in zip(xs, names):
        c.box(x - 6, 62, 12, 7, n, fc=INDIGO_L, fs=6.3, bold=True)
        c.line((x, 62), (x, 3), ls="--", lw=0.7)
    msgs = [(0, 1, "frame (latest)", 57), (1, 2, "detect(frame) after enhance if dim", 51), (2, 1, "17 keypoints", 46),
            (1, 3, "update(t, k)", 41), (3, 1, "label, probabilities", 36), (1, 4, "update(t, k, p_lying)", 31), (4, 1, "event: fall (after 3 s)", 26),
            (1, 5, "INSERT alert pending, deadline", 21), (6, 5, "poll: deadline passed", 17), (6, 7, "sendPhoto / sendMessage / SMTP", 13), (7, 6, "ok / error + ms", 9),
            (6, 5, "UPDATE status sent | undelivered", 5)]
    for a, b, t, y in msgs:
        c.arrow((xs[a], y), (xs[b], y), label=t, fs=5.8, loff=(0, 1.6))
    c.text(57.5, 1.0, "Alternative: the person presses 'I'm OK' before the deadline -> POST /alerts/{id}/ok sets status = cancelled and nothing is sent.", fs=6, italic=True)
    c.save(out)
