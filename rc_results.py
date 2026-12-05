"""Chapter 8 content: output screens, measured results, comparison with the base paper, failure analysis, objectives (CareWatch).

Every figure is read from experiments/metrics.json and experiments/eval/metrics.json (through doc_common) or from docs/REPORT_FACTS.md.
Walking, picking-up and all falls are evaluated on seeded motion added to real extracted poses; no real recorded video was used,
and alert delivery to real Telegram / Gmail accounts was not measured. These gaps are stated wherever they matter.
"""
from __future__ import annotations

from doc_common import CHART_FILES, CHARTS, SHOTS, eval_metrics, train_metrics

TM = train_metrics()
EV = eval_metrics()
ACT = EV["activity"]
COND = ACT["conditions"]
FALL = EV["fall"]
LAT = EV["latency"]
CLASSES = ["walking", "standing", "sitting", "lying", "drinking", "picking_up"]
CNAME = {"walking": "Walking", "standing": "Standing", "sitting": "Sitting", "lying": "Lying", "drinking": "Drinking water",
         "picking_up": "Picking up objects"}
CONDS = [("normal", "Normal light"), ("dim_no_enhancement", "Dim, no enhancement"),
         ("dim_enhanced", "Dim + CareWatch enhancement"), ("occluded_legs", "Legs occluded")]


def pc(x, nd=1):
    return f"{100 * x:.{nd}f}%"


def chart(d, key, caption, width=5.0):
    """Insert a chart from docs/charts when the chart step has produced it (the file may not exist yet in a standalone test)."""
    path = CHARTS / CHART_FILES[key]
    if path.exists():
        d.figure(path, caption, width=width)


# (file, short title, caption text)
MAIN = [
    ("01_landing.png", "Landing page", "The public home page of CareWatch: the product name, a short description of privacy-first camera monitoring with activity recognition, fall detection and instant family alerts, the sign-in button and a three.js animated scene. The page was captured after its counters had finished animating, so no half-counted number is shown."),
    ("03_login.png", "Sign-in form", "The sign-in card with the e-mail and password fields. Every screen after this one needs a signed bearer token; a wrong password is rejected with HTTP 401 (checked in the smoke test)."),
    ("05_monitor_idle.png", "Live monitor, idle", "The Live monitor immediately after sign-in: the camera-source box, the privacy-mode label (skeleton only), the current-activity and fall-detection cards in their idle state, and the Record-a-training-clip panel. The green Start monitoring button starts the backend monitor thread."),
    ("06_monitor_standing.png", "Live monitor, person standing", "Monitoring the sample video at 14.7 frames per second. Only the 17-keypoint skeleton is drawn (privacy mode); the classifier reports Standing at 55 % confidence with Sitting 22 %, Lying 13 %, Walking 5 %, Drinking 5 % and Picking up 1 %. The Low-light enhancement badge is on because the frame brightness is 51.5, below the threshold of 80. Fall detection reads No fall detected."),
    ("07_fall_countdown.png", "Fall countdown dialog", "About three seconds after the person drops to the floor and stays still, the fall is confirmed and a full-screen Possible fall detected dialog opens with a 20-second countdown (19 s left in this capture) and the I'm OK button. Behind the dialog the activity card already reads Lying and the fall card reads Fall confirmed."),
    ("08_after_im_ok.png", "Live monitor after the video ended", "The Live monitor after the sample video source finished: status Stopped, the camera-source path of the sample file, the message that the video source finished and can be replayed, and a toast reporting Alert #16 as undelivered with a pointer to the Alerts screen. The first fall of the run had been cancelled with I'm OK through the API."),
    ("09_monitor_lying.png", "Live monitor, fall confirmed", "A person lying on the floor in the second run: the skeleton is drawn in red, the activity is Lying at 59 % confidence (Drinking 20 %, Sitting 16 %), the fall card reads Fall confirmed and Still for 7 s, the header shows the red Fall check badge, and the frame rate is 9 fps because other programs were using the processor. Brightness is 204.4, so low-light enhancement is off."),
    ("10_alerts.png", "Alerts history", "The Alerts screen lists every alert with its status, detection time, detected-to-sent time and delivery result. Alert #16 (a fall) took 20.2 s from detection to dispatch and shows Telegram 0/2 and Email 0/6 delivered, status Undelivered; #15 and #12 were cancelled with I'm OK; #17 is a test alert. The amber banner states that Telegram and e-mail are not configured, so alerts are detected and logged but not delivered."),
    ("12_contacts.png", "Contacts and settings", "Contacts and settings: three emergency contacts entered with placeholder data (a daughter, a son and a neighbour, with example.com addresses and sample Telegram chat IDs), and the settings card with room name, camera source, the privacy-mode switch, low-light mode, the confirmation window (3 s), the I'm OK countdown (20 s) and the inactivity warning (30 min)."),
    ("13_report.png", "Daily report", "The Daily report for 31 October 2026: the monitored time is 1 m 0 s because the sample video is a 20-second clip played three times, active time (walk, drink, pick up) is 4 s, there are no inactivity warnings, and the donut and breakdown show Lying 29 s (48 %), Standing 27 s (45 %) and Picking up 4 s (7 %). The orange tick on the timeline is the time of the run."),
    ("14_performance.png", "Model performance", "The Model performance screen: four tiles for the four test conditions (normal light 86.3 %, dim without enhancement 85.4 %, dim with enhancement 86.2 %, legs occluded 79.1 %, each over 1,500 windows) and a bar chart of recall for each activity under the four conditions."),
]
KEY_SINGLE = {"07_fall_countdown.png", "06_monitor_standing.png"}

