"""Build 13.Review_2_PPT.pptx from D:\\abstracts\\Templates\\Review_2_PPT.pptx (20 slides) for CareWatch.

Every number is from docs/REPORT_FACTS.md and experiments/**/metrics.json.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from deckkit import (fill, put_picture, replace_chart, replace_everywhere, set_notes, set_paras, set_table, shape, style_chart, table_size)  # noqa: E402
from doc_common import BATCH, CHARTS, CHART_FILES, COLLEGE, DEPT, DIAG, GUIDE, GUIDE_DESIG, PRODUCT, SHOTS, STUDENTS, SUBTITLE, TITLE, YEAR, eval_metrics, train_metrics  # noqa: E402
from pptx import Presentation  # noqa: E402
from pptx.util import Emu  # noqa: E402

SRC = r"D:\abstracts\Templates\Review_2_PPT.pptx"
OUT = BATCH / "13.Review_2_PPT.pptx"
BATCH_TAG = "Batch B8"
TM = train_metrics()
EM = eval_metrics()
COND = EM["activity"]["conditions"]
FALL = EM["fall"]


def px(v):
    return Emu(int(v * 9525))


def cards(s, items, size=15):
    for tid, bid, ttl, body in items:
        set_paras(shape(s, tid), ttl)
        fill(s, bid, body, size, min_pt=10)


def frame_to(pic, frame):
    frame.left, frame.top, frame.width, frame.height = pic.left, pic.top, pic.width, pic.height


def build():
    prs = Presentation(SRC)
    S = list(prs.slides)
    replace_everywhere(prs, {"The Hidden Risk of Social Media": PRODUCT})
    cp = prs.core_properties
    cp.title, cp.subject, cp.author, cp.keywords = f"{PRODUCT}: Review 2", TITLE, BATCH_TAG, "pose estimation, activity recognition, fall detection, emergency alert"
    cp.category = cp.comments = cp.content_status = ""
    cp.last_modified_by = BATCH_TAG

    # 1 title
    s = S[0]
    set_paras(shape(s, 2), PRODUCT)
    set_paras(shape(s, 3), SUBTITLE)
    set_paras(shape(s, 6), [f"{n}  {r}" for n, r in STUDENTS], 15)
    set_paras(shape(s, 8), f"{GUIDE}, {GUIDE_DESIG}")
    set_paras(shape(s, 9), [DEPT, f"{COLLEGE}  \u00b7  {BATCH_TAG} (CSE-DS, Section B)  \u00b7  {YEAR}"], 13)
    set_notes(s, "Review 2 covers the design, methodology and progress of CareWatch.")

    # 2 contents
    s = S[1]
    for sid, t in [(21, "Pose, features and classifier"), (18, "Data and preparation"), (27, "Data flow, modules, database"), (36, "Preliminary results and screens")]:
        set_paras(shape(s, sid), t)
    set_notes(s, "Recap, architecture, methodology, data, preparation, model, decision logic, data flow and database, technology, progress, results and screens, testing, challenges and next steps.")

    # 3 recap
    s = S[2]
    fill(s, 8, "Falls go unnoticed when elderly people live alone, and existing activity-recognition systems fail in low light, with occlusion and without any emergency alert.", 16)
    fill(s, 13, "One camera-based system: pose keypoints, activity recognition, real-time fall detection, an 'I'm OK' countdown, then Telegram and email alerts. React app, FastAPI, SQLite.", 16)
    for sid, t in zip((15, 18, 21, 24, 27), ["Camera video", "YOLO11n-pose keypoints", "Activity + fall decision", "Countdown, alert", "Report, evaluation"]):
        fill(s, sid, t, 15)
    set_notes(s, "Recap of Review 1. The base paper [1] fuses WiFi and vision with deep networks; CareWatch is vision-only on a CPU and adds fall detection and an emergency alert path.")

    # 4 architecture
    s = S[3]
    put_picture(s, DIAG / "01_system_architecture.png", (57, 124, 720, 518), remove_ids=(4,), name="System architecture diagram")
    fill(s, 5, ["Camera: webcam, phone IP-Webcam URL or video file; a grabber thread keeps only the newest frame.",
                "Vision: low-light check, then YOLO11n-pose (17 keypoints, 480 px, CPU).",
                "Decision: 123-feature RandomForest activity label and a rule-based fall detector.",
                "Alerts: watchdog sends a Telegram photo and Gmail after the countdown.",
                "Serve: FastAPI (port 8208), SQLite, React app (port 5208)."], 16, bullet=True)
    set_notes(s, "The monitor runs in a backend thread, so monitoring continues with the browser closed. The browser only polls the skeleton state.")

    # 5 methodology
    s = S[4]
    for sid, t in zip((5, 8, 11, 14, 17, 20, 23), ["Frame from camera", "Enhance if dim", "Pose: 17 keypoints", "20-frame window, 123 features", "RandomForest activity", "Fall rules + countdown", "Alert, store, report"]):
        fill(s, sid, t, 14, min_pt=9)
    set_paras(shape(s, 25), "Deep pose, light classifier")
    fill(s, 26, "A pretrained deep pose network does the heavy lifting; the classifier is a RandomForest, so training takes 30.7 s on a CPU.", 15)
    set_paras(shape(s, 28), "Rules for falls")
    fill(s, 29, "No fall video exists in the data, so the fall detector is an explicit drop-plus-stillness rule, not a trained model.", 15)
    set_paras(shape(s, 31), "Reproducible")
    fill(s, 32, "ml/train.py and ml/eval.py regenerate experiments/metrics.json and experiments/eval/metrics.json with fixed seeds.", 15)
    set_notes(s, "Seven-step workflow from camera frame to alert. Only the activity classifier is trained.")

    # 6 dataset
    s = S[5]
    set_paras(shape(s, 2), "Datasets and extracted poses")
    ch = replace_chart(s, 4, ["Lying", "Sitting", "Drinking", "Standing"], [("Poses extracted", [3231, 2817, 2456, 313])], number_format="#,##0")
    style_chart(ch, "Poses extracted by YOLO11n-pose per class (8,817 in total)", ["2F6FB0"], legend=False, label_pt=11, axis_title="poses")
    rows = [["Source", "Size", "Use"],
            ["CCTV Fall & Lying Down (CC BY-NC-SA 4.0)", "111 images", "Lying, standing"],
            ["Fall Detection (Kaggle)", "485 images", "Fallen, walking, sitting"],
            ["Human Action Recognition (Kaggle)", "2,520 images", "Drinking, sitting, lying"],
            ["Seeded motion on real poses", "9,000 train, 1,800 test windows", "Walking, picking up, falls"],
            ["Own clips (in-app recorder)", "0 recorded", "Not yet used"]]
    sz = table_size(rows, 530, 400, [0.40, 0.34, 0.26], 12, 9)
    set_table(shape(s, 7), rows, sz, widths=[0.40, 0.34, 0.26], header_size=sz)
    set_notes(s, "The public data are still images. Walking, picking up and falls have no real video source: seeded motion is added to real poses. No clips were recorded with the in-app recorder yet. Only 313 standing poses exist (11 in the test split).")

    # 7 preprocessing
    s = S[6]
    set_paras(shape(s, 2), "Preprocessing and features")
    set_paras(shape(s, 7), "Low-light enhancement")
    fill(s, 8, "If mean grey is below 80: 5x5 blur, gamma 0.5, CLAHE (clip 1.5) on the luminance channel. Training adds darkened copies (exposure x0.18-0.35, gamma 1.5-2.2, noise).", 15)
    set_paras(shape(s, 12), "Per-frame and window features")
    fill(s, 13, "57 values per frame: 34 normalised keypoint coordinates, 17 visibilities, torso angle, box aspect, wrist-to-head, knee angle, hip-to-knee and wrist height. A 20-frame (about 2 s) window gives mean and std plus 9 motion values: 123 features.", 15)
    set_paras(shape(s, 17), "Occlusion augmentation")
    fill(s, 18, "Training windows randomly hide the legs or one arm and drop up to 12 % of keypoints. Splits: Fall Detection own train/val; others 75/25 per image, seed 42.", 15)
    set_notes(s, "Preparation turns a camera frame into 17 normalised keypoints and then into one 123-value vector per two seconds of video. Test windows come only from held-out images.")

    # 8 model
    s = S[7]
    set_paras(shape(s, 2), "Model and fall rules")
    put_picture(s, DIAG / "02_high_level_workflow.png", (75, 124, 693, 518), remove_ids=(4,), name="High-level workflow")
    rows = [["Part", "Detail"], ["Pose", "YOLO11n-pose, 30 ms/frame"], ["Activity", "RandomForest, 300 trees"], ["Fall", "drop > 0.35 body-heights + stillness"], ["Alert", "20 s countdown, then send"]]
    set_table(shape(s, 9), rows, 12, header_size=12)
    set_paras(shape(s, 6), "A pretrained pose network plus a light classifier on the CPU; no GPU.", 11)
    set_notes(s, "The base paper's multimodal network is replaced by pretrained pose estimation and a RandomForest. The RandomForest is not an end-to-end deep model; that trade-off buys CPU speed and simplicity.")

    # 9 training configuration
    s = S[8]
    set_paras(shape(s, 2), "Training and detection configuration")
    rows = [["Setting", "Value"], ["Classifier", "RandomForest, 300 trees, balanced"], ["Windows", "20 frames, 123 features"], ["Train / test windows", "9,000 / 1,800 (300 per class)"], ["Training time", "30.7 s on CPU"],
            ["Fall confirmation", "3 s window, down 60 %, still"], ["Countdown", "20 s (5-300 configurable)"], ["Low-light trigger", "mean grey below 80"], ["Inactivity warning", "30 min default"]]
    set_table(shape(s, 10), rows, 13, header_size=13)
    pic = put_picture(s, CHARTS / CHART_FILES["conditions"], (672, 230, 550, 270), remove_ids=(5,), name="condition accuracy chart")
    frame_to(pic, shape(s, 6))
    set_paras(shape(s, 7), "Accuracy by test condition: normal, dim, dim enhanced, legs occluded", 11)
    shape(s, 7).top = Emu(pic.top + pic.height + px(10))
    set_notes(s, "Fixed parameters of the classifier and the detector. The chart shows 86.27 % normal, 85.40 % dim without enhancement, 86.20 % dim with enhancement and 79.13 % with the legs hidden (1,500 windows each).")

    # 10 decision logic
    s = S[9]
    put_picture(s, DIAG / "10_algorithm_flowchart.png", (45, 124, 620, 520), remove_ids=(4,), name="Decision flowchart")
    items = [(5, 6, 7, "Impact", "Posture turns 'down' and the body centre drops more than 0.35 body-heights within 1.2 s, or the torso tips from upright to near-horizontal."),
             (8, 9, 10, "Confirmation", "Over 3 s the person stays down at least 60 % of frames and is still; standing up for 1 s cancels."),
             (11, 12, 13, "Countdown", "A full-screen 'I'm OK' dialog runs 20 s; if nobody presses it, Telegram and email go to every active contact.")]
    for card, tid, bid, ttl, body in items:
        c = shape(s, card)
        t, b = shape(s, tid), shape(s, bid)
        c.left, c.width = px(690), px(531)
        t.left, t.width = px(714), px(490)
        b.left, b.width = px(714), px(490)
        set_paras(t, ttl)
        t.top, t.height = c.top + px(10), px(40)
        b.top, b.height = c.top + px(50), px(92)
        fill(s, bid, body, 15, min_pt=10)
    set_notes(s, "Decision logic of fall detection. On 640 simulated sequences it catches 65.4 % of falls and ignores 92.3 % of non-falls; the sequences are built from real poses with synthetic motion, so these are not clinical figures.")

    # 11 data flow
    s = S[10]
    set_paras(shape(s, 2), "Data flow and modules")
    put_picture(s, DIAG / "04_dfd_level1.png", (57, 118, 470, 340), remove_ids=(4,), name="DFD level 1")
    put_picture(s, DIAG / "05_dfd_level2.png", (545, 118, 676, 340), name="DFD level 2")
    set_paras(shape(s, 5), "DFD level 1 (left) and level 2 expansion of the fall-detection process (right)", 11)
    shape(s, 5).left, shape(s, 5).top = px(57), px(462)
    rows = [["Module", "Responsibility"], ["Vision", "grabber, low-light enhancement, pose, features, activity classifier"],
            ["Fall and alerts", "fall detector, countdown, watchdog, Telegram and Gmail dispatch, snapshot"],
            ["Platform", "login, contacts, settings, daily report, inactivity warnings, metrics"]]
    set_table(shape(s, 12), rows, 12, widths=[0.22, 0.78], header_size=12, row_h=34)
    shape(s, 12).top = px(492)
    set_notes(s, "Level 1 splits the system into processes and data stores; level 2 opens the fall-detection process.")

    # 12 database and UML
    s = S[11]
    set_paras(shape(s, 2), "Database design and UML")
    put_picture(s, DIAG / "06_er_diagram.png", (57, 118, 385, 400), remove_ids=(5,), name="ER diagram")
    put_picture(s, DIAG / "07_uml_class_diagram.png", (455, 118, 370, 400), name="UML class diagram")
    set_paras(shape(s, 6), "ER diagram, 6 tables (left) and UML class diagram (right)", 11)
    shape(s, 6).left, shape(s, 6).top, shape(s, 6).width = px(57), px(524), px(768)
    rows = [["Table", "Key fields", "Relations"],
            ["users, contacts", "email, hash; chat id, active", "contacts alerted on a fall"],
            ["settings", "key, value", "room, privacy, thresholds"],
            ["activity_segments", "activity, start, end, seconds", "feeds the daily report"],
            ["alerts, warnings", "status, latency, channels JSON", "warnings.user_id FK users"]]
    set_table(shape(s, 13), rows, 10, widths=[0.36, 0.38, 0.26], header_size=10, row_h=30, total_px=371)
    t = shape(s, 13)
    t.left, t.top, t.width = px(850), px(150), px(371)
    set_notes(s, "Six SQLite tables created by SQLAlchemy. Alerts store per-contact delivery results as JSON, together with detection latency and dispatch time.")

    # 13 technology
    s = S[12]
    cards(s, [(7, 8, "Language", "Python 3.11, JavaScript (JSX)"), (12, 13, "Vision and ML", "Ultralytics 8.3.61 (YOLO11n-pose), OpenCV 4.10, scikit-learn 1.6.1"),
              (17, 18, "Graphics", "Recharts, three.js landing page, framer-motion, GSAP, Lenis"),
              (22, 23, "Backend", "FastAPI 0.115.6, SQLAlchemy 2.0.36, PyJWT, bcrypt, smtplib, Telegram Bot API"),
              (27, 28, "Frontend", "React + Vite (port 5208), Tailwind-style UI kit"),
              (32, 33, "Storage and tests", "SQLite; 27-check end-to-end smoke test, Playwright captures")], 15)
    set_notes(s, "Versions are those in requirements.txt and package.json. There is no pytest suite.")

    # 14 progress
    s = S[13]
    rows = [["Component", "Status"], ["Camera input and pose extraction", "Completed"], ["Activity classifier (6 activities)", "Completed; 86.89 % held-out"],
            ["Fall detector with countdown", "Completed; simulated evaluation"], ["Low-light and occlusion handling", "Completed"],
            ["Telegram and Gmail alert code", "Written; delivery not verified"], ["Daily report, inactivity warnings", "Completed"],
            ["Privacy mode (skeleton only)", "Completed"], ["Real fall video, own clips, SMS/alarm", "Not done"]]
    set_table(shape(s, 15), rows, 13, widths=[0.6, 0.4], header_size=13)
    for vid, lid, v, lab in [(6, 7, "6", "database tables"), (9, 10, "27", "smoke-test checks pass"), (12, 13, "0", "alerts actually delivered")]:
        set_paras(shape(s, vid), v)
        set_paras(shape(s, lid), lab)
    set_notes(s, "The pipeline works end to end in the browser. Honest gaps: Telegram and Gmail are not configured, so every alert is logged as undelivered; no real fall video; no clips recorded; no SMS or audible alarm.")

    # 15 preliminary results
    s = S[14]
    set_paras(shape(s, 2), "Preliminary results: activity recognition by condition")
    names = ["walking", "standing", "sitting", "lying", "drinking", "picking_up"]
    ch = replace_chart(s, 4, ["Walking", "Standing", "Sitting", "Lying", "Drinking", "Picking up"],
                       [("Normal light (F1 %)", [round(COND["normal"]["per_class"][n]["f1"] * 100, 1) for n in names]),
                        ("Dim + enhancement (F1 %)", [round(COND["dim_enhanced"]["per_class"][n]["f1"] * 100, 1) for n in names]),
                        ("Legs occluded (F1 %)", [round(COND["occluded_legs"]["per_class"][n]["f1"] * 100, 1) for n in names])], number_format="0.0")
    style_chart(ch, "F1 per activity (1,500 held-out windows per condition)", ["2E8B57", "2F6FB0", "D9822B"], number_format="0.0", legend=True, label_pt=8, axis_title="F1 (%)")
    ch.value_axis.maximum_scale = 110
    for vid, lid, v, lab in [(6, 7, "86.89 %", "test accuracy, macro-F1 86.75 %"), (9, 10, "65.4 %", "simulated falls caught (92.3 % specificity)"), (12, 13, "29.6 ms", "pose model time per frame")]:
        set_paras(shape(s, vid), v)
        set_paras(shape(s, lid), lab)
    set_notes(s, "Walking and picking up are synthetic motion patterns on real poses. Hiding the legs costs 7 points (86.27 to 79.13 %), with standing recall falling from 90.4 to 62.0 %. Fall results use 640 simulated sequences.")

    # 16 output screens
    s = S[15]
    p1 = put_picture(s, SHOTS / "06_monitor_standing.png", (45, 128, 590, 476), remove_ids=(4,), name="Live monitor screenshot")
    p2 = put_picture(s, SHOTS / "07_fall_countdown.png", (645, 128, 590, 476), remove_ids=(7,), name="Fall countdown screenshot")
    frame_to(p1, shape(s, 5))
    frame_to(p2, shape(s, 8))
    set_paras(shape(s, 6), "Live monitor: skeleton-only view, Standing 55 %, 14.7 fps", 11)
    set_paras(shape(s, 9), "Possible fall detected: 'I'm OK' countdown dialog (19 s left)", 11)
    for cap_id, p in ((6, p1), (9, p2)):
        shape(s, cap_id).top = Emu(max(p.top + p.height + px(12), px(500)))
    set_notes(s, "Real captures of the running application, driven by the 20 s sample video built from still images. More screens follow in the final review.")

    # 17 testing
    s = S[16]
    set_paras(shape(s, 2), "Testing and observations")
    rows = [["Test group", "Checks", "Result"], ["Health, login, wrong password, contacts, settings validation", "7", "all passed"], ["First run: monitoring, privacy mode, fall confirmed, 'I'm OK'", "9", "all passed"],
            ["Second run: countdown dispatch, snapshot, channels, latency", "7", "all passed"], ["Test alert, daily report, metrics", "4", "all passed"], ["Smoke test, live server (total)", "27", "27 ok, 0 failed"]]
    set_table(shape(s, 18), rows, 12, widths=[0.5, 0.12, 0.38], header_size=12)
    fill(s, 5, ["No pytest suite: testing is a 27-check end-to-end smoke test plus held-out model evaluation. The first smoke run failed because the pose model was still loading; the rerun passed.",
                "In the demo video a fall was confirmed 3,149 ms after impact; with a 5 s countdown the alert was dispatched 5.2 s after detection (undelivered: no keys configured).",
                "Simulated falls: 157 of 240 caught, 31 false alarms in 400 non-falls (sitting then lying back is the main false alarm: 20 of 80).",
                "Not done: real recorded falls, real alert delivery timing, multi-seed study."], 14, bullet=True)
    set_notes(s, "The checks counted in the table are grouped from the 27 ok lines of docs/smoke_test_output.txt.")

    # 18 challenges
    s = S[17]
    cards(s, [(7, 8, "No real motion data", "Public data are stills; walking, picking up and falls come from seeded motion on real poses."),
              (12, 13, "Missed falls", "34.6 % of simulated falls missed; legs-hidden falls caught 46 of 80."),
              (17, 18, "False alarms", "Sitting then lying back raised an alert in 20 of 80 cases; 'I'm OK' is the safety valve."),
              (22, 23, "Weak classes", "Sitting recall 69.0 %; standing has only 313 poses (11 in test)."),
              (27, 28, "Alerts unverified", "Telegram and Gmail not configured: 0 messages delivered, delivery time unmeasured."),
              (32, 33, "Dark enhancement", "Enhancement cuts person detection 92.0 to 88.4 % on dark stills, but recognition improves 85.4 to 86.2 %.")], 14)
    set_notes(s, "Six challenges and findings, each backed by a measurement in REPORT_FACTS.md.")

    # 19 next steps
    s = S[18]
    for sid, t in zip((5, 8, 11, 14), ["Real clips", "Verify alerts", "Final measurements", "Final report and demo"]):
        fill(s, sid, t, 16)
    fill(s, 15, ["Record consented keypoint clips of walking, picking up and falls with the in-app recorder, and retrain.",
                 "Configure the Telegram bot and Gmail, send real alerts and measure delivery time; reduce sit-then-lie false alarms.",
                 "Re-run training, evaluation and the smoke test on the final build.",
                 "Complete the report and the final demonstration."], 17, bullet=True)
    set_notes(s, "What remains: real data, alert verification, final measurements, then the report and final demonstration.")

    set_notes(S[19], "Thank you. Questions are welcome.")
    for n, sid in enumerate((4, 9, 14, 19, 24, 29), 1):
        shape(S[17], sid).name = f"Challenge card {n}"
    for sh in S[17].shapes:
        if sh.shape_type == 13:
            sh._element.nvPicPr.cNvPr.set("descr", "icon")
    from pptx.opc.constants import RELATIONSHIP_TYPE as RT
    for m in prs.slide_masters:
        th = m.part.part_related_by(RT.THEME)
        th._blob = th.blob.replace(b"Hidden Risk", PRODUCT.encode())
    prs.save(OUT)
    print("saved", OUT, len(prs.slides._sldIdLst), "slides")


if __name__ == "__main__":
    build()
