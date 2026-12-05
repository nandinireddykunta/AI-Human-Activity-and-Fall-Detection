"""Chapters 3 and 4 content: feasibility study and system requirements and analysis (CareWatch).

Every figure comes from docs/REPORT_FACTS.md and experiments/**/metrics.json. References are numbered as in doc_common.REFERENCES.
"""
from __future__ import annotations

from doc_common import PRODUCT, eval_metrics, train_metrics

T = train_metrics()
EV = eval_metrics()
LAT = EV["latency"]
FALL = EV["fall"]


# ------------------------------------------------------------------ Chapter 3: feasibility
def sec_feasibility_technical(d):
    d.h2("Technical Feasibility")
    d.p("Technical feasibility asks whether the required capabilities exist as mature components and whether one ordinary computer can run them in "
        "real time. For CareWatch every capability is available as free software, and the measurements below show that the chain fits on a CPU.")
    d.table([["Capability", "Component", "Evidence that it is feasible"],
             ["Pose estimation", "Ultralytics YOLO11n-pose, 480 px [7], 17 COCO keypoints [8]", f"{LAT['pose_ms_per_frame']} ms per frame on CPU"],
             ["Frame handling and enhancement", "OpenCV 4.10 [25]: grabber thread, blur, gamma, CLAHE [12]", "Only the newest frame is kept, so no lag builds up"],
             ["Activity classification", "scikit-learn 1.6.1 Random Forest [10], [11]", f"{LAT['classifier_ms_per_window']} ms per window; trained in {T['train_seconds']} s"],
             ["Fall detection", "Rule-based state machine in NumPy", "Runs on the same skeleton stream at negligible cost"],
             ["API and storage", "FastAPI 0.115.6 [30], SQLAlchemy 2.0.36, SQLite", "Six tables; no server to install"],
             ["Authentication", "PyJWT [26] and bcrypt [27]", "Standard, documented schemes"],
             ["Alerts", "Telegram Bot API [29] and Gmail SMTP [28]", "Code written; the live services were not configured during testing"],
             ["Interface", "React, Vite, Recharts, three.js landing scene", "Polls the monitor state; runs in a normal browser"]],
            "Technical building blocks and the evidence for each", widths=[0.2, 0.42, 0.38], font=9.5)
    d.p(f"The whole pipeline, pose model plus classifier, runs at {LAT['pipeline_fps']} fps on an Intel Core i5-12500 with 15.7 GB of memory and no graphics "
        "card; when the machine is busy with other applications the live rate was 7 to 15 fps, and a demonstration run showed 14.7 to 15 fps. A "
        "fall unfolds over seconds, so even 7 fps gives the detector several frames per second of evidence. The technical risk lies not in speed but "
        "in data: the public datasets contain no video, so motion had to be synthesised. That risk is accepted and reported rather than hidden.")
    d.p("**Skills.** The team needed Python, scikit-learn, OpenCV, REST design, SQL, React and the use of an external pose model; all were available. "
        "**Data feasibility.** Three public image sets with permissive or research licences supplied 3,100 source images and 8,817 extracted poses (the "
        "CCTV set is licensed CC BY-NC-SA 4.0, which restricts commercial use).")


def sec_feasibility_economic(d):
    d.h2("Economic Feasibility")
    d.p("No prices are asserted here because none were measured. The cost structure can still be described, and it is what makes the project "
        "economically feasible as a prototype.")
    d.table([["Cost category", "CareWatch", "Remark"],
             ["Software licences", "None", "All components are open source (YOLO11n weights are licensed by Ultralytics, whose terms apply to any commercial use)"],
             ["Development hardware", "One existing desktop (Core i5-12500, 15.7 GB, no GPU)", "No GPU purchase needed"],
             ["Camera", "A webcam or a phone running an IP-camera app", "No dedicated camera is required; the sample video also works"],
             ["Hosting", "None: runs locally", "Cloud hosting would add recurring cost and a privacy question"],
             ["Messaging", "Telegram bot (free to create) and a Gmail account with an app password", "Usage limits of the services apply"],
             ["People", "Four students and one guide", "Effort, not cash"],
             ["Ongoing", "Electricity and an always-on computer", "A single-board computer could replace the desktop (not tested)"]],
            "Cost categories of CareWatch", widths=[0.2, 0.38, 0.42], font=9.5)
    d.p("Compared with the alternatives described in the literature, the economic argument is simple: a wearable needs a device per person, a depth or "
        "WiFi-sensing system needs special hardware [17], [24], and a commercial monitoring service needs a subscription, whereas CareWatch needs a "
        "computer and a camera the household may already own. The benefit, faster help after a fall, is real but was not quantified in this "
        "project; no cost-benefit figure is claimed.")


