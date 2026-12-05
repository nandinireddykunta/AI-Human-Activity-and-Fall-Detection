"""Chapter 5 content: architecture, workflow, DFDs, UML, database, modules, user interface; plus the diagram registry (CareWatch).

Diagrams are drawn by scripts/make_diagrams.py from the real routes, models and services; each paragraph below was written
against the code. Numbers come from docs/REPORT_FACTS.md or are measured here with `loc()`.
"""
from __future__ import annotations

from doc_common import DIAG, ROOT, SHOTS

ORDER = ["architecture", "workflow", "dfd0", "dfd1", "dfd2", "usecase", "sequence", "er", "uml", "flowchart"]
LANDSCAPE = {"architecture", "dfd1", "usecase", "sequence", "er", "uml", "flowchart"}


def loc(*patterns: str) -> int:
    """Total number of lines of the files matching the glob patterns, relative to the project root."""
    n = 0
    for pat in patterns:
        for f in sorted(ROOT.glob(pat)):
            if f.is_file() and "node_modules" not in f.parts and "__pycache__" not in f.parts:
                n += len(f.read_text(encoding="utf-8", errors="ignore").splitlines())
    return n


DIAGRAMS = {
    "architecture": ("01_system_architecture.png", "System architecture of CareWatch",
                     ["The architecture has five layers. On the left is the **camera source**: a webcam index, the URL of a phone running an IP-camera app, or a video "
                      "file. An OpenCV grabber thread reads it and keeps only the newest frame, so a slow inference step never builds up lag. In the middle is the "
                      "**perception pipeline** that runs in one background monitor thread: a brightness check that applies the low-light enhancement when the mean grey "
                      "level is below 80, the pretrained YOLO11n-pose network that returns 17 body keypoints for the largest person, and then two consumers of those "
                      "keypoints, the activity recogniser (a 20-frame window, 123 features, a RandomForest and exponential smoothing) and the rule-based fall detector. "
                      "The same thread keeps the activity timeline and the inactivity tracker.",
                      "The monitor writes to the **SQLite database** through SQLAlchemy: activity segments, alerts, inactivity warnings, contacts, settings and users. A "
                      "separate **alert watchdog** thread polls the alerts table every 0.25 s; when the 'I'm OK' deadline of a pending alert has passed it calls the "
                      "dispatcher, which sends a Telegram photo message and a Gmail SMTP email to every active contact and stores the per-contact result. The "
                      "**FastAPI application** (port 8208) exposes the monitor state, the alerts, the contacts, the settings, the daily report and the metrics as JSON "
                      "routes protected by a JWT bearer token. On the right the **React single-page app** (port 5208) polls `/api/monitor/state`, draws the skeleton on a "
                      "canvas, and shows the countdown dialog, the alerts table, the report and the model-performance screen.",
                      "Two design choices are visible in the picture. The monitor runs in the back-end process, not in the browser, so monitoring continues with the "
                      "browser closed and resumes after a restart (the `monitor_running` setting). And under privacy mode, which is the default, the only thing that "
                      "leaves the pipeline towards the browser is the list of 17 keypoints; no frame is written to disk, and the only image ever saved is the snapshot "
                      "attached to a fall alert."]),
    "workflow": ("02_high_level_workflow.png", "High-level workflow",
                 ["The workflow is a chain of eight steps with two side outputs. A camera frame is enhanced if the mean grey level is below 80, YOLO11n-pose extracts "
                  "17 keypoints, a 20-frame window is turned into 123 features, and a RandomForest outputs the activity label. In parallel the fall detector watches "
                  "the keypoints for an impact followed by stillness; a confirmed fall starts the 'I'm OK' countdown, and if nobody presses the button the Telegram "
                  "and email alert goes out. The two boxes at the bottom are the outputs of the pipeline that are not alerts: the activity labels become timeline "
                  "segments, the daily report and inactivity warnings in SQLite, and the keypoints become the live skeleton view for the caregiver. Under privacy "
                  "mode no video is stored. If the person presses 'I'm OK' during the countdown, the alert is cancelled and nothing is sent."]),
    "dfd0": ("03_dfd_level0.png", "Data-flow diagram, level 0 (context)",
             ["At the context level CareWatch is one process with four external entities. The **camera** (webcam, phone or file) supplies video frames. The "
              "**caregiver**, using the web interface, sends the login, the contacts and the settings and receives the skeleton, the activity, the fall state, the "
              "reports and the alert history. The **person being monitored** sends one signal, pressing 'I'm OK' during the countdown. **Telegram Bot API and Gmail "
              "SMTP** receive the fall alert with a snapshot and return a delivery result or an error. The caption of the figure states the privacy property: video is "
              "processed in memory, and only keypoints, labels, alerts and one snapshot per alert leave the pipeline. In this build the two messaging services were "
              "never configured with real keys, so the answers recorded in the alerts table are 'not configured' errors (Chapter 8)."]),
    "dfd1": ("04_dfd_level1.png", "Data-flow diagram, level 1",
             ["Level 1 splits the system into six processes and four data stores. P1 captures and enhances frames; P2 estimates the pose and returns 17 keypoints; "
              "P3 recognises the activity from the keypoints (123 features, RandomForest) and sends the labels to the store D4 (activity segments and warnings) and "
              "the skeleton, activity and fall state to the caregiver. P3 also passes the lying probability to P4, which detects and confirms falls and passes a "
              "fall event to P5. P5 runs the countdown and the dispatch: it writes the alert row to D3 (alerts), receives the 'I'm OK' signal from the person, and "
              "sends a photo and text to Telegram and SMTP. P6 produces the reports and inactivity warnings from D4 and sends them to the caregiver. D1 and D2 "
              "(contacts and settings) are edited by the caregiver and read by the processes that need them."]),
    "dfd2": ("05_dfd_level2.png", "Data-flow diagram, level 2: fall detection (P4) and alert dispatch (P5)",
             ["Level 2 expands P4 and P5 into the steps of `FallDetector.update()` and the alert watchdog. P4.1 computes the body geometry (centre, torso angle, box "
              "aspect) from the keypoints and the lying probability and keeps the median upright body height H of the last 15 s. P4.2 is the impact test: the posture "
              "is *down* and the centre has dropped by more than 0.35 H within 1.2 s (or the tipped condition holds). It emits *possible_fall*. P4.3 is the 3 s "
              "confirmation: down for at least 60 % of the frames and still below 0.35 H per second; if the person stands for 1 s the flow returns to P4.2 as "
              "*recovered*. A confirmed *fall* goes to P5.1, which creates the alert row and the snapshot with a deadline of now plus 20 s. P5.2 is the watchdog: "
              "when the deadline has passed it sends the Telegram and email messages. P5.3 handles `POST /alerts/{id}/ok` and sets the status to *cancelled* in the "
              "alerts store."]),
    "usecase": ("08_use_case_diagram.png", "Use-case diagram",
                ["There are three actors. The **caregiver** (the web-interface user) has nine use cases: log in with a JWT, start and stop monitoring, view the live "
                 "skeleton and activity, manage emergency contacts, configure settings (room name, camera source, privacy mode, low-light mode, confirmation time, "
                 "countdown, inactivity threshold), view the alert history, view the daily report, view the model performance and record a keypoint-only training "
                 "clip. The **person being monitored** is not a user of the software, but is an actor in two use cases: they *receive the fall countdown* (the "
                 "dialog appears on the screen in their room) and they may *press 'I'm OK'*. **Telegram Bot and Gmail SMTP** take part in the use case *send Telegram "
                 "or email alert*, which the system starts itself when a countdown runs out. Every route except registration, login and the health check "
                 "requires a valid token."]),
    "sequence": ("09_sequence_diagram.png", "Sequence diagram: a fall that is not acknowledged",
                 ["The sequence has eight lifelines: the camera and grabber, the monitor loop, the pose estimator, the activity recogniser, the fall detector, the "
                  "SQLite alerts table, the alert watchdog and Telegram with SMTP. For each frame the grabber hands the latest frame to the monitor loop, which "
                  "enhances it if it is dim and calls `detect`; the pose estimator returns 17 keypoints. The monitor loop calls `update(t, k)` on the recogniser, which "
                  "returns the label and probabilities, and then `update(t, k, p_lying)` on the fall detector. When the detector returns a *fall* event, after the 3 s "
                  "confirmation, the monitor inserts an alert with status *pending* and a deadline. The watchdog polls the table, finds an alert whose deadline has "
                  "passed, sends the photo or message to Telegram or SMTP, receives *ok or error* with the milliseconds taken, and updates the status to *sent* or "
                  "*undelivered*. The note below the diagram gives the alternative: if the person presses 'I'm OK' before the deadline, `POST /alerts/{id}/ok` sets "
                  "the status to *cancelled* and nothing is sent."]),
    "er": ("06_er_diagram.png", "Entity-relationship diagram of the six tables",
           ["The database is small: six tables. `users` is the account table; `warnings` is the only table with a foreign key (`user_id` to `users`, nullable and not "
            "filled by the monitor). `contacts` lists the people who receive alerts, `settings` is a key-value table, `activity_segments` holds the timeline "
            "(activity, start, end, seconds), and `alerts` holds every fall and test alert with its status, timestamps, latency figures, snapshot file name and two JSON "
            "columns (`details` and `channels`, the per-contact delivery results). The note in the figure lists the logical links that are deliberately not foreign "
            "keys: `alerts.channels` stores one result per active contact, `settings` rows hold the room, privacy and threshold values, and `activity_segments` feed "
            "the daily report. The timeline, alerts, contacts and settings tables are shared by all accounts: CareWatch is designed for one household, with several "
            "caregivers signing in to the same monitor. This is a deliberate simplification and is listed among the limitations."]),
    "uml": ("07_uml_class_diagram.png", "UML class diagram: services and entities",
            ["The diagram shows the classes of the services package and two helper modules. `Monitor` is the central class: it owns a `Grabber` (a `VideoCapture` "
             "and the newest frame, with `loop()` and `latest()`) and uses a `PoseEstimator` (the YOLO11n-pose model at 480 px, with `detect` and `main_person`), an "
             "`ActivityRecognizer` (the RandomForest bundle, the 20-frame window and the smoothed probabilities, with `update(t, k)`) and a `FallDetector` (the "
             "thresholds `confirm_seconds` 3.0, `drop_ratio` 0.35, `drop_window` 1.2 and `still_speed` 0.35, and the state *normal*, *possible* or *confirmed*, with "
             "`update(t, k, p_lying)`). `Monitor` also provides `start`, `stop`, `record`, `raise_fall_alert` and `get_state`. The recogniser and the detector both call the "
             "functions of the `features` module (`body_geometry`, `frame_features` with 57 values and `window_features` with 123). `AlertWatchdog` (a 0.25 s loop with "
             "`dispatch` and `dispatch_async`) is started at application start-up and reads and writes the ORM models (`User`, `Contact`, `Setting`, "
             "`ActivitySegment`, `Alert`, `InactivityWarning`). `Monitor` is a singleton created at import time; it is the only object that mutates the timeline and "
             "creates alerts."]),
    "flowchart": ("10_algorithm_flowchart.png", "Flowchart of the fall-detection algorithm",
                  ["The flowchart is the control flow of `FallDetector.update()` together with the countdown. Each new frame is reduced to the body geometry and the "
                   "*down* classification (angle above 50 degrees, aspect below 0.4 or lying probability above 0.6). If *down* and the drop exceeds 0.35 H (or the "
                   "torso has tipped from under 30 to over 60 degrees with a drop above 0.15) the detector enters *possible_fall* and opens the window; otherwise the "
                   "loop returns to the next frame. In the window, the person standing for 1 s or being down in under 30 % of the frames is a recovery and the loop "
                   "restarts. When at least 3 s have elapsed and the person was down for at least 60 % of the frames and nearly still (or 9 s have elapsed), the "
                   "fall is *confirmed* and the latency is the elapsed time. A pending alert row is created with a snapshot and a deadline of 20 s. If the 'I'm OK' "
                   "button is pressed before the deadline the status becomes *cancelled* and nothing is sent; otherwise the watchdog sends Telegram and email and "
                   "the status becomes *sent* or *undelivered*. The note at the top records that after a confirmation the detector waits for five seconds of upright "
                   "posture before it re-arms."]),
}