EXTRA = [
    ("02_landing_features.png", "Landing page, features", "The scrolled landing page with the feature sections. The text describes the product; no number on it is claimed as a result."),
    ("04_login_filled.png", "Sign-in with the demo account", "The sign-in form filled with the demo caregiver account before it is submitted."),
    ("11_alerts_2.png", "Alerts history, lower rows", "The lower part of the alert list: older alerts from earlier runs (29 September 2026), cancelled with I'm OK or undelivered, each with the number of contacts reached out of those attempted."),
    ("13b_report_2.png", "Daily report, lower half", "The lower half of the Daily report with the per-activity breakdown table and the falls of the day."),
    ("15_performance_2.png", "Model performance, table and fall detection", "The per-activity accuracy and F1 table under the four conditions, the fall-detection tiles (sensitivity 65.4 %, 157 of 240 falls caught; specificity 92.3 %, 369 of 400 non-falls ignored) and the latency tiles (4.18 s impact to confirmed fall, 29.6 ms pose model per frame, impact to alert sent 24.18 s including the 20 s countdown). The alert-delivery tile shows a dash because delivery was never measured."),
    ("16_performance_3.png", "Model performance, scenarios and confusion matrix", "The remaining fall scenarios (alerts raised out of 80 sequences each), the live alert counters (11 fall alerts, 5 sent, 6 cancelled with I'm OK, mean confirmation 3.04 s) and the training confusion matrix of the 1,800 test windows."),
    ("17_contact_form.png", "Add-contact form", "The Add contact dialog: name, relation, e-mail, Telegram chat ID and the Receives alerts checkbox."),
]


SCREENS = MAIN + EXTRA  # every screenshot referenced by the documents (filename first), used by verify_docs.py


def _short(d, text):
    if getattr(d, "report", False):
        cut = text.find(". ", 150)
        return text[:cut + 1] if cut > 0 else text
    return text


def sec_screens(d, all_screens=False):
    d.h2("Output Screens")
    d.p("Every screen below is a real capture of CareWatch running on 31 October 2026 in Google Chrome at 1440 by 900 pixels. The data in them are real outputs of the running "
        "system: the sample video `demo_fall.mp4` (five seconds of a standing person followed by fifteen seconds on the floor, built from stills of the Fall Detection dataset) was played "
        "through the real pose model, classifier and fall detector; one fall was cancelled with I'm OK and one was left to expire, which created a real alert record. The three "
        "contacts are placeholders. Because the sample is short, the monitored time in the report is a minute, not a day.")
    pending = []

    def flush():
        for i in range(0, len(pending), 2):
            pair = pending[i:i + 2]
            d.figure_pair([(SHOTS / f, cap) for f, cap, _t in pair], width=3.15, max_h=1.95)
            for f, cap, text in pair:
                d.p(f"**{cap}.** {_short(d, text)}", size=10 if getattr(d, "report", False) else 10.5, line=1.1 if getattr(d, "report", False) else 1.25)
        pending.clear()

    for f, cap, text in MAIN:
        if f in KEY_SINGLE:
            flush()
            d.figure(SHOTS / f, cap, width=4.4)
            d.p(_short(d, text), size=10.5, line=1.3)
        else:
            pending.append((f, cap, text))
    flush()
    if all_screens:
        d.h3("Additional screens")
        extra_block(d)