def sec_feasibility_operational(d):
    d.h2("Operational Feasibility")
    d.bullets([
        "**Setup.** `setup.bat` creates the virtual environment, installs the packages and runs `npm install`; `run.bat` starts the back end on port 8208 and the front end on port 5208 and opens the browser.",
        "**Daily use.** The caregiver signs in, starts monitoring and can close the browser; the monitor runs in a back-end thread and resumes after a restart because the `monitor_running` setting is stored.",
        "**The monitored person does nothing** except press 'I'm OK' on the screen if the alarm is false. The dialog appears on every screen of the application.",
        "**Caregiver effort.** Contacts, the camera source, the privacy switch, the low-light mode and the three timing thresholds are set on one page.",
        "**Acceptance.** The privacy-first design (skeleton only, no stored video) addresses the main objection to home cameras; real acceptance by older people was not studied.",
        "**Maintenance.** The classifier can be retrained in about 31 s with `ml/train.py`, and clips recorded in the app are picked up automatically at the next training.",
    ])
    d.p("Operationally the system is feasible for a technically comfortable family or a hostel or care-home pilot. It is not yet feasible for an unattended "
        "household: it needs credentials set in an environment file and a computer that stays on.")


def sec_feasibility_legal(d):
    d.h2("Legal and Ethical Feasibility")
    d.p("Continuous camera monitoring raises consent and data-protection duties. CareWatch's design limits the exposure: monitoring starts only when a caregiver "
        "starts it, frames are never written to disk, the default live view is a skeleton, and training clips contain keypoints only and are to be recorded "
        "with the person's consent. The only stored image is the alert snapshot, which is kept in a git-ignored folder. Dataset licences were respected: "
        "the CCTV set is CC BY-NC-SA 4.0 [31], and the other two are used as listed on Kaggle [32], [33]. The project makes no medical claim.")


def sec_feasibility_schedule(d):
    d.h2("Schedule Feasibility")
    d.p("Only a few dates are recorded reliably in the repository, so the table lists the phases in order with the dates that can be shown; no "
        "week-by-week plan is claimed.")
    d.table([["Phase", "Recorded date", "Outcome"],
             ["Problem study and survey", "Batch details applied on 19 Sep 2026", "Problem statement, objectives, base paper and literature-survey list"],
             ["Data, pose extraction and model", "Model files dated 29 Sep 2026", "Keypoint extraction, sequence builder, trained Random Forest, first evaluation"],
             ["Application and interface", "Interface rebuilt on 15 Oct 2026", "FastAPI back end, React interface, alert watchdog, smoke test"],
             ["Documentation and capture", "Reported 31 Oct 2026", "Screenshots, report facts, review decks, chapter documents, final report and conference-style paper"]],
            "Project phases", widths=[0.26, 0.28, 0.46], font=9.5)
    d.p("The schedule was feasible because each heavy component was an existing library or pretrained model. The work that did not fit is the work that "
        "needs other people or other equipment: recording real clips and falls, configuring and timing real Telegram and e-mail delivery, and a field trial.")