def diagram(d, key, width=None):
    fname, caption, paras = DIAGRAMS[key]
    if key in LANDSCAPE:
        d.figure(DIAG / fname, caption, width=width, landscape=True)
    else:
        d.figure(DIAG / fname, caption, width=width, max_h=3.9 if getattr(d, "report", False) else 4.5)
    for p in paras:
        d.p(p)


def sec_arch(d):
    d.h2("System Architecture")
    d.p("CareWatch is a single-machine application made of a Python back end, a React front end and a SQLite file. Cameras, the pose model and the classifier all "
        "run on the CPU of an ordinary PC; no cloud service takes part in recognition. The only outside calls are the two alert channels, Telegram and Gmail SMTP. "
        "The figure below shows the layers.")
    diagram(d, "architecture")
    d.p("Six principles shaped the design. **Perception on the server, not in the browser**: the monitor thread keeps running with the browser closed, which "
        "is what a safety system needs. **Privacy by default**: the live view is a skeleton drawn from 17 keypoints, frames are never written to disk and the "
        "only stored image is the alert snapshot. **Two simple, inspectable models**: a pretrained pose network plus a RandomForest and a rule-based fall detector, "
        "each of which can be explained to a caregiver. **Human in the loop before alarming**: a countdown with an 'I'm OK' button stands between a detection and a "
        "message to the family. **Failure is reported, never hidden**: each contact's delivery result, including 'not configured', is stored in the alert. "
        "**Same code for training and live use**: `features.py` is imported by both `ml/` and the live pipeline, so the training features and the runtime "
        "features cannot drift apart.")


