"""Implementation decisions, conclusion, future scope, references and appendices for CareWatch."""
from __future__ import annotations

from docx.shared import Inches

from doc_common import NOT_RETRIEVED, REFERENCES, ROOT
from rc_results import extra_block


def _grab(rel: str, marker: str, n: int) -> str:
    """n lines of a real source file (path relative to the project root), starting at the first line that contains `marker`."""
    lines = (ROOT / rel).read_text(encoding="utf-8").splitlines()
    i = next(k for k, ln in enumerate(lines) if marker in ln)
    return "\n".join(lines[i:i + n])


def sec_decisions(d):
    d.h2("Implementation Decisions and Reasoning")
    d.p("The table lists the main implementation decisions and the reason for each, as they can be read from the code. Most follow from four constraints: the product had to run on one "
        "ordinary computer without a GPU, the camera image of a person's home is sensitive, the public datasets are small still images with no video, and the time was that of a semester project.")
    d.table([["Decision", "Why"],
             ["Use a pretrained pose network (YOLO11n-pose [7]) and classify keypoints, not pixels",
              "Training a video network needs far more labelled video than exists here. Keypoints are small (17 points), make the classifier fast (12.4 ms per window), and are easier to explain and to keep private than images"],
             ["RandomForest [10] over 123 window features instead of a neural sequence model",
              "Trains in 30.7 s on the CPU, needs no GPU, handles the small tabular feature set well and gives class probabilities for the live display; the cost is that it cannot learn temporal patterns beyond the hand-built motion features"],
             ["Features normalised to the torso (centred, scaled by body size)",
              "Makes the result independent of where the person stands and how far from the camera; added geometric features (torso angle, knee angle, wrist-to-head) encode the postures that matter"],
             ["Rule-based fall detector, separate from the classifier",
              "A fall is a rapid event followed by stillness; a rule over the drop of the body centre, the torso tipping and a confirmation window can be tuned and explained, and real fall data to train a model do not exist here"],
             ["3 s confirmation window, 20 s 'I'm OK' countdown",
              "The window rejects stumbles and sitting down; the countdown lets a person who is fine cancel before anyone is disturbed. Both are settings (5-300 s for the countdown) because the right values depend on the household"],
             ["Keep the last posture when the person disappears after impact",
              "People who fall behind a sofa often vanish from the pose model; treating that as recovery would miss exactly those falls"],
             ["Gamma + CLAHE [12] only when mean brightness is below 80, with a blur first",
              "Chosen by measurement on held-out darkened images: blur-first found the person in 96 % of frames, no enhancement 94 %, the first version 89 %. Applying it only in dim rooms avoids side effects in good light"],
             ["Train on normal, darkened and darkened-enhanced poses, and hide legs or an arm at random",
              "Gives the classifier examples of the conditions the objectives name (low light, occlusion) without needing video recorded in those conditions"],
             ["Privacy mode on by default; frames never written to disk; only the alert snapshot saved",
              "A home camera should not leave a recording; the browser receives 17 keypoints only. The snapshot is saved because the caregiver needs to see the scene"],
             ["Monitor in a backend thread; browser only polls the state",
              "Monitoring and alerting must continue with the browser closed; a `monitor_running` setting resumes it after a restart"],
             ["Camera grabber thread that keeps only the newest frame",
              "Prevents delay from building up when the pose model is slower than the camera, so the fall is judged on current frames"],
             ["Separate alert watchdog polling every 0.25 s; dispatch per contact with stored results",
              "The countdown is stored in the database as a deadline, so it survives a page refresh and a restart; one failing contact or channel does not stop the others, and each result and time is stored"],
             ["SQLite with SQLAlchemy, JWT [26] and bcrypt [27]",
              "Zero-configuration storage for one household; signed tokens for the API; salted password hashes"],
             ["Ship a deterministic sequence builder and keep the in-app clip recorder",
              "The builder makes evaluation reproducible from committed code; the recorder (keypoints only) is the route to real sequences, which training and evaluation pick up automatically"]],
            "Main implementation decisions and their reasons", widths=[0.36, 0.64], font=9.5)


