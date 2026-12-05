"""Chapter 1 content: domain, motivation, problem, need, objectives, scope, contributions, limitations, organisation (CareWatch).

Every figure comes from docs/REPORT_FACTS.md and experiments/**/metrics.json. References are numbered as in doc_common.REFERENCES.
"""
from __future__ import annotations

from doc_common import PRODUCT, eval_metrics, train_metrics

T = train_metrics()
EV = eval_metrics()
FALL = EV["fall"]
COND = EV["activity"]["conditions"]


def pct(x, n=1):
    return f"{100 * x:.{n}f}%"


def sec_domain(d):
    d.h2("Introduction to the Project Domain")
    d.paras(
        "The domain of this project is **vision-based human activity recognition (HAR) and fall detection for elderly care and smart homes**. "
        "HAR automatically identifies what a person is doing from sensor or video data. Wearable sensors such as accelerometers and "
        "gyroscopes were the first practical route [21]; cameras followed, first with hand-designed descriptors and two-stream networks "
        "[22], then with 3-D convolutional networks [23] and, more recently, with skeleton-based models that classify the movement of body "
        "joints [13]. Surveys of deep-learning HAR and of vision-based fall detection for the elderly, such as those in the batch literature "
        "survey [2], [3], [4], describe the same trend: recognition accuracy keeps rising on benchmark data.",
        "Fall detection is a close relative of HAR with a sharper consequence. A fall is a short, rare event that can injure an older "
        "person who then cannot get up, and it matters most for people who live alone [20]. The fall-detection literature separates "
        "wearable, ambient and camera-based approaches and notes their trade-offs: wearables must be worn and charged, ambient sensors are "
        "limited to one place, and cameras raise privacy concerns but need nothing from the person [14], [15], [16]. Camera-based "
        "detection has been built from depth maps [17], hand-crafted spatio-temporal descriptors with support vector machines [18] and "
        "convolutional networks [19].",
        f"The base paper of this project [1], WiViHAR, improves activity recognition under lighting change and occlusion with deep "
        "networks and multimodal fusion of WiFi and vision. The batch literature survey adds a hybrid deep-learning model for activity "
        "recognition and fall detection for the elderly [5]. What the survey identifies as missing is the combination: recognition research "
        "optimises accuracy, while fall detection and emergency response are rarely part of the same real-time system.",
        f"**{PRODUCT}**, the system built here, joins the two on one ordinary computer. A camera feeds a pretrained pose network "
        "(YOLO11n-pose [7], trained on the COCO keypoint format [8]), which reduces each frame to 17 body keypoints. A Random Forest [10] "
        "classifies 20-frame windows of those keypoints into six activities; a rule-based detector watches the same skeleton for a "
        "rapid drop to the floor followed by stillness; and an alert watchdog contacts family members through Telegram [29] and e-mail "
        "[28] unless the person presses 'I'm OK'. The web application is a FastAPI [30] back end with a React front end, and it can "
        "run on a laptop with the browser closed.",
        "Two points of wording are made at the outset. First, the deep-learning part of CareWatch is the pretrained pose network; the "
        "activity classifier is a classical Random Forest, so the system is not an end-to-end deep network. Second, the public data "
        "available to the team are still images, so walking, picking up objects and all falls are evaluated on motion that a seeded "
        "script adds to real poses. The report states these facts wherever a result depends on them.")


def sec_motivation(d):
    d.h2("Background and Motivation")
    d.paras(
        "**Falls and living alone.** Falls are a major cause of injury in older age [20]. The injury is often made worse by the time "
        "spent on the floor before anyone notices, which is why a system must not only detect a fall but also tell somebody. "
        "A panic button helps only if the person is conscious and able to reach it, and a wearable helps only if it is worn and charged "
        "[15].",
        "**Small, controlled data.** Most HAR systems are trained on small datasets recorded in controlled conditions, with good light "
        "and a clear view of the whole body, and their accuracy drops in a real home where a lamp is off or a sofa hides the legs. The "
        "base paper tackles this directly for lighting change and occlusion [1]. CareWatch takes the same two stress conditions as "
        "its evaluation axes and measures them: darkened images, with and without enhancement, and windows with the legs hidden.",
        "**Recognition without response.** Systems that recognise activities rarely do anything about an emergency. In the batch "
        "literature survey, recognition and fall detection appear as separate systems and automatic alerting is absent. Joining them "
        "lets one skeleton stream serve several purposes: a timeline of daily activity for the family, a long-inactivity warning, and an alarm.",
        "**Privacy.** A camera in a living room is acceptable to few people unless it is clear what happens to the video. CareWatch "
        "therefore keeps frames in memory only, shows the family a skeleton instead of the picture by default, and saves one image "
        "only when an alert is sent.",
        "**Cost and hardware.** A solution that needs a graphics card or a cloud subscription will not reach most households. The "
        "design target was a single CPU: the pose model takes 29.6 ms per frame and the whole pipeline runs at 23.8 fps on the test machine, "
        "an Intel Core i5-12500 with 15.7 GB of memory and no GPU.")