def sec_workflow(d):
    d.h2("High-Level Workflow")
    diagram(d, "workflow")


def sec_dfd(d):
    d.h2("Data-Flow Diagrams")
    d.p("The data-flow diagrams show how data moves through CareWatch at three levels: the context (level 0), the seven main processes with their data stores "
        "(level 1) and the expansion of fall detection and alerting (level 2).")
    diagram(d, "dfd0")
    diagram(d, "dfd1")
    diagram(d, "dfd2")


def sec_uml(d):
    d.h2("UML Diagrams")
    d.p("Three UML views describe the design: the use-case diagram (who does what), the class diagram (what the code contains) and the sequence diagram (how "
        "the main flow runs). The core algorithm is shown as a flowchart.")
    diagram(d, "usecase")
    diagram(d, "uml")
    diagram(d, "sequence")


GROUPS = [
    ("Accounts and configuration", [
        ["users", "id; name; email (unique, indexed); password_hash (bcrypt); created_at", "Caregiver accounts; one demo account is created at start-up"],
        ["contacts", "id; name; relation; email; telegram_chat_id; active", "People who receive alerts; at least an email or a chat ID is required"],
        ["settings", "key (primary key); value (text)", "Room name, camera source, privacy mode, low-light mode, confirmation time, countdown, inactivity threshold, monitor_running"]]),
    ("Monitoring records", [
        ["activity_segments", "id; activity (indexed); start (indexed); end; seconds", "One row per stable activity segment; end and seconds are refreshed every 5 s"],
        ["alerts", "id; kind (fall, test); status (pending, cancelled, sending, sent, undelivered); impact_at; detected_at (indexed); deadline; resolved_at; resolved_by; sent_at; detection_latency_ms; dispatch_ms; snapshot; details (JSON); channels (JSON)", "Every fall and test alert with timings and per-contact delivery results"],
        ["warnings", "id; kind; activity; started_at (indexed); ended_at; minutes; user_id (FK users, nullable)", "Long-inactivity warnings"]]),
]