def sec_conclusion_summary(d):
    d.h2("Summary of the Work")
    d.p("This project built CareWatch, a working prototype that watches a room through a webcam, a phone used as a network camera or a video file, recognises what the person is doing, "
        "detects a fall and raises an emergency alert for family or carers. A pretrained YOLO11n-pose network [7] extracts 17 body keypoints from each frame on an ordinary CPU; "
        "a RandomForest [10] classifies 20-frame windows into walking, standing, sitting, lying, drinking water and picking up objects; a rule-based detector confirms a fall as a rapid drop followed by "
        "stillness; and an on-screen 'I'm OK' countdown precedes Telegram and e-mail alerts with a snapshot. Around this core sit a daily report with inactivity warnings, low-light enhancement, "
        "a privacy mode that shows only a skeleton, and an evaluation screen.")
    d.p("The system was evaluated on held-out windows. The classifier reached 86.89 % accuracy and 86.75 % macro F1 on 1,800 test windows, 86.27 % in normal light, 85.40 % in dim light, "
        "86.20 % in dim light with the enhancement step and 79.13 % with the legs hidden. The fall detector caught 157 of 240 simulated falls (sensitivity 65.42 %) and ignored 369 of 400 non-falls "
        "(specificity 92.25 %), confirming a fall after a mean of 4.18 s. The pose model ran at 29.6 ms per frame and the pipeline at 23.8 frames per second on an Intel Core i5-12500 without a GPU. "
        "An end-to-end smoke test of 22 checks passed.")


def sec_conclusion_objectives(d):
    d.h2("Objectives Achieved")
    d.table([["Objective", "Status", "Evidence"],
             ["O1 Recognise daily activities from video", "Achieved with caveats", "Six activities, 86.89 % accuracy; the deep part is the pretrained pose network, the classifier is a RandomForest"],
             ["O2 Robustness in low light and occlusion", "Partly achieved", "Dim light recovered to 86.20 % by enhancement; legs hidden costs 7.1 points"],
             ["O3 Detect falls in real time", "Partly achieved", "About 24 fps; sensitivity 65.42 %, specificity 92.25 % on simulated sequences"],
             ["O4 Automatic emergency alerts", "Implemented, delivery not verified", "Countdown, Telegram and e-mail code exercised end to end; no message delivered because credentials are not set"],
             ["O5 Continuous monitoring", "Achieved for the prototype", "Background monitor, resume after restart, daily report, inactivity warning"],
             ["O6 Evaluate accuracy and alert latency", "Partly achieved", "Accuracy and fall metrics measured; delivery latency not measured (24.18 s estimate excludes delivery)"]],
            "Objectives and their status", widths=[0.3, 0.2, 0.5], font=9.5)


def sec_conclusion_findings(d):
    d.h2("Key Findings")
    d.numbered([
        "Pose keypoints are a sufficient and compact input for daily-activity recognition: a classifier that runs in 12.4 ms per window reaches 86.9 % on held-out windows, and the pose network runs in real time on a CPU.",
        "Postures decided by the torso and motion (walking, lying, picking up) are recognised reliably; postures that depend on the legs (standing, sitting) are the weak point, and sitting is the weakest (69.0 % recall).",
        "Low-light enhancement is a trade-off, not a free gain: it loses person detections on very dark stills (92.0 % to 88.4 %) but recognises the people it finds better (85.4 % to 86.2 %). The order of operations mattered more than the strength.",
        "Hiding the legs is the largest measured loss (86.3 % to 79.1 %); training with random occlusion limits it but does not remove it.",
        "A simple drop-plus-stillness rule is conservative: it ignores nearly all everyday movement (0 alerts for walking and standing) but misses a third of simulated falls, and a quick lie-back on a sofa raises 20 false alarms in 80. The 'I'm OK' countdown is therefore essential, not optional.",
        "Most of the end-to-end time is the deliberate 20 s countdown; the detection step adds a median of 3 s.",
        "The strength of the evidence is limited by the data: walking, picking up and every fall were evaluated on seeded motion added to real poses, not on real video.",
    ])


def sec_conclusion_applications(d):
    d.h2("Practical Applications")
    d.bullets([
        "**Older adults living alone:** a camera in the living room that warns a relative when a fall is confirmed, without recording video.",
        "**Home-care and assisted-living rooms:** a low-cost supplement to a panic button for residents who cannot press one.",
        "**Smart homes:** a daily timeline of activity (time lying, sitting, walking) and a warning if someone has not moved for a long time.",
        "**Rehabilitation and elder-care research:** the keypoint-only clip recorder provides a consented way to collect real sequences for further training.",
    ])
    d.p("These uses are for a supervised pilot only: the prototype has not been validated on real falls or with real users.")