def sec_feasibility_summary(d):
    d.h2("Advantages and Constraints")
    d.table([["Advantages", "Constraints"],
             ["Runs on one CPU: 29.6 ms pose, 23.8 fps pipeline", "Activity model is a Random Forest on pose keypoints, not an end-to-end deep network"],
             ["Camera-only; nothing to wear or charge", "About 3,100 public still images; no real video"],
             ["Privacy mode shows a skeleton; no video stored", "Walking, picking up and every fall are synthetic motion over real poses"],
             ["Low-light handling measured: 85.40% unenhanced, 86.20% enhanced", "Occlusion costs accuracy: 79.13% with the legs hidden"],
             ["Fall rule is transparent and tunable", f"Sensitivity {100 * FALL['sensitivity']:.2f}% on simulated falls; {FALL['fn']} of {FALL['positives']} missed"],
             ["Countdown lets the person cancel false alarms", "Sit-then-lie-back raises false alerts in 20 of 80 cases"],
             ["Free software and local hosting", "Alert delivery never exercised against Telegram or Gmail; no SMS or alarm"],
             ["22-check end-to-end smoke test passes", "No unit-test suite, single run, no user study"]],
            "Advantages and constraints of the proposed system", widths=[0.5, 0.5], font=9.5)
    d.p("Overall the project is feasible as a measured prototype. It is not yet feasible as a safety product without the work listed under future scope.")


# ------------------------------------------------------------------ Chapter 4: analysis
def sec_existing(d):
    d.h2("Existing System and its Limitations")
    d.p("The batch literature survey describes four existing approaches: wearable-sensor HAR using accelerometers and gyroscopes [21]; vision-based HAR using "
        "convolutional and recurrent models on video datasets [2], [3], [4]; standalone fall-detection devices and panic buttons [14], [15]; and "
        "WiFi-based and multimodal HAR in research settings [1], [24]. A typical household today relies on none of them or on a panic button.")
    d.table([["Limitation", "Where it shows"],
             ["Small datasets and controlled environments limit real-world accuracy", "Vision HAR trained on acted, well-lit clips"],
             ["Accuracy drops in low light and with occlusion", "Camera-only recognisers; the reason the base paper adds a second modality [1]"],
             ["Recognition and fall detection are separate systems", "A HAR model tells what the person does; a fall device tells only about falls"],
             ["No automatic emergency alerting", "Research prototypes stop at a label; panic buttons need the person to act"],
             ["Wearables must be worn and charged constantly", "Accelerometer pendants and watches"],
             ["Privacy of video", "Cloud cameras send the picture away"]],
            "Limitations of the existing systems", widths=[0.5, 0.5], font=9.5)
    d.p("A person who has fallen and is unconscious cannot press a button, a wearable left on a bedside table does not help, and a recogniser that "
        "shows 'lying' on a screen nobody watches helps no one.")


def sec_proposed(d):
    d.h2("Proposed System and its Advantages")
    d.p(f"{PRODUCT} is the proposed system. A camera frame passes through an optional low-light enhancement, YOLO11n-pose finds the main person's 17 keypoints, "
        "a 20-frame window becomes 123 features, a Random Forest names the activity, and a separate rule watches the same skeleton for a fall. A confirmed fall opens "
        "a 20 s countdown on every screen; if nobody answers, Telegram and e-mail messages with a snapshot go to the active contacts. Every activity segment, alert and "
        "inactivity warning is stored in SQLite and appears in the daily report and the alert history.")
    d.table([["Element", "Existing systems", "CareWatch"],
             ["Sensor", "Wearable, depth camera, WiFi hardware", "One ordinary camera or phone"],
             ["Recognition", "Separate from fall detection", "Six activities and falls from one skeleton stream"],
             ["Low light and occlusion", "Accuracy drops", "Runtime enhancement, training augmentation, measured conditions"],
             ["Emergency response", "None or manual", "Cancellable countdown, then Telegram photo and e-mail"],
             ["Privacy", "Raw video or none", "Skeleton-only view, no stored video, one snapshot per alert"],
             ["Monitoring", "Instant label only", "Timeline, daily report, long-inactivity warning"],
             ["Cost", "Device per person or special hardware", "Free software on a computer the household may already own"]],
            "Existing systems compared with CareWatch", widths=[0.2, 0.36, 0.44], font=9.5)
    d.p("The advantages are integration, privacy and low cost. The weaknesses are the limits listed in Section 1.8: the classifier is not a deep network, the motion data "
        "are synthetic, only 65.42% of simulated falls are caught, and alert delivery has not been proven against the real services.")