def sec_problem(d):
    d.h2("Problem Statement")
    d.p("The problem statement of the batch is reproduced first, followed by the working interpretation used in this report.")
    d.bullets([
        "HAR systems trained on small, controlled datasets fail in real homes.",
        "Accuracy drops in low light and with occlusion.",
        "Falls go unnoticed when elderly people live alone.",
        "Existing systems do not send emergency alerts automatically.",
    ])
    d.p("**Need:** a robust monitoring system that recognises activities, detects falls and alerts caregivers immediately.")
    d.p("Stated as an engineering problem: given a video stream from one fixed camera, produce a live label for the main person's activity "
        "from a fixed set of six, decide within a few seconds whether the person has fallen and stays on the floor, give them a chance to cancel, "
        "and otherwise notify their contacts with evidence, while keeping the video private and running in real time on a CPU. The "
        "evaluation question is how well each step works when the room is dim or the legs are hidden, how many falls are caught and how many "
        "ordinary movements are wrongly flagged, and how long the chain takes.")


def sec_need(d):
    d.h2("Need for the System")
    d.bullets([
        "**Timely help.** A fall that is noticed immediately and reported with a snapshot shortens the time an older person lies on the floor.",
        "**No wearable.** The person does not have to wear, charge or remember a device; one camera covers a room.",
        "**Robust to ordinary rooms.** The system must keep working when the lamp is off or furniture hides part of the body.",
        "**Fewer false alarms.** A confirmation window and a 20 s 'I'm OK' countdown let the person cancel a mistaken alert before the family is disturbed.",
        "**Context for caregivers.** A daily report of time spent walking, sitting or lying, and a warning after long inactivity, show a change in routine before an emergency.",
        "**Affordable and private.** A free software stack on a CPU, with skeleton-only viewing, can be installed at home without sending video elsewhere.",
        "**Teaching value.** For the team the project exercises a complete stack: pose estimation, feature engineering, a classifier, a rule-based state machine, a REST API, a database, alert integrations, a React interface and a repeatable evaluation.",
    ])
    d.p("The need is therefore for a working, inspectable and honestly evaluated prototype, not for a certified medical device. Whether it "
        "would catch real falls in real homes is a question for a field study that has not been run.")


def sec_objectives(d):
    d.h2("Objectives")
    d.p("The project has six objectives, taken from the batch objectives document:")
    d.numbered([
        "Recognise daily activities from video using deep learning (delivered: YOLO11n-pose keypoints and a Random Forest recognise six activities; the learned deep network is the pretrained pose model, not the activity classifier).",
        "Improve robustness in low light and partial occlusion (delivered as runtime enhancement, darkened and leg-hidden training windows, and measured conditions; occlusion still costs about 7 accuracy points).",
        "Detect accidental falls in real time (delivered as a rule-based detector; 65.42% sensitivity and 92.25% specificity on simulated sequences, not on recorded real falls).",
        "Send automatic emergency alerts to caregivers and family (delivered as a countdown dialog, Telegram and e-mail code; no real message was ever delivered during testing because no credentials were configured).",
        "Provide continuous monitoring for elderly care and smart homes (delivered as a background monitor thread with an activity timeline, daily report, inactivity warning and resume-after-restart).",
        "Evaluate recognition accuracy and alert latency (delivered for accuracy, fall detection and compute time; delivery time is not measured).",
    ])
    d.p("Chapter 8 measures each objective against the results and states where an objective was met only in part.")


def sec_scope(d):
    d.h2("Scope of the Project")
    d.h3("In scope")
    d.bullets([
        "One camera per monitor: a webcam index, a phone running an IP-camera app, or a video file, tracking the largest person in view.",
        "Pose estimation with YOLO11n-pose at 480 px on CPU and 17 COCO keypoints per frame.",
        "Recognition of six activities: walking, standing, sitting, lying, drinking water and picking up objects, with a live timeline.",
        "Fall detection from a standing posture with a 3 s confirmation window, a cancellable 20 s countdown, and Telegram plus Gmail alerts with a snapshot.",
        "Low-light enhancement at runtime and in training; occlusion-aware training; privacy mode with skeleton-only viewing.",
        "Accounts with bcrypt-hashed passwords [27] and signed bearer tokens [26]; emergency contacts; adjustable settings; alert history.",
        "A daily report with time per activity, long-inactivity warnings and listed falls.",
        "An evaluation screen reporting accuracy, F1, fall sensitivity and specificity, latency and live alert statistics.",
    ])
    d.h3("Out of scope")
    d.bullets([
        "Multiple people tracked at once, multi-camera rooms and re-identification.",
        "Falls from a bed or chair as a targeted case; the detector looks for a fall from standing height.",
        "SMS text messages, audible alarms and mobile push notifications, which the abstract lists but the build does not implement.",
        "WiFi sensing or any other non-visual sensor, and sensor fusion with wearables.",
        "Night-vision or infrared cameras and outdoor scenes.",
        "Cloud hosting, mobile apps, medical certification and integration with emergency services.",
        "A user study with elderly people.",
    ])
    d.h3("Assumptions")
    d.bullets([
        "The camera is fixed, at a height that shows most of the body, and the person of interest is the largest one in view.",
        "The person consents to monitoring, and recorded clips contain keypoints only.",
        "The computer stays on and connected to a network when alerts are expected.",
        "The family sets up Telegram and Gmail credentials in the environment file before relying on alerts.",
    ])