def extra_block(d):
    """The screens not shown in Chapter 8 of the full report: three per row with captions only in report mode, pairs with a paragraph each otherwise."""
    if getattr(d, "report", False):
        for i in range(0, len(EXTRA), 3):
            trio = EXTRA[i:i + 3]
            d.figure_pair([(SHOTS / f, cap) for f, cap, _t in trio], width=2.1, max_h=1.5)
        return
    for i in range(0, len(EXTRA), 2):
        pair = EXTRA[i:i + 2]
        d.figure_pair([(SHOTS / f, cap) for f, cap, _t in pair], width=3.15, max_h=1.95)
        for f, cap, text in pair:
            d.p(f"**{cap}.** {text}", size=9.5, line=1.05)


# ------------------------------------------------------------------------------------------------ activity recognition results
def sec_engine_results(d):
    d.h2("Activity Recognition Results")
    d.p("The activity classifier is a RandomForest of 300 trees over 20-frame windows of YOLO11n-pose keypoints. It was trained on 9,000 windows (1,500 per class) and tested on 1,800 windows "
        "(300 per class) built only from images that were held out of training. Training took 30.7 seconds on the CPU. Two kinds of test were run: the training-time test of `ml/train.py` "
        "and the four-condition robustness test of `ml/eval.py`, which uses 1,500 fresh windows per condition.")
    d.p("**What the windows are.** The public datasets are still images. The windows of standing, sitting, lying and drinking are therefore real extracted poses with seeded sway added, and the "
        "windows of walking and picking up are generated by the seeded sequence builder (gait oscillation and translation; a forward bend with a hand to the floor) from real standing poses. "
        "No real video of anyone walking or picking something up was used. The high scores of those two classes measure how well the classifier separates generated motion patterns, "
        "not how well it recognises real walking.")
    d.h3("Overall test results")
    d.table([["Measure", "Value"],
             ["Training windows / test windows", f"{TM['train_windows']:,} / {TM['test_windows']:,}"],
             ["Test accuracy", pc(TM["test_accuracy"], 2)],
             ["Macro F1", pc(TM["macro_f1"], 2)],
             ["Windows from the in-app recorder (real clips)", str(TM["own_clip_train_windows"])],
             ["Base poses in training (standing / sitting / lying / drinking)", " / ".join(f"{TM['base_poses_train'][c]:,}" for c in ("standing", "sitting", "lying", "drinking"))],
             ["Base poses in test (standing / sitting / lying / drinking)", " / ".join(str(TM['base_poses_test'][c]) for c in ("standing", "sitting", "lying", "drinking"))]],
            "Training-time test of the activity classifier", widths=[0.62, 0.38], font=10)
    d.p("Only 11 standing poses reached the test split, so the standing result rests on very few distinct people and should be read with care.")
    d.h3("Per-class results")
    rows = [["Activity", "Precision", "Recall", "F1"]]
    for c in CLASSES:
        m = TM["per_class"][c]
        rows.append([CNAME[c], pc(m["precision"]), pc(m["recall"]), pc(m["f1-score"])])
    d.table(rows, "Per-class precision, recall and F1 on the 1,800 test windows", widths=[0.4, 0.2, 0.2, 0.2], font=10, align=["l", "c", "c", "c"])
    cm = TM["confusion_matrix"]
    names = ["Walking", "Standing", "Sitting", "Lying", "Drinking", "Picking up"]
    d.table([["True \\ predicted"] + names] + [[names[i]] + [str(v) for v in cm[i]] for i in range(6)],
            "Confusion matrix of the 1,800 test windows (rows are the true activity)", widths=[0.22] + [0.13] * 6, font=9.5, align=["l"] + ["c"] * 6)
    chart(d, "confusion", "Confusion matrix of the activity classifier (300 test windows per activity)", width=4.4)
    d.p("Walking (296 of 300) and picking up (300 of 300) are almost perfect, which is expected for generated motion patterns. The real difficulty is among the postures that come from still photographs: "
        "sitting is recognised in 207 of 300 windows and is confused with standing (32), drinking (30) and lying (27); drinking is mistaken for sitting 29 times and for lying 17 times. "
        "These confusions are plausible: a seated person drinking and a seated person at rest differ only in the position of one wrist, and a person lying on a sofa can resemble a person sitting back.")
    d.h3("Robustness: low light and occlusion")
    d.p("The four conditions of `ml/eval.py` test the claims of the objectives on low light and partial occlusion. In the dim conditions the test images are darkened (exposure 0.18-0.35, "
        "gamma 1.5-2.2, sensor noise); in the enhanced condition CareWatch's blur, gamma 0.5 and CLAHE [12] step is applied before pose estimation; in the occluded condition the legs are hidden.")
    rows = [["Condition", "Windows", "Accuracy", "Macro F1"]]
    for k, label in CONDS:
        c = COND[k]
        rows.append([label, f"{c['windows']:,}", pc(c["accuracy"], 2), pc(c["macro_f1"], 2)])
    d.table(rows, "Activity recognition under the four test conditions", widths=[0.4, 0.2, 0.2, 0.2], font=10, align=["l", "c", "c", "c"])
    chart(d, "conditions", "Accuracy and macro F1 of the activity classifier under the four conditions", width=4.8)
    rows = [["Activity"] + [f"{lab}" for _k, lab in CONDS]]
    for c in CLASSES:
        rows.append([CNAME[c]] + [f"{100 * COND[k]['per_class'][c]['accuracy']:.1f} / {100 * COND[k]['per_class'][c]['f1']:.1f}" for k, _l in CONDS])
    d.table(rows, "Per-activity accuracy (recall) / F1 in per cent under the four conditions", widths=[0.24, 0.19, 0.19, 0.19, 0.19], font=9.5, align=["l", "c", "c", "c", "c"])
    chart(d, "per_class", "Per-activity F1 under the four conditions", width=4.8)
    d.p("Darkening alone cost 0.9 percentage points of accuracy (86.27 % to 85.40 %), and the enhancement step recovered it (86.20 %), which is within noise of the normal-light result. "
        "Hiding the legs is the harder condition: accuracy falls by 7.1 points to 79.13 %, standing recall drops from 90.4 % to 62.0 % and sitting recall from 71.2 % to 57.6 %, because both depend on the "
        "leg keypoints. Lying, drinking and walking hardly change since they are decided by the torso, arms and motion.")
    d.h3("Does the pose model find the person?")
    pdr = ACT["person_detection_rate"]
    d.table([["Image condition", "Person found by YOLO11n-pose"],
             ["Normal", pc(pdr["normal"], 2)], ["Darkened", pc(pdr["dark"], 2)], ["Darkened and enhanced", pc(pdr["dark_enh"], 2)]],
            "Person-detection rate of the pose model on held-out images", widths=[0.5, 0.5], font=10, align=["l", "c"])
    chart(d, "person_detection", "Share of held-out images in which the person is found, by lighting condition", width=4.2)
    d.p("This is an honest trade-off. On heavily darkened stills the enhancement step loses detections (92.02 % found without it, 88.38 % with it), but the people it does find are classified better "
        "(85.40 % to 86.20 %). The runtime version (blur first, then gamma and CLAHE with a lower clip) was chosen by measurement on 159 held-out darkened images: the person was found in 96 % of frames with it, "
        "94 % with no enhancement and 89 % with the first version, which amplified sensor noise. The enhancement is applied only when the mean brightness is below 80, so well-lit rooms are not affected.")