FR = [
    ("F1", "Pose estimation: find the main person's 17 keypoints in every frame from a webcam, phone camera or video file", "services/pose.py; POST /api/monitor/start", "Live monitor"),
    ("F2", "Activity recognition: label walking, standing, sitting, lying, drinking, picking up from a 20-frame window; show probabilities and a timeline", "services/features.py, activity.py; GET /api/monitor/state", "Live monitor, Daily report"),
    ("F3", "Fall detection: impact rule, 3 s confirmation, recovery check, 20 s countdown, 'I'm OK' cancel", "services/fall.py; POST /api/alerts/{id}/ok", "Fall dialog, Alerts"),
    ("F4", "Low-light handling: enhance dim frames automatically (mean brightness < 80); mode auto, on or off", "services/monitor.py; PUT /api/settings", "Live monitor badge, Contacts and settings"),
    ("F5", "Emergency alerts: send a Telegram photo and an e-mail to every active contact; record per-contact result and timing; test alert", "services/alerts.py; POST /api/alerts/test; GET /api/alerts, /api/alerts/{id}/snapshot", "Alerts"),
    ("F6", "Privacy: skeleton-only live view by default; no frames stored; snapshot only with an alert; keypoint-only clips", "GET /api/monitor/frame.jpg (404 under privacy mode); POST /api/monitor/record", "Live monitor"),
    ("F7", "Daily report and inactivity: time per activity, timeline, long-inactivity warnings, listed falls", "GET /api/reports/daily, /api/reports/days", "Daily report"),
    ("F8", "Evaluation: show training and evaluation metrics and live alert statistics", "GET /api/metrics", "Model performance"),
    ("F9", "Accounts: register, log in, demo login; JWT-protected routes", "POST /api/auth/register, /login; GET /api/auth/me", "Login"),
    ("F10", "Contacts and settings: manage emergency contacts; room, camera, privacy and threshold settings; find Telegram chat IDs", "GET/POST/PUT/DELETE /api/contacts; GET/PUT /api/settings; GET /api/telegram/chats", "Contacts and settings"),
]


def sec_requirements_functional(d):
    d.h2("Functional Requirements")
    d.p("The functional requirements follow the eight product features F1 to F8 (pose, activity, fall, low light, alerts, privacy, daily report and "
        "inactivity, evaluation) and add two supporting ones, accounts and contacts. Each is traced to the code, the API operations and the screen.")
    d.table([["ID", "Requirement", "Code / API operations", "Screen"]] + [list(r) for r in FR],
            "Functional requirements traced to the code, the API and the interface", widths=[0.06, 0.38, 0.36, 0.20], font=8.5)
    d.p("All ten requirements are implemented and were exercised by the 22-check smoke test or the evaluation scripts. Where a requirement is only partly "
        "met, Chapter 8 says so: F5 is implemented but its delivery to real services was not exercised; F3 detects falls from standing height only; F2 is "
        "trained on synthetic motion for walking and picking up.")
    d.p("**Objectives to requirements.** O1 (recognise activities) maps to F1 and F2; O2 (robustness in low light and occlusion) to F4 and the training "
        "augmentation; O3 (detect falls) to F3; O4 (alert caregivers) to F5; O5 (continuous monitoring) to F2, F7 and the stored `monitor_running` setting; "
        "and O6 (evaluate accuracy and latency) to F8.")