def sec_database(d):
    d.h2("Database Design")
    d.p("The database is SQLite, created by SQLAlchemy 2 at start-up with `create_all`; there are no migrations, and the location can be changed through "
        "`DATABASE_URL`. There are six tables and one foreign key. Timestamps are stored as local date-times. Status values and alert kinds are plain strings "
        "checked by the application, not by the database. Two columns of `alerts` hold JSON: `details` (the drop speed and the room name) and `channels` "
        "(the delivery result of every contact on every channel, with the milliseconds taken and the error text).")
    diagram(d, "er")
    for title, rows in GROUPS:
        d.table([["Table", "Columns", "Purpose"]] + rows, f"Database tables: {title.lower()}", widths=[0.18, 0.50, 0.32], font=8.5)
    d.p("Four design points should be noted. First, the timeline, alerts, contacts and settings tables are not scoped to a user: CareWatch monitors one room for "
        "one household and every signed-in caregiver sees the same data. Second, `warnings.user_id` exists but the monitor never fills it. Third, the alert "
        "stores *impact_at* (when the fall happened, computed as detection time minus the confirmation latency), *detected_at* (when it was confirmed) and "
        "*sent_at*, so the whole chain from impact to message can be reconstructed. Fourth, the snapshot is stored as a file name in `data/snapshots/`, not "
        "inside the database, and the folder is excluded from version control.")