# ------------------------------------------------------------------------------------------------ fall detection, latency, system tests
def sec_product_results(d):
    d.h2("Fall Detection, Latency and System Results")
    d.h3("Fall detection on 640 simulated sequences")
    d.p("The real `FallDetector` was run on 640 simulated 10-frames-per-second sequences built from real poses: 240 falls (three types, 80 each) and 400 non-falls (five types, 80 each). "
        "The classifier's smoothed lying probability is fed in as in the live system. The fallen poses come from the CCTV and Fall Detection datasets; the starting poses are clean upright skeletons.")
    names = {"fall_fast": "Fast fall (0.3-0.6 s)", "fall_slow_collapse": "Slow collapse (0.8-1.4 s)", "fall_legs_occluded": "Fall, legs hidden afterwards",
             "sit_down": "Sit down", "sit_then_lie_down": "Sit, then lie back on a sofa", "pick_up_object": "Pick up an object", "walking": "Walk", "standing": "Stand"}
    rows = [["Scenario", "Type", "Sequences", "Alerts raised", "Correct"]]
    for k, v in FALL["by_scenario"].items():
        ok = v["alerts"] if v["is_fall"] else v["n"] - v["alerts"]
        rows.append([names[k], "Fall" if v["is_fall"] else "Not a fall", str(v["n"]), str(v["alerts"]), f"{ok} / {v['n']}"])
    d.table(rows, "Fall-detection result by scenario", widths=[0.34, 0.14, 0.16, 0.18, 0.18], font=9.5, align=["l", "l", "c", "c", "c"])
    chart(d, "fall_scenarios", "Alerts raised per scenario out of 80 sequences each", width=4.8)
    d.table([["Measure", "Value"],
             ["True positives / false negatives", f"{FALL['tp']} / {FALL['fn']}"],
             ["True negatives / false positives", f"{FALL['tn']} / {FALL['fp']}"],
             ["Sensitivity (falls caught)", f"{pc(FALL['sensitivity'], 2)} ({FALL['tp']} of {FALL['positives']})"],
             ["Specificity (non-falls ignored)", f"{pc(FALL['specificity'], 2)} ({FALL['tn']} of {FALL['negatives']})"],
             ["Missed falls", f"{FALL['fn']} of {FALL['positives']} ({100 * FALL['fn'] / FALL['positives']:.1f}%)"]],
            "Fall-detection summary", widths=[0.5, 0.5], font=10)
    d.p("Sensitivity is 65.42 % and specificity 92.25 %. These are properties of simulated sequences, not of recorded falls, and are not clinical figures. The detector is tuned toward fewer false "
        "alarms, and the I'm OK button exists for the remaining ones, but a third of the simulated falls were missed, which is a real weakness for a safety function.")
    d.h3("Latency and speed")
    dl = FALL["detection_latency_s"]
    d.table([["Step", "Measured value"],
             ["Pose model (YOLO11n-pose, 480 px, CPU)", f"{LAT['pose_ms_per_frame']} ms per frame"],
             ["Activity classifier", f"{LAT['classifier_ms_per_window']} ms per window"],
             ["Pipeline speed (pose + classifier)", f"{LAT['pipeline_fps']} frames per second (7-15 fps live alongside other programs)"],
             ["Impact to confirmed fall (simulated falls caught)", f"mean {dl['mean']} s, median {dl['median']} s, 95th percentile {dl['p95']} s, maximum {dl['max']} s"],
             ["'I'm OK' countdown", f"{LAT['countdown_s']} s (configurable 5-300 s)"],
             ["Alert delivery (Telegram + e-mail)", "not measured - keys not configured"],
             ["Impact to alert sent, excluding delivery", f"about {LAT['end_to_end_s']} s (4.18 s mean confirmation + 20 s countdown)"]],
            "Speed and latency measurements (Intel Core i5-12500, 15.7 GB, no GPU)", widths=[0.46, 0.54], font=9.5)
    chart(d, "latency_budget", "Impact-to-alert time budget: confirmation, countdown and (unmeasured) delivery", width=4.6)
    chart(d, "fall_latency", "Impact-to-confirmation latency of the simulated falls that were caught", width=4.2)
    d.p("The confirmation time has a median of exactly one confirmation window (3.0 s); the tail (95th percentile 9.0 s) comes from people who keep moving on the floor, who are confirmed only after the "
        "time limit of three windows. In the live demo with the sample video at 15 frames per second the first fall was confirmed 3,149 ms after impact. The 20-second countdown dominates the total on purpose: it is the "
        "time given to a person who is fine to cancel. **The delivery time of a real Telegram message or e-mail has not been measured**, because no bot token or SMTP password was configured. The 24.18 s figure "
        "therefore excludes delivery.")
    d.h3("End-to-end system test")
    d.p("`scripts/smoke_test.py` drives the running API and the real pipeline with the sample video. All 22 checks passed on the second attempt (the first attempt stopped at the check "
        "\"monitor running at 0 fps\" because the pose model was still loading when the check ran after 2.5 s; no code was changed between the two attempts).")
    d.table([["Area", "Checks that passed"],
             ["Service and security", "backend health; registration returns a token; wrong password rejected (401); demo login works; invalid setting rejected (400)"],
             ["Contacts and settings", "contact created; settings saved"],
             ["Monitoring (run 1)", "monitor running at 15.0 fps; 17 keypoints streamed; privacy mode: no image in the state and the frame endpoint refuses (404); upright activity recognised before the fall; fall confirmed; I'm OK cancels the alert; impact-to-confirmation 3,149 ms"],
             ["Monitoring (run 2)", "second fall confirmed; lying recognised; alert dispatched after the countdown (status undelivered); snapshot saved and downloadable as image/jpeg; e-mail channel attempted; detected-to-sent 5,199 ms with a 5 s countdown"],
             ["Reports and metrics", "test alert processed; daily report totals standing 15.0 s, lying 7.2 s, picking up 2.7 s; falls listed; training metrics available; cleanup"]],
            "Smoke-test results (22 checks, all passed)", widths=[0.22, 0.78], font=9.5)
    d.p("The smoke test proves that the whole chain works up to the point of delivery. Every dispatched alert in the run has the status undelivered, and the stored reason is that the Telegram bot token or the Gmail "
        "SMTP credentials are not configured, so the delivery code itself is untested against the real services. There is no unit-test suite in the repository.")