def sec_conclusion_limits(d):
    d.h2("Known Limitations")
    d.bullets([
        "No real video: walking, picking up and falls are generated from still-image poses with seeded motion; sensitivity and specificity are not clinical figures.",
        "Small data: about 3,100 source images, 313 standing poses; the abstract's larger, more diverse dataset was not achieved, and the classifier is a RandomForest rather than a deep model.",
        "A third of simulated falls (83 of 240) were missed and 31 of 400 non-falls raised an alert.",
        "Telegram and e-mail delivery were implemented but never verified against live services; no SMS or audible alarm exists.",
        "One main person and one camera; no night or infra-red testing; one training run with no seed variation; no user study; no unit-test suite.",
    ])


def sec_future_improvements(d):
    d.h2("Improvements")
    d.bullets([
        "**Collect real video.** Use the in-app recorder (keypoints only, with consent) to record walking, picking up, sitting down and staged falls on a mat, retrain, and re-measure sensitivity on real sequences.",
        "**Verify alert delivery.** Configure a Telegram bot and a Gmail app password, send real alerts, and measure delivery success and time, replacing the 24.18 s estimate with a measured figure.",
        "**Tune the fall rule on real falls.** Search the drop ratio, window and stillness thresholds on recorded data, and report the sensitivity-specificity trade-off with several seeds.",
        "**Strengthen the weak classes.** Add standing and sitting data from varied rooms, camera heights and clothing; report results over several seeds.",
        "**Leg-occlusion handling.** Add upper-body-only features or a model trained specifically for partially visible bodies.",
    ])


def sec_future_features(d):
    d.h2("Additional Features")
    d.bullets([
        "**More alert channels:** SMS, push notifications on a phone app and a local audible alarm, as named in the abstract.",
        "**Multi-person and multi-camera rooms** with tracking, so that a visitor does not hide a person who has fallen.",
        "**Night and infra-red cameras**, with tests in real darkness rather than darkened stills.",
        "**Longer-term health insights:** weekly trends in time spent walking or lying, and alerts on changes from the person's usual pattern.",
        "**Two-way check-in:** a voice prompt or speaker call to ask whether the person is fine before alerting.",
    ])


def sec_future_deploy(d):
    d.h2("Scalability and Deployment")
    d.bullets([
        "**Edge deployment:** run the pose model and classifier on a small device (for example a single-board computer with a neural accelerator) next to the camera, sending only keypoints and alerts to the cloud.",
        "**Database and accounts:** move from SQLite to a server database, add one household per account with several rooms, and role-based access for carers.",
        "**Packaging:** a container image and an installer so that a non-technical family can set the system up; HTTPS and secret management for the tokens and the alert credentials.",
        "**Operations:** health checks, a heartbeat alert if the camera or the monitor stops, and logging of every alert for audit.",
    ])


def sec_future_research(d):
    d.h2("Further Research")
    d.bullets([
        "**Temporal deep models over skeletons,** such as spatial-temporal graph convolutional networks [13], trained on real sequences, compared with the RandomForest.",
        "**Multimodal fusion** in the spirit of the base paper [1]: combining the camera with WiFi sensing [24] or a wearable sensor to keep working when the person is out of view.",
        "**Clinical validation:** a supervised study in a care setting with real falls, near-falls and activities of daily living, reporting sensitivity, false alarms per day and caregiver response.",
        "**Privacy-preserving analytics:** keypoint-only storage, on-device processing and a formal assessment of what a skeleton stream reveals.",
        "**Personalisation:** adapt thresholds and the activity model to an individual's gait and furniture.",
    ])


def sec_references(d, heading=True):
    if heading:
        d.h2("References")
    for i, ref in enumerate(REFERENCES, 1):
        p = d.p(f"[{i}]\t{ref}", align="left", size=11, line=1.2, space_after=4)
        p.paragraph_format.left_indent = Inches(0.45)
        p.paragraph_format.first_line_indent = Inches(-0.45)
    if NOT_RETRIEVED:
        d.p("Entries " + ", ".join(f"[{n}]" for n in sorted(NOT_RETRIEVED)) + " come from the batch literature survey and could not be retrieved in full; they are listed as given "
            "and no result from them is quoted in this report.", italic=True, size=10.5)


