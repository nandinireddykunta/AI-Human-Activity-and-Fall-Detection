"""Build 16.Final_PPT.pptx from D:\\abstracts\\Templates\\Final_PPT.pptx (28 slides) for CareWatch.

    python scripts/build_final.py
Every number comes from docs/REPORT_FACTS.md and experiments/**/metrics.json.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from deckkit import fill, put_picture, set_notes, set_paras, set_table, shape, table_size  # noqa: E402
from doc_common import BATCH, CHARTS, CHART_FILES, DIAG, GUIDE, GUIDE_DESIG, PRODUCT, REFERENCES, SHOTS, STUDENTS, TITLE, YEAR, eval_metrics, train_metrics  # noqa: E402
from pptx import Presentation  # noqa: E402
from pptx.dml.color import RGBColor  # noqa: E402
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN  # noqa: E402
from pptx.util import Emu  # noqa: E402

SRC = r"D:\abstracts\Templates\Final_PPT.pptx"
OUT = BATCH / "16.Final_PPT.pptx"
FOOT = "Dept. of CSE  |  Batch B8  |  Final Review"

TM = train_metrics()
EM = eval_metrics()
COND = EM["activity"]["conditions"]
FALL = EM["fall"]
C = CHART_FILES


def px(v):
    return Emu(int(v * 9525))


def table(s, rows, widths, max_pt=16, h=430, w=1180):
    sz = table_size(rows, w, h, widths, max_pt, 8)
    tshape = [sh for sh in s.shapes if sh.has_table][0]
    set_table(tshape, rows, sz, widths=widths, header_size=sz)


def two_pics(s, left, right, cap_l, cap_r, ids_remove=(7, 9), cap_ids=(8, 10), box_h=352, top=182, cap_top=546):
    put_picture(s, left, (43, top, 576, box_h), remove_ids=(ids_remove[0],), name=cap_l)
    put_picture(s, right, (657, top, 576, box_h), remove_ids=(ids_remove[1],), name=cap_r)
    set_paras(shape(s, cap_ids[0]), cap_l, 13)
    set_paras(shape(s, cap_ids[1]), cap_r, 13)
    for cid in cap_ids:
        c = shape(s, cid)
        c.top = px(cap_top)
        c.height = px(100)


def diagram_with_panel(s, img, points, pic_box, panel_box, size=16):
    """Large diagram on the left, key points (the template's caption shape, moved and left-aligned) on the right."""
    put_picture(s, img, pic_box, remove_ids=(7,), name=Path(img).stem)
    cap = shape(s, 8)
    cap.left, cap.top, cap.width, cap.height = (px(v) for v in panel_box)
    fill(s, 8, ["\u2022  " + p for p in points], size, min_pt=11, gap_pt=6)
    for p in cap.text_frame.paragraphs:
        p.alignment = PP_ALIGN.LEFT
        for r in p.runs:
            r.font.italic = False
            r.font.color.rgb = RGBColor(0x26, 0x26, 0x26)
    cap.text_frame.vertical_anchor = MSO_ANCHOR.TOP


def build():
    prs = Presentation(SRC)
    S = list(prs.slides)
    cp = prs.core_properties
    cp.title, cp.subject, cp.author = f"{PRODUCT}: Final Review", TITLE, "Batch B8"
    cp.keywords = "activity recognition, fall detection, pose estimation, emergency alert, elderly care"
    cp.category = cp.comments = cp.content_status = ""
    cp.last_modified_by = "Batch B8"
    for s in S[1:]:
        for sh in s.shapes:
            if sh.has_text_frame and sh.text_frame.text.startswith("Dept. of CSE"):
                set_paras(sh, FOOT)

    # 1 title
    s = S[0]
    set_paras(shape(s, 4), TITLE)
    set_paras(shape(s, 5), "Final Review")
    set_paras(shape(s, 6), "Team Details : Batch B8")
    set_paras(shape(s, 7), [f"{rn}   {n}" for n, rn in STUDENTS], 16)
    set_paras(shape(s, 8), ["Under the Esteemed Guidance of", GUIDE, f"{GUIDE_DESIG}, Department of CSE (Data Science)"])
    set_paras(shape(s, 9), f"DEPARTMENT OF COMPUTER SCIENCE AND ENGINEERING (DATA SCIENCE)  \u00b7  Academic Year {YEAR}", 12)
    set_notes(s, "Final review of CareWatch: a camera-based system that recognises daily activities, detects falls in real time and alerts caregivers.")

    # 2 contents
    s = S[1]
    fill(s, 7, ["Abstract", "Base Paper & Literature Survey", "Research Gap & Problem Statement", "Objectives", "Proposed System & Architecture", "Methodology & Model",
                "Design & Implementation", "Results, Parameter Analysis, Testing & Comparison", "Output Screens", "Conclusion & Future Scope", "References"], 20, bullet=True)

    # 3 abstract
    s = S[2]
    fill(s, 7, ["Human activity recognition supports elderly care, healthcare and smart homes, but existing systems use small controlled datasets, lose accuracy in low light and with occlusion, and do not respond to falls.",
                "CareWatch is a working web application (React + FastAPI + SQLite): YOLO11n-pose keypoints feed a RandomForest that recognises six activities, and a rule-based detector confirms falls and starts an 'I'm OK' countdown before Telegram and email alerts.",
                "Measured: activity test accuracy 86.89 % (macro-F1 86.75 %) on 1,800 held-out windows; 86.27 % normal, 85.40 % dim, 86.20 % dim with enhancement, 79.13 % with legs hidden. On 640 simulated fall sequences: sensitivity 65.4 %, specificity 92.3 %.",
                "Honest limits: walking, picking up and falls are simulated from real poses (no real video); no alert has been delivered yet (Telegram and Gmail not configured); testing is a 27-check smoke test, not a unit-test suite.",
                "Keywords: activity recognition, fall detection, pose estimation, emergency alert, elderly care."], 17, bullet=True)
    set_notes(s, "Abstract: problem, approach, headline measurements and honest limits. The deep-learning part is the pretrained pose network; the activity classifier is a RandomForest over pose keypoints.")

    # 4 base paper
    s = S[3]
    fill(s, 7, [REFERENCES[0],
                "Task: human activity recognition that stays robust under lighting changes and occlusion.",
                "Method (from the batch description): dedicated deep networks with attention, fusing WiFi signals and vision in a multimodal model.",
                "What we adopt: robust vision-based recognition in low light and with partial occlusion as the goal.",
                "What differs: CareWatch is vision-only, CPU-only and pose-based, and adds real-time fall detection and an emergency alert path with an 'I'm OK' countdown.",
                "The paper's own accuracy figures were not extracted by this project and are not quoted; no numeric comparison is made."], 16, bullet=True)
    set_notes(s, "The base paper is WiViHAR (IEEE THMS, 2026). The batch documents describe its aim and method; we make no claim about its numbers.")

    # 5 literature survey
    s = S[4]
    rows = [["Author / Year", "Methodology", "Dataset", "Key Results", "Limitations"],
            ["WiViHAR, 2026 (base) [1]", "WiFi + vision multimodal fusion with attention", "Not extracted", "Not quoted", "Needs WiFi sensing hardware; no fall alert in the batch description"],
            ["Systematic review, 2024 [2]", "Deep learning for vision HAR and fall detection of the elderly", "Literature review", "Survey, no single figure", "Review only"],
            ["Review of deep HAR, 2025 [3]", "Deep-learning-based HAR methods", "Literature review", "Survey, no single figure", "Review only"],
            ["Vision HAR, 2024 [4]", "Vision-based HAR with deep learning", "Not retrieved", "Not retrieved", "Listed only; nothing quoted"],
            ["Hybrid model, 2023 [5]", "Hybrid deep model for HAR and fall detection", "Not retrieved", "Not retrieved", "Listed only; nothing quoted"],
            ["Fall surveys [14], [15], [16]", "Wearable, ambient and vision fall detection principles", "Surveys", "Foundations", "Not a single system"]]
    table(s, rows, [0.17, 0.25, 0.15, 0.17, 0.26], 17, 460)
    set_notes(s, "[1] to [5] come from the batch literature survey; authors, data and results could not be retrieved independently, so none is claimed. [14] to [16] are established surveys summarised in general terms.")

    # 6 research gap
    s = S[5]
    rows = [["Author / Paper", "Research Gap"],
            ["Base paper [1]", "Focuses on recognition accuracy under lighting changes and occlusion; the batch description mentions no fall detection or emergency alerting"],
            ["Reviews [2], [3]", "Survey recognition and fall detection as research topics; recognition and fall detection are largely treated separately"],
            ["Vision and hybrid models [4], [5]", "Could not be retrieved, so no claim is made about their content"],
            ["Wearables and panic buttons", "Must be worn, charged and pressed; there is no automatic emergency alert"],
            ["All reviewed work", "HAR focuses on recognition accuracy; fall detection and emergency response are rarely integrated into one real-time system. CareWatch prototypes it, without yet proving it on real falls"]]
    table(s, rows, [0.27, 0.73], 18, 440)
    set_notes(s, "The gap follows the batch literature survey. The prototype addresses the integration gap, not the evidence gap.")

    # 7 problem statement
    s = S[6]
    fill(s, 7, ["HAR systems trained on small, controlled datasets fail in real homes.",
                "Accuracy drops in low light and with occlusion.",
                "Falls go unnoticed when elderly people live alone.",
                "Existing systems do not send emergency alerts automatically.",
                "Need: a robust monitoring system that recognises activities, detects falls and alerts caregivers immediately."], 20, bullet=True)

    # 8 objectives
    s = S[7]
    fill(s, 7, ["Recognise daily activities from video - met: six activities, 86.89 % held-out accuracy; walking and picking up are synthetic motion.",
                "Robust in low light and occlusion - partly met: dim 85.40-86.20 %; legs hidden costs 7 points (79.13 %).",
                "Detect falls in real time - partly met: 65.4 % sensitivity, 92.3 % specificity on simulated sequences; mean 4.18 s to confirm.",
                "Automatic emergency alerts - implemented, not verified: Telegram and Gmail code is written; 0 messages delivered.",
                "Continuous monitoring - met: background thread, resumes after restart, daily report, inactivity warnings.",
                "Evaluate accuracy and alert latency - partly met: accuracy and detection latency measured; delivery time not measured."], 18, bullet=True)

    # 9 proposed system
    s = S[8]
    fill(s, 7, ["See - a webcam, phone camera or video file; only the newest frame is kept and nothing is stored.",
                "Understand - YOLO11n-pose gives 17 keypoints; 123 window features go to a RandomForest for six activities.",
                "Detect - a rapid drop plus stillness is confirmed over a 3 s window; standing up cancels.",
                "Ask - a full-screen 'I'm OK' countdown of 20 s gives the person a chance to cancel a false alarm.",
                "Alert - Telegram photo and Gmail to every active contact, with per-contact delivery results logged.",
                "Adapt - gamma and CLAHE enhancement in dim light; training on darkened and leg-occluded poses.",
                "Protect - privacy mode shows only the skeleton; bcrypt passwords, signed tokens; a snapshot is saved only with an alert."], 18, bullet=False)

    # 10 architecture
    s = S[9]
    diagram_with_panel(s, DIAG / "01_system_architecture.png",
                       ["Camera grabber thread, low-light check, YOLO11n-pose on CPU (29.6 ms per frame)",
                        "Activity classifier and fall detector run in a backend monitor thread",
                        "AlertWatchdog polls every 0.25 s and dispatches expired countdowns",
                        "FastAPI (port 8208), SQLAlchemy with 6 SQLite tables",
                        "React + Vite app (port 5208) polls the skeleton state"],
                       (43, 178, 640, 494), (700, 200, 540, 440), 17)

    # 11 methodology
    s = S[10]
    put_picture(s, DIAG / "02_high_level_workflow.png", (57, 178, 1161, 424), remove_ids=(7,), name="High-level workflow")
    set_paras(shape(s, 8), "End-to-end workflow: frame, enhance if dim, pose keypoints, 20-frame window, activity and fall decision, countdown, alert, report", 14)

    # 12 dataset, features, model
    s = S[11]
    set_paras(shape(s, 4), "Data, Features & Model")
    fill(s, 7, ["Data: CCTV Fall & Lying Down (111 images), Fall Detection (485), Human Action Recognition (2,520); 8,817 poses extracted (lying 3,231, sitting 2,817, drinking 2,456, standing 313).",
                "Walking, picking up and falls have no real video: seeded motion is added to real poses. No own clips recorded yet.",
                "Features: 57 per frame (34 normalised coordinates, 17 visibilities, torso angle, box aspect, wrist-to-head, knee angle, hip and wrist heights); 20-frame window: mean and std plus 9 motion values = 123.",
                "Model: RandomForest, 300 trees, balanced classes; 9,000 train and 1,800 test windows (300 per class), trained in 30.7 s.",
                "Fall rule: drop over 0.35 body-heights in 1.2 s, then down at least 60 % and still over a 3 s window; 20 s countdown.",
                "Splits: Fall Detection own train/val; others 75/25 per image, seed 42; test windows come only from held-out images."], 15.5, bullet=True)
    set_notes(s, "Only 11 standing poses are in the test split, so the standing figures are fragile.")

    # 13 decision workflow
    s = S[12]
    diagram_with_panel(s, DIAG / "10_algorithm_flowchart.png",
                       ["Impact: posture turns down and the centre drops over 0.35 body-heights within 1.2 s (or tips from upright to horizontal)",
                        "Confirmation: down at least 60 % of a 3 s window and still; standing up for 1 s cancels",
                        "Countdown 20 s, then Telegram and Gmail to every active contact"],
                       (43, 178, 560, 494), (630, 210, 610, 420), 17)

    # 14 user-system interaction
    s = S[13]
    set_paras(shape(s, 4), "User\u2013System Interaction")
    diagram_with_panel(s, DIAG / "09_sequence_diagram.png",
                       ["The caregiver logs in and starts monitoring; the backend thread grabs frames and streams keypoints",
                        "A confirmed fall creates a pending alert and the browser shows the 'I'm OK' dialog",
                        "'I'm OK' cancels the alert; otherwise the watchdog dispatches it and logs per-contact results"],
                       (43, 178, 560, 494), (630, 210, 610, 420), 17)

    # 15 database
    s = S[14]
    diagram_with_panel(s, DIAG / "06_er_diagram.png",
                       ["6 SQLite tables created by SQLAlchemy",
                        "users, contacts, settings, activity_segments, alerts, warnings",
                        "alerts keep detection latency, dispatch time, snapshot name and per-channel results as JSON",
                        "warnings.user_id is the only foreign key"],
                       (43, 178, 560, 494), (630, 210, 610, 420), 17)

    # 16 implementation highlights
    s = S[15]
    rows = [["Module", "Implementation"],
            ["Pose and features", "Ultralytics YOLO11n-pose at 480 px; largest person tracked; keypoints centred on the torso and scaled by body size"],
            ["Activity", "scikit-learn RandomForest on 123 window features; exponentially smoothed output; a label must hold 1 s to start a timeline segment"],
            ["Fall detector", "state machine normal, possible fall, confirmed; keeps the last posture if the person is hidden after impact"],
            ["Alerts", "countdown stored as a deadline; watchdog thread dispatches; Telegram sendPhoto and Gmail SMTP with the snapshot attached"],
            ["Privacy and low light", "skeleton-only view by default; frames never written to disk; blur, gamma and CLAHE when mean grey is below 80"],
            ["API and UI", "FastAPI with JWT and bcrypt; React pages: monitor, alerts, contacts, report, performance; 27-check smoke test"]]
    table(s, rows, [0.18, 0.82], 18, 440)

    # 17 results
    s = S[16]
    set_paras(shape(s, 4), "Results \u2013 Measured Performance")
    rows = [["Measure", "Result", "Note"],
            ["Activity accuracy (held-out)", "86.89 %, macro-F1 86.75 %", "1,800 windows, 300 per class"],
            ["Normal / dim / dim + enhancement", "86.27 / 85.40 / 86.20 %", "1,500 windows each"],
            ["Legs occluded", "79.13 %", "standing recall 90.4 to 62.0 %"],
            ["Simulated falls", "sensitivity 65.4 %, specificity 92.3 %", "157 / 240 caught; 369 / 400 ignored"],
            ["Impact to confirmed fall", "mean 4.18 s, median 3.0 s", "95th percentile 9.0 s"],
            ["Pose + classifier speed", "29.6 ms + 12.4 ms", "pipeline 23.8 fps on an i5-12500"],
            ["Impact to alert sent", "about 24.2 s (estimate)", "confirmation + 20 s countdown; delivery not measured"],
            ["Alerts delivered", "0", "Telegram and Gmail not configured"]]
    table(s, rows, [0.32, 0.34, 0.34], 18, 420)
    set_paras(shape(s, 8), "Walking, picking up and falls are simulated from real poses, so these are not clinical figures. Single seed, no multi-seed study.", 13)
    set_notes(s, "All values from experiments/metrics.json and experiments/eval/metrics.json.")

    # 18 confusion matrix + fall scenarios
    s = S[17]
    set_paras(shape(s, 4), "Confusion Matrix & Fall Scenarios")
    two_pics(s, CHARTS / C["confusion"], CHARTS / C["fall_scenarios"],
             "Activity confusion matrix, 1,800 test windows: sitting is confused with standing (32), drinking (30) and lying (27)",
             "Fall scenarios, 80 sequences each: legs-hidden falls caught 46, sit-then-lie false alarms 20")
    set_notes(s, "Left: rows true, columns predicted; sitting recall is 69.0 %. Right: alerts raised per scenario; the three fall scenarios should alert and the five others should not.")

    # 19 parameter analysis
    s = S[18]
    set_paras(shape(s, 4), "Condition Analysis: Low Light and Occlusion")
    two_pics(s, CHARTS / C["conditions"], CHARTS / C["person_detection"],
             "Accuracy by condition: dim light costs under 1 point, enhancement recovers it; hidden legs cost 7 points",
             "Person detection rate: 99.2 % normal, 92.0 % dark, 88.4 % dark with enhancement",
             box_h=330)
    set_notes(s, "Enhancement loses some detections on heavily darkened stills (92.0 to 88.4 %) but recognition on the people found improves from 85.40 to 86.20 %.")

    # 20 performance & testing
    s = S[19]
    rows = [["Measurement", "Result"],
            ["Speed (CPU)", "pose 29.6 ms per frame; classifier 12.4 ms per window; pipeline 23.8 fps; live 7-15 fps alongside other apps; demo 14.7-15 fps"],
            ["Latency", "demo video: fall confirmed 3,149 ms after impact; countdown 5 s gave detected-to-sent 5,199 ms; test alert dispatch 6-22 ms (nothing delivered)"],
            ["Smoke test", "27 checks all passed: login, monitoring, privacy mode, fall confirmed, 'I'm OK' cancel, countdown dispatch, snapshot, test alert, report, metrics"],
            ["First smoke run", "failed once because the pose model was still loading (0 fps after 2.5 s); the rerun passed"],
            ["Not tested", "no pytest unit-test suite, no load test, no real-user acceptance test, no real recorded falls"],
            ["Machine", "Intel Core i5-12500, 15.7 GB RAM, Windows 11, no GPU"],
            ["Not measured", "real Telegram and email delivery time, own-clip performance, multi-person, multi-camera, night infra-red"]]
    table(s, rows, [0.20, 0.80], 17, 450)
    set_notes(s, "Timings come from ml/eval.py and the live smoke test. Detected-to-sent 5,199 ms includes the 5 s countdown set for the test.")

    # 21 comparison
    s = S[20]
    rows = [["System", "Task and data", "Method", "Reported / measured", "Extras", "Comparable?"],
            ["Base paper WiViHAR [1]", "HAR under lighting change and occlusion; its own datasets", "Deep networks with attention; WiFi + vision fusion", "Not extracted; not quoted", "WiFi sensing", "-"],
            ["Reviews [2], [3]", "Survey of HAR and fall detection", "Literature reviews", "No single figure", "None", "No: surveys"],
            ["CareWatch", "Six activities and falls from pose keypoints; about 3,100 source images plus seeded motion", "YOLO11n-pose + RandomForest + fall rules; vision-only, CPU", "86.89 % accuracy; falls 65.4 % / 92.3 % (simulated); 29.6 ms pose", "Fall detection, alerts, privacy mode, daily report", "No: other data, no WiFi"]]
    table(s, rows, [0.11, 0.2, 0.2, 0.22, 0.14, 0.13], 17, 420)
    set_paras(shape(s, 8), "Different data, sensors and tasks: no numeric head-to-head is possible. No claim that CareWatch beats the base paper.", 13)
    set_notes(s, "State plainly: the comparison is of scope and approach. WiViHAR uses WiFi and vision with deep networks; CareWatch is a lightweight vision-only pipeline that adds fall detection and alerts.")

    # 22-24 outputs
    s = S[21]
    set_paras(shape(s, 4), "Output \u2013 Live Monitoring and Fall Detection")
    two_pics(s, SHOTS / "06_monitor_standing.png", SHOTS / "07_fall_countdown.png",
             "Live monitor: skeleton-only view, Standing 55 %, 14.7 fps, low-light enhancement on",
             "Possible fall detected: full-screen 'I'm OK' countdown with 19 s left")
    s = S[22]
    set_paras(shape(s, 4), "Output \u2013 Alerts and Contacts")
    two_pics(s, SHOTS / "10_alerts.png", SHOTS / "12_contacts.png",
             "Alerts: fall and test alerts with status and detected-to-sent time; undelivered because keys are not configured",
             "Emergency contacts and settings: three placeholder contacts and the countdown, privacy and low-light settings")
    s = S[23]
    set_paras(shape(s, 4), "Output \u2013 Daily Report and Model Performance")
    two_pics(s, SHOTS / "13_report.png", SHOTS / "14_performance.png",
             "Daily report: monitored time, time per activity and fall count (short because the demo video is 20 s)",
             "Model performance screen: training and evaluation metrics read from the metrics files")

    # 25 conclusion
    s = S[24]
    fill(s, 7, ["Built CareWatch: a working camera-based system joining pose estimation, activity recognition, fall detection, an 'I'm OK' countdown and an alert path, with privacy mode and a daily report.",
                "Measured: activity accuracy 86.89 % (macro-F1 86.75 %); 86.20 % in dim light with enhancement; 79.13 % with legs hidden; simulated falls 65.4 % sensitivity and 92.3 % specificity; mean 4.18 s to confirm.",
                "Key finding: a pretrained pose network plus a light classifier runs at 23.8 fps on a CPU, but sitting (recall 69.0 %) and falls with the legs hidden are the weak spots.",
                "Limits: walking, picking up and falls are simulated from real poses; 0 alerts delivered; no real fall video; the fall rule misses 34.6 % of simulated falls; the base paper's WiFi fusion is not reproduced.",
                "Objectives: recognition and monitoring met; robustness, fall detection and evaluation partly met; alert delivery implemented but unverified."], 18, bullet=True)

    # 26 future scope
    s = S[25]
    fill(s, 7, ["Record consented keypoint clips (walking, picking up, falls on a mat) and retrain so the evaluation uses real motion.",
                "Configure Telegram and Gmail, measure real delivery time, and add SMS and an audible alarm as in the abstract.",
                "Cut missed and false falls: learned temporal model or pose-sequence network, specific handling of sitting down and lying back on a sofa.",
                "Multi-person and multi-camera rooms, a night infra-red mode, and optional WiFi fusion as in the base paper.",
                "A trial with real elderly users, multi-seed evaluation, a unit-test suite and HTTPS deployment."], 20, bullet=True)

    # 27 references
    s = S[26]
    fill(s, 7, [f"[{i}] {rf}" for i, rf in enumerate(REFERENCES, 1)], 8.5, min_pt=7, bullet=True, gap_pt=0.5)

    set_notes(S[27], "Thank you. Questions are welcome.")
    # drop the template's own pictures (old charts...) that are no longer referenced by any shape
    for sl in S:
        xml = sl._element.xml
        for rel in list(sl.part.rels.values()):
            if rel.reltype.endswith("/image") and f'"{rel.rId}"' not in xml:
                sl.part.drop_rel(rel.rId)
    prs.save(OUT)
    print("saved", OUT, len(prs.slides._sldIdLst), "slides")


if __name__ == "__main__":
    build()