# ------------------------------------------------------------------------------------------------ comparison, samples, failure
def sec_comparison(d):
    d.h2("Comparison with the Base Paper")
    d.p("The base paper [1] proposes WiViHAR, a deep-learning method that fuses WiFi signals with vision for human activity recognition. CareWatch is a different kind of system, and a "
        "numerical comparison would be misleading. WiViHAR's reported results were not reproduced by this project and are **not quoted here**: its datasets, its sensing modalities and its task "
        "(activity recognition alone, evaluated offline) differ from CareWatch's. The table compares the two designs, not their scores.")
    d.table([["Aspect", "Base paper (WiViHAR) [1]", "CareWatch (this project)"],
             ["Sensing", "WiFi signals and camera video, fused", "Camera only (webcam, phone IP camera or video file)"],
             ["Model", "Dedicated deep networks with multimodal fusion", "Pretrained YOLO11n-pose keypoints + RandomForest over 20-frame windows + rule-based fall detector"],
             ["Task", "Activity recognition", "Activity recognition + fall detection + emergency alerting + daily report"],
             ["Low light / occlusion", "Fusion is the robustness mechanism", "Gamma + CLAHE enhancement and darkened/occluded training poses; measured cost of 0.9 and 7.1 points"],
             ["Privacy", "Not the focus of the paper", "Skeleton-only view by default; frames never stored; only an alert snapshot is saved"],
             ["Hardware", "WiFi sensing hardware and a camera", "Ordinary CPU (about 24 fps pipeline); no GPU, no extra radio hardware"],
             ["Emergency response", "None", "I'm OK countdown, then Telegram photo and e-mail (delivery implemented, not verified against live services)"],
             ["Evaluation data", "The paper's own multimodal data", "About 3,100 source images; walking, picking up and falls from seeded motion on real poses; no real video"]],
            "Design comparison with the base paper", widths=[0.18, 0.37, 0.45], font=9.5)
    d.p("What CareWatch adopts from the base paper is the goal of robust vision-based recognition under lighting change and occlusion; it does not adopt WiFi fusion or the deep fusion networks. "
        "Where the base paper is likely stronger is recognition accuracy from richer data and models; where CareWatch adds something is the closed loop from recognition to a human response.")