def appendix_a(d):
    d.p("The listings below are extracted from the source files when this report is built, so they match the code that produced the results.")
    d.h2("Fall Detection")
    d.code(_grab("backend/app/services/fall.py", "def update", 46), "FallDetector.update(): impact test, in backend/app/services/fall.py")
    d.code(_grab("backend/app/services/fall.py", 'if self.state == "possible_fall"', 40), "FallDetector.update(): confirmation window")
    d.h2("Pose Geometry and Window Features")
    d.code(_grab("backend/app/services/features.py", "def body_geometry", 20), "body_geometry() in backend/app/services/features.py")
    d.code(_grab("backend/app/services/features.py", "def window_features", 40), "window_features() in backend/app/services/features.py")
    d.h2("Alert Dispatch")
    d.code(_grab("backend/app/services/alerts.py", "def dispatch(", 36), "dispatch() in backend/app/services/alerts.py")
    d.code(_grab("backend/app/services/alerts.py", "class AlertWatchdog", 24), "AlertWatchdog in backend/app/services/alerts.py")
    if getattr(d, "report", False):
        d.p("The listings of model training and of the alert-raising routine are given in the chapter on implementation and in the project source and are not repeated here.")
        return
    d.h2("Raising an Alert")
    d.code(_grab("backend/app/services/monitor.py", "def raise_fall_alert", 15), "raise_fall_alert() in backend/app/services/monitor.py")
    d.h2("Training the Activity Classifier")
    d.code(_grab("ml/train.py", "def main", 42), "main() in ml/train.py")


def appendix_b(d):
    d.h2("Installation Guide")
    d.p("CareWatch runs on Windows 10 or 11 with Python 3.11 and Node.js 18 or newer (tested with Node 24). A webcam, or an Android phone with the free IP Webcam application on the same Wi-Fi, is "
        "optional because the sample video can be used. The steps below are those of the project's run guide (`docs/03_HOW_TO_RUN.md`); the ports 8208 (API) and 5208 (interface) are fixed.")
    d.numbered([
        "Run `setup.bat` once from the project folder. It creates `venv`, installs the CPU build of PyTorch and the packages of `requirements.txt`, and runs `npm install` in `frontend` (about 5-10 minutes the first time).",
        "To enable alert delivery, fill in `TELEGRAM_BOT_TOKEN`, `SMTP_USER` and `SMTP_PASSWORD` in `.env` (see `docs/ALERTS_SETUP_WARNING.md`). Without them alerts are detected and logged but reported as undelivered.",
        "Run `run.bat`. It starts the backend at http://127.0.0.1:8208 (API documentation at /docs) and the frontend at http://localhost:5208 and opens the browser; use `localhost`, not 127.0.0.1.",
        "Sign in with the demo account `demo@carewatch.app` / `CareWatch123`, or register a new account.",
        "Without a camera, enter the full path of `data\\sample\\demo_fall.mp4` as the camera source and start monitoring.",
        "To check the whole system with the backend running: `venv\\Scripts\\python.exe scripts\\smoke_test.py` (22 checks). If the first run fails at the frames-per-second check, wait for the pose model to load and run it again.",
        "To reproduce the evaluation: `python ml/eval.py` (writes `experiments/eval/metrics.json`) and `python ml/train.py` (writes `models/activity_rf.joblib` and `experiments/metrics.json`); `scripts/download_data.py` fetches the full public datasets.",
    ])
    d.h2("User Guide")
    d.table([["Screen", "Task and how"],
             ["Contacts and settings", "Add family members with an e-mail address and/or a Telegram chat ID ('Look up chats' lists people who messaged the bot); set the room name, camera source, privacy mode, low-light mode, confirmation window, countdown and inactivity threshold"],
             ["Live monitor", "Choose the camera source (0 = webcam, `http://PHONE-IP:8080/video` for a phone, or a video file) and press Start monitoring; the activity, its probabilities and the fall state update live and only the skeleton is shown"],
             ["Fall dialog", "When a fall is confirmed a red countdown appears on every screen. Press I'm OK to cancel; if nobody does, the alert goes to every active contact with a snapshot"],
             ["Record a training clip", "Choose an activity and 2-30 seconds and press Record clip; only keypoints are saved, with the person's consent"],
             ["Alerts", "Review every alert with its status, times and per-contact delivery result; send a test alert; open the snapshot"],
             ["Daily report", "Choose a day to see time per activity, a timeline, the falls and long-inactivity warnings (set the threshold to 0.5 min for a quick demonstration)"],
             ["Model performance", "Shows the accuracy and F1 under four conditions, fall sensitivity and specificity, latency and the confusion matrix"]],
            "User guide", widths=[0.2, 0.8], font=9.5)
    if not getattr(d, "report", False):
        d.p("CareWatch is a prototype. Its fall detector has been evaluated only on simulated sequences, alert delivery has not been verified against live services, and the demo password "
            "and the signing secret in `.env` must be changed before any real deployment.")


def appendix_c(d):
    d.p("Additional captures of the running application (31 October 2026, 1440 by 900 pixels).")
    extra_block(d)