def _rows_modules():
    return [
        ["Application", "backend/app/main.py, auth.py, config.py, db.py", f"{loc('backend/app/main.py', 'backend/app/auth.py', 'backend/app/config.py', 'backend/app/db.py')}", "FastAPI app and CORS, start-up (tables, demo user, watchdog, resume monitoring), JWT and bcrypt helpers, environment settings, six ORM models"],
        ["Routes", "backend/app/routes/ (5 files)", f"{loc('backend/app/routes/*.py')}", "auth, monitor, alerts, contacts (with settings and Telegram chat lookup), reports (daily report, days, metrics)"],
        ["Perception", "services/pose.py, features.py", f"{loc('backend/app/services/pose.py', 'backend/app/services/features.py')}", "Low-light enhancement, YOLO11n-pose wrapper, body geometry, 57 per-frame and 123 per-window features"],
        ["Recognition", "services/activity.py, fall.py", f"{loc('backend/app/services/activity.py', 'backend/app/services/fall.py')}", "RandomForest window classifier with smoothing; three-state fall detector"],
        ["Monitor", "services/monitor.py, settings.py", f"{loc('backend/app/services/monitor.py', 'backend/app/services/settings.py')}", "Grabber, monitor loop, timeline, inactivity, alert creation, clip recording; typed settings"],
        ["Alerts", "services/alerts.py", f"{loc('backend/app/services/alerts.py')}", "Telegram and SMTP senders, message text, dispatch with per-contact results, watchdog thread"],
        ["Machine learning", "ml/ (4 files)", f"{loc('ml/*.py')}", "Keypoint extraction, seeded sequence builder, training, evaluation"],
        ["Scripts", "scripts/ (data download, demo video, smoke test, documentation tools)", f"{loc('scripts/download_data.py', 'scripts/make_demo_video.py', 'scripts/smoke_test.py', 'scripts/capture_screens.py')}", "Dataset download, sample video, end-to-end smoke test, screenshot capture"],
        ["Web application", "frontend/src/ (7 pages)", f"{loc('frontend/src/**/*.jsx', 'frontend/src/**/*.js', 'frontend/src/**/*.css')}", "Landing, login, live monitor, alerts, contacts and settings, daily report, model performance; care components (skeleton, timeline, fall overlay); UI kit; api, auth, monitor-polling and theme libraries"],
    ]


def sec_modules(d):
    d.h2("Module Design")
    d.p("The code is organised by responsibility. The table lists each module group with its files and its size in lines, measured when this document was built.")
    d.table([["Module", "Files", "Lines", "Responsibility"]] + _rows_modules(), "Modules of CareWatch", widths=[0.13, 0.25, 0.08, 0.54], font=8.5, align=["l", "l", "r", "l"])
    d.p("Four rules hold across the modules. The feature code is shared: `ml/` imports `backend/app/services/features.py`, so the model is trained on exactly the "
        "vectors the live pipeline produces. The pose model is loaded once and guarded by a lock. The monitor never lets one bad write stop monitoring: a failed alert "
        "save sets an error string that the live monitor screen shows, and the loop carries on. And the classifier is told `n_jobs = 1` at load time because it "
        "scores one window at a time and starting threads would cost more than the trees.")


def sec_ui(d):
    d.h2("User Interface Design")
    d.paras(
        "The web application has a landing page, a login page and a sidebar workspace with five screens: **Live monitor**, **Alerts**, **Contacts and settings**, "
        "**Daily report** and **Model performance**. A top bar shows whether monitoring is running, the signed-in name, a light and dark theme button and a "
        "sign-out button, and a camera status card sits at the bottom of the sidebar. The full-screen *Possible fall detected* dialog is mounted at the "
        "application level, so it appears on every screen with a large countdown and one prominent 'I'm OK' button.",
        "The live monitor shows the skeleton on a dark canvas with a *Live* badge, the frame rate and the brightness, an *Low-light enhancement on* badge when it "
        "applies, the current activity in large type with the probability bars of all six activities, a fall-detection card, and a form for recording a consented "
        "keypoint-only training clip. The alerts screen is a sortable table with the status, detection time, detected-to-sent time and per-channel delivery, "
        "plus a banner that says plainly when Telegram or email is not configured. The contacts screen holds the contact table, a form dialog and the settings "
        "(room, camera source, privacy switch, low-light mode, confirmation seconds, countdown seconds, inactivity minutes). The daily report shows four "
        "tiles, a 24-hour timeline and a donut chart of time per activity. The performance screen shows the training and evaluation metrics and the live alert "
        "metrics.",
        "Design decisions follow from the audience, which is a family caregiver rather than an engineer. The look is the 'Depth Studio' kit: design tokens, light "
        "and dark themes, a three.js hero on the landing page, and motion that respects the reduced-motion preference. Colour is paired with text, so "
        "activity and alert states are never shown by colour alone. Errors name the problem and say what to do (for example that the monitor could not open "
        "a camera source). The screens below were captured from the running application with data produced by the sample video; the complete set is in Chapter 8 "
        "and Appendix C.")
    d.figure_pair([(SHOTS / "01_landing.png", "Landing page for visitors"),
                   (SHOTS / "06_monitor_standing.png", "Live monitor: skeleton, activity probabilities and fall status")])
    d.figure_pair([(SHOTS / "07_fall_countdown.png", "Full-screen fall countdown with the 'I'm OK' button"),
                   (SHOTS / "10_alerts.png", "Alerts screen with delivery status")])
    d.figure_pair([(SHOTS / "13_report.png", "Daily report with timeline and breakdown"),
                   (SHOTS / "12_contacts.png", "Contacts and settings")], max_h=3.6)