def sec_samples(d):
    d.h2("Sample Inputs and Outputs")
    d.p("**Sample 1: the live state.** The browser polls `GET /api/monitor/state` about every second. During the sample video the response contains the 17 keypoints, the label and the probabilities. "
        "A response taken while the person was standing looked like this (values from the capture in the Output Screens):")
    d.code('{ "running": true, "fps": 14.7, "low_light": true, "brightness": 51.5,\n'
           '  "activity": "standing", "probs": {"standing": 0.55, "sitting": 0.22, "lying": 0.13,\n'
           '                                    "walking": 0.05, "drinking": 0.05, "picking_up": 0.01},\n'
           '  "keypoints": [[x, y, visibility] x 17], "fall": {"state": "normal"}, "alert": null }',
           "Live state while the person stands (abridged)")
    d.p("**Sample 2: an alert record.** The second run of the smoke test left the countdown to expire (5 s configured for the test). The stored alert had these properties:")
    d.code('{ "kind": "fall", "status": "undelivered", "has_snapshot": true,\n'
           '  "detected_to_sent_ms": 5199.3,\n'
           '  "channels": { "telegram": [],\n'
           '                "email": [{"to": "Smoke Contact", "ok": false, "ms": 0,\n'
           '                           "error": "Gmail SMTP not configured"}] } }',
           "Alert after an expired countdown (smoke test)")
    d.p("The first run of the same test cancelled its alert with `POST /api/alerts/{id}/ok`; the alert became `cancelled` with an impact-to-confirmation latency of 3,149 ms.")
    d.p("**Sample 3: a daily report.** `GET /api/reports/daily` after the smoke test returned time per activity of standing 15.0 s, lying 7.2 s and picking up 2.7 s, a timeline of the segments, no inactivity warnings "
        "and the list of the day's falls. After the screenshot session the same day showed 1 minute of monitoring: lying 29 s (48 %), standing 27 s (45 %) and picking up 4 s (7 %).")
    d.table([["Input", "System output"],
             ["Sample video, first 5 s (person standing)", "Standing (55 % confidence in the capture); no fall; timeline segment starts after the label has held for 1 s"],
             ["Sample video, drop to the floor", "possible_fall at impact; Fall confirmed after about 3.1 s of stillness; countdown dialog with 19-20 s"],
             ["Press I'm OK", "Alert status cancelled; no message sent; resolved_at stored"],
             ["Countdown expires", "Alert dispatched to every active contact; per-contact result and time stored; snapshot attached"],
             ["Privacy mode on, request for a video frame", "HTTP 404: the video is not shown"],
             ["Wrong password", "HTTP 401"]],
            "Typical inputs and the outputs observed", widths=[0.4, 0.6], font=9.5)