def sec_requirements_nonfunctional(d):
    d.h2("Non-Functional Requirements")
    d.table([["Quality", "Requirement", "Measured or verified"],
             ["Speed", "Process frames fast enough for live monitoring on a CPU", f"Pose {LAT['pose_ms_per_frame']} ms, classifier {LAT['classifier_ms_per_window']} ms, pipeline {LAT['pipeline_fps']} fps; live 7 to 15 fps with other applications"],
             ["Alert latency", "A confirmed fall should reach the family promptly, with time to cancel", f"Confirmation mean {FALL['detection_latency_s']['mean']} s (median {FALL['detection_latency_s']['median']} s, 95th percentile {FALL['detection_latency_s']['p95']} s); 20 s countdown; estimated impact-to-send {LAT['end_to_end_s']} s excluding delivery, which was not measured"],
             ["Accuracy", "Recognise six activities, also in dim light and with occlusion", "86.89% test accuracy; 86.27%, 85.40%, 86.20% and 79.13% in the four conditions"],
             ["Fall quality", "Catch falls, ignore ordinary movement", f"Sensitivity {100 * FALL['sensitivity']:.2f}%, specificity {100 * FALL['specificity']:.2f}% on 640 simulated sequences"],
             ["Privacy", "No video stored; skeleton view by default", "Smoke test: state has no image and frame.jpg returns 404 under privacy mode"],
             ["Security", "Protected API; hashed passwords", "bcrypt [27] and signed tokens [26]; wrong password returns 401; CORS limited to the front-end origin"],
             ["Reliability", "Survive a restart; never crash on a network error", "Monitoring resumes from the stored setting; alert channel errors are caught and reported per contact"],
             ["Usability", "Clear screens, a one-button cancel", "Full-screen 'I'm OK' dialog on every screen; seven screens"],
             ["Portability", "Run on a normal Windows PC", "Python 3.11 and Node 24; `setup.bat` and `run.bat`"],
             ["Maintainability", "Small readable modules; retrainable", "About 1,470 lines of Python in `backend/app` and about 740 in `ml/`; retraining takes about 31 s"]],
            "Non-functional requirements and how each is met", widths=[0.15, 0.3, 0.55], font=9)


def sec_requirements_platform(d):
    d.h2("Hardware and Software Requirements")
    d.table([["Item", "Used in this project", "Minimum or note"],
             ["Processor", "Intel Core i5-12500", "A recent multi-core CPU; no GPU is used"],
             ["Memory", "15.7 GB", "Several GB free; the model and Python stack are the main users"],
             ["Camera", "Webcam, phone as network camera, or video file", "Fixed camera that sees most of the body"],
             ["Storage", "Datasets about 220 MB (CCTV set 165 MB, fall set 52 MB) plus models about 25 MB", "A few hundred MB"],
             ["Operating system", "Windows 11 Pro", "Windows scripts provided; the code is plain Python and Node"],
             ["Languages", "Python 3.11.9; Node 24", ""],
             ["Back end", "FastAPI 0.115.6, SQLAlchemy 2.0.36, PyJWT 2.10.1, bcrypt 4.2.1, requests 2.32.3", "Pinned in `requirements.txt`"],
             ["Vision and ML", "Ultralytics 8.3.61, OpenCV 4.10.0.84, scikit-learn 1.6.1, NumPy < 2.3, joblib", "YOLO11n-pose weights (about 6 MB)"],
             ["Front end", "React, Vite, Recharts, framer-motion, GSAP, three.js", "A current browser"],
             ["Database", "SQLite file `data/app.db`", "No server needed"],
             ["Alert services", "Telegram bot token; Gmail address and app password", "Set in `.env`; not configured on the test machine"]],
            "Hardware and software platform", widths=[0.17, 0.5, 0.33], font=9)
    d.p("The reported timings were measured on the machine in the first rows; they will differ on other hardware, and the live rate falls when other "
        "applications compete for the CPU.")


def sec_roles(d):
    d.h2("User Roles and Constraints")
    d.table([["Role", "Who", "Can do"],
             ["Caregiver (account holder)", "A family member, nurse or hostel warden who signs in", "Start and stop monitoring, view the skeleton, set contacts and thresholds, answer alerts, read the daily report, alert history and evaluation screen"],
             ["Monitored person", "The elderly person in the room; has no login", "Press 'I'm OK' on the screen to cancel a countdown; is otherwise passive"],
             ["Alert recipient", "A contact with a Telegram chat ID or an e-mail address", "Receives the alert message and snapshot; has no access to the application"]],
            "User roles", widths=[0.22, 0.34, 0.44], font=9.5)
    d.p("There is a single account type: the application has no administrator role and no separate permission levels, and any signed-in caregiver sees all data in the "
        "database. A demonstration account (`demo@carewatch.app`) is created on first start.")
    d.p("**Constraints.** One main person per camera; a fixed viewpoint; falls from standing height; credentials must be set before any alert can be delivered; "
        "the computer must stay on; and confirmation, countdown and inactivity thresholds are bounded (countdown 5 to 300 s) so that a setting cannot disable the alarm.")