def sec_contrib(d):
    d.h2("Key Contributions")
    d.numbered([
        "**An integrated pipeline** that joins pose estimation, six-class activity recognition, fall detection, a cancellable countdown and caregiver alerts in one application running at 23.8 fps on a CPU.",
        "**A window-feature design**: 57 per-frame values and 123 per-window features built from a skeleton, including torso angle, box aspect, knee angle and relative wrist and leg motion, classified by a 300-tree Random Forest at 86.89% test accuracy.",
        "**A confirm-then-countdown fall rule** that combines a drop of more than 0.35 body heights, or an upright-to-horizontal tip from full standing height, with posture, stillness and a recovery check, and that keeps the last posture when the person is hidden after the impact.",
        "**A robustness study** in four conditions (normal, dim, dim with enhancement, legs hidden) and a measurement of how enhancement changes pose-detection rate (99.16%, 92.02%, 88.38%), including the trade-off it causes.",
        "**A privacy-first design**: skeleton-only viewing by default, no stored video, keypoint-only training clips and a single snapshot per alert.",
        "**A candid evaluation** that separates real poses from synthetic motion, reports failure scenarios such as sit-then-lie-back (20 of 80 false alerts) and legs-hidden falls (46 of 80 caught), and lists what was never measured.",
    ])


def sec_limits(d):
    d.h2("Limitations and Assumptions")
    d.p("The limitations that matter most for reading the results are listed here and returned to in Chapters 7 to 10.")
    d.bullets([
        "**Classical classifier on pose keypoints.** The activity model is a Random Forest over hand-built features; no end-to-end deep network was trained.",
        "**Small, still-image data.** About 3,100 public source images yield 8,817 extracted poses, only 313 of them standing and only 11 standing poses in the test split. The standing and sitting classes are the weakest.",
        "**Synthetic motion.** There is no walking, picking-up or fall video. A seeded script adds sway, gait, bending and gravity-eased drops to real poses. Walking (96.6% F1) and picking up (99.7% F1) score high partly because their synthetic patterns are distinctive.",
        f"**Simulated falls.** Sensitivity {pct(FALL['sensitivity'], 2)} and specificity {pct(FALL['specificity'], 2)} come from 640 sequences built from real poses, not from recorded falls; they are not clinical figures. {FALL['fn']} of {FALL['positives']} falls were missed.",
        "**No real alert delivery.** Telegram and Gmail are unconfigured on the test machine, so every alert was logged as undelivered; the delivery code was exercised only up to the credential check.",
        "**One person, one camera.** The largest person is tracked; a second person or a camera that cannot see the room defeats the system.",
        "**Single run.** The reported numbers come from one seeded run; no multi-seed study was made.",
        "**Vision only.** The base paper's WiFi-and-vision fusion is not reproduced, and its figures are not compared.",
    ])


def sec_organisation(d):
    d.h2("Organisation of the Report")
    d.table([["Chapter", "Title", "Contents"],
             ["1", "Introduction", "Domain, motivation, problem, need, objectives, scope, contributions, limitations"],
             ["2", "Literature Survey", "Base paper, related work by theme, datasets and algorithms, research gap"],
             ["3", "Feasibility Study", "Technical, economic, operational and schedule feasibility"],
             ["4", "System Requirements and Analysis", "Existing and proposed systems, functional and non-functional requirements, platform, roles"],
             ["5", "System Design", "Architecture, workflow, data-flow diagrams, UML, database, modules, user interface"],
             ["6", "Methodology and Software Implementation", "Data, features, model, fall rule, application, API, security, installation"],
             ["7", "System Testing", "Strategy, smoke test, model evaluation, security and edge cases, limits of the testing"],
             ["8", "Results and Output Screens", "Output screens, metrics, comparison with the base paper, failure analysis, objectives against outcomes"],
             ["9", "Conclusion", "Summary, findings, applications and known limitations"],
             ["10", "Future Scope", "Improvements, features, deployment and research directions"],
             ["", "References and Appendices", "IEEE references; A important code; B installation and user guide; C additional screens"]],
            "Organisation of the report", widths=[0.1, 0.3, 0.6], font=9.5)
    d.p("Tables and figures are numbered through the report. Every number is taken from the project's own artefacts, summarised in "
        "`docs/REPORT_FACTS.md`; where a quantity was not measured, the text says so.")