def sec_success_failure(d):
    d.h2("Success and Failure Analysis")
    d.h3("Where the system works")
    d.bullets([
        "**Gross postures and motion.** Walking (97.2 % F1), picking up (99.7 %), standing (87.3 %) and lying (84.2 %) are recognised reliably enough for a daily timeline; walking and picking up are generated motion patterns, as stated above.",
        "**Low light.** With the enhancement step the dim-light accuracy (86.2 %) matches normal light (86.3 %), even though the person is found less often on very dark stills.",
        "**False alarms from everyday movement.** Walking, standing and picking up an object produced 0, 0 and 1 alerts in 80 sequences each, and specificity overall is 92.25 %.",
        "**The end-to-end chain.** From a video source to pose, activity, fall confirmation, countdown, cancellation or dispatch, snapshot and report, all 22 smoke-test checks pass.",
        "**Privacy.** In privacy mode the state contains no image and the frame endpoint refuses, as the smoke test verified.",
    ])
    d.h3("Where it fails")
    d.table([["Failure", "Evidence", "Likely cause"],
             ["Sitting is the weakest activity", "Recall 69.0 %, F1 71.3 %; confused with standing (32), drinking (30), lying (27)", "Seated poses overlap with other postures; sitting photos are often cropped; only 11 standing test poses"],
             ["A third of falls are missed", "83 of 240 simulated falls (34.6 %) raise no alert; fast fall 54/80, slow collapse 57/80", "The 0.35 body-height drop and the stillness rule reject falls in which the person keeps moving or the pose model loses the person"],
             ["Falls with the legs hidden", "46 of 80 caught (57.5 %)", "Without leg keypoints the drop and the torso angle are less reliable"],
             ["Lying back on a sofa", "20 of 80 non-falls raised an alert (60/80 correct)", "A quick change to a horizontal posture looks like a fall; the I'm OK button absorbs these"],
             ["Sitting down quickly", "10 of 80 raised an alert", "A fast drop of the body centre"],
             ["Occluded legs for activity", "Accuracy 79.1 %; standing recall 62.0 %", "Standing and sitting depend on the leg keypoints"],
             ["Very dark frames", "Person found in 88.4 % of enhanced dark images vs 99.2 % in normal light", "Pose model loses people when noise is amplified"],
             ["Alerts not delivered", "Every dispatched alert is undelivered in this build", "Telegram token and Gmail credentials are not configured; delivery is untested"]],
            "Failure cases and their causes", widths=[0.24, 0.38, 0.38], font=9.5)
    d.p("The false-alarm and missed-fall figures pull in opposite directions: a lower drop threshold would catch more falls and raise more alarms on sitting down. The thresholds were not tuned on real falls, "
        "so the right balance for a real home is unknown.")


def sec_results_limits(d):
    d.h2("Limitations of the Results")
    d.bullets([
        "**No real video.** Walking, picking up and every fall sequence are generated by adding seeded motion to real poses extracted from still images. Sensitivity and specificity are therefore not clinical figures.",
        "**Small, imbalanced source data.** About 3,100 source images produced 8,817 poses (standing only 313, of which 11 in the test split). The abstract's larger, more diverse dataset was not achieved.",
        "**Single run.** The results come from one training run and one evaluation with a fixed seed; no multi-seed variation was measured, so the reported numbers carry an unknown spread.",
        "**No recorded clips.** The in-app recorder was not used for any training window (0 own-clip windows).",
        "**Delivery not measured.** No Telegram or e-mail message was actually delivered, so delivery success and delivery time are unknown.",
        "**One person, one camera.** The largest person in view is tracked; multi-person rooms and multiple cameras were not tested; night/infra-red video was not tested.",
        "**Hardware.** All timings are from one machine (Intel Core i5-12500, 15.7 GB, no GPU) and vary with other programs running; the live demo ran at 9-15 fps.",
        "**No user study.** No caregiver or older adult used the system.",
    ])


def sec_objectives(d):
    d.h2("Objectives Versus Outcomes")
    d.table([["No.", "Objective", "Outcome", "Status"],
             ["O1", "Recognise daily activities from video using deep learning", "Six activities recognised from YOLO11n-pose keypoints with a RandomForest: 86.89 % accuracy, 86.75 % macro F1 on held-out windows. The deep-learning part is the pretrained pose network; the classifier is not a deep network", "Achieved with caveats"],
             ["O2", "Improve robustness in low light and partial occlusion", "Dim light: 86.20 % with enhancement vs 85.40 % without; occluded legs: 79.13 %, a 7.1-point loss that was reduced by occlusion-aware training but not removed", "Partly achieved"],
             ["O3", "Detect accidental falls in real time", "Pipeline about 24 fps; confirmation mean 4.18 s; sensitivity 65.42 % and specificity 92.25 % on simulated sequences; confirmed on the demo video", "Partly achieved"],
             ["O4", "Send automatic emergency alerts to caregivers and family", "On-screen countdown, Telegram photo and Gmail e-mail implemented and exercised end to end; every dispatch ended as undelivered because credentials are not configured; no SMS or alarm", "Implemented, delivery not verified"],
             ["O5", "Provide continuous monitoring for elderly care and smart homes", "Background monitor thread keeps running with the browser closed and resumes after a restart; daily report and inactivity warning; tested only for short runs", "Achieved for the prototype"],
             ["O6", "Evaluate recognition accuracy and alert latency", "Accuracy, F1, robustness, fall sensitivity/specificity and confirmation latency measured; alert delivery latency not measured, only estimated at 24.18 s excluding delivery", "Partly achieved"]],
            "Objectives measured against outcomes", widths=[0.06, 0.26, 0.5, 0.18], font=9)
    d.p("In summary, the system meets its functional objectives as a working prototype, and its measured accuracy is useful for a daily activity timeline. It does not yet meet the standard "
        "a safety device needs: falls are missed, the evidence comes from simulated motion, and real alert delivery has not been verified.")
