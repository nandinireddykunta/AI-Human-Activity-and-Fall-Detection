"""Build 7.Review_1_PPT.pptx from D:\\abstracts\\Templates\\Review_1_PPT.pptx (16 slides) for CareWatch.

Every number comes from docs/REPORT_FACTS.md (experiments/**/metrics.json).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from deckkit import (fill, put_picture, replace_chart, set_notes, set_paras, set_table, shape, style_chart, table_size)  # noqa: E402
from doc_common import BASE_PAPER, BATCH, COLLEGE, DEPT, DIAG, GUIDE, GUIDE_DESIG, PRODUCT, REFERENCES, STUDENTS, SUBTITLE, TITLE, YEAR, train_metrics  # noqa: E402
from pptx import Presentation  # noqa: E402

SRC = r"D:\abstracts\Templates\Review_1_PPT.pptx"
OUT = BATCH / "7.Review_1_PPT.pptx"
BATCH_TAG = "Batch B8"
TM = train_metrics()


def scrub_theme(path):
    """The template's theme is named after another project: rename it."""
    import shutil
    import zipfile
    tmp = Path(str(path) + ".tmp")
    with zipfile.ZipFile(path) as zin, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename.startswith("ppt/theme/") and item.filename.endswith(".xml"):
                data = data.decode("utf-8").replace("Hidden Risk", PRODUCT).encode("utf-8")
            zout.writestr(item, data)
    shutil.move(tmp, path)


def build():
    prs = Presentation(SRC)
    S = list(prs.slides)
    cp = prs.core_properties
    cp.title, cp.subject, cp.author, cp.keywords = f"{PRODUCT}: Review 1", TITLE, BATCH_TAG, "activity recognition, fall detection, pose estimation, emergency alert, elderly care"
    cp.category = cp.comments = cp.content_status = ""
    cp.last_modified_by = BATCH_TAG
    footer = f"{PRODUCT}  ·  Review 1  ·  {BATCH_TAG}"
    for lay in prs.slide_layouts:  # footer text lives on the layout
        for sh in lay.shapes:
            if sh.has_text_frame and sh.text_frame.text.startswith("The Hidden Risk"):
                set_paras(sh, footer)
    for sl in S:
        for sh in sl.shapes:
            if sh.has_text_frame and sh.text_frame.text.startswith("The Hidden Risk"):
                set_paras(sh, footer)

    # 1 title
    s = S[0]
    set_paras(shape(s, 2), PRODUCT)
    set_paras(shape(s, 3), SUBTITLE)
    set_paras(shape(s, 6), [f"{n}  {r}" for n, r in STUDENTS], 15)
    set_paras(shape(s, 8), f"{GUIDE}, {GUIDE_DESIG}")
    set_paras(shape(s, 9), [DEPT, f"{COLLEGE}  \u00b7  {BATCH_TAG} (CSE-DS, Section B)  \u00b7  {YEAR}"], 13)
    set_notes(s, "Review 1 covers problem identification and research for CareWatch: a camera-based system that recognises daily activities, detects falls and alerts family.")

    # 2 contents
    set_notes(S[1], "Parts: the abstract, the base paper and related work, the gap we found, our problem statement and objectives, the approach, expected outcomes and references.")

    # 3 abstract
    s = S[2]
    set_paras(shape(s, 2), "Abstract: recognise, detect, alert")
    fill(s, 8, "Human activity recognition supports elderly care, healthcare and smart homes, yet existing systems train on small controlled datasets, lose accuracy in low light and with occlusion, and do not respond when someone falls.", 15)
    fill(s, 13, "CareWatch recognises walking, standing, sitting, lying, drinking water and picking up objects from video, detects falls in real time, and sends alerts to caregivers if the person does not press 'I'm OK'.", 15)
    fill(s, 18, "A working web application: YOLO11n-pose keypoints, a RandomForest activity classifier, a rule-based fall detector, Telegram and email alerts. Alert delivery and real-video falls are not yet verified.", 15)
    set_notes(s, "The abstract in one slide. The deep-learning part is the pretrained pose network; the activity classifier is a RandomForest over pose keypoints. Alert delivery code exists but real Telegram and email delivery has not been tested yet.")

    # 4 base paper
    s = S[3]
    fill(s, 5, BASE_PAPER, 13)
    set_paras(shape(s, 7), "Method")
    fill(s, 8, "WiViHAR fuses WiFi signals with vision in a multimodal deep network, using dedicated deep networks with attention, to improve activity recognition under lighting changes and occlusion.", 14)
    set_paras(shape(s, 10), "What we adopt")
    fill(s, 11, "The goal of robust vision-based recognition in low light and with partial occlusion. We train and test on our own pose-based pipeline; the paper's own numbers were not extracted and are not quoted.", 14)
    set_paras(shape(s, 13), "Where we differ")
    fill(s, 14, "CareWatch is vision-only (no WiFi), runs on a CPU, and adds what the base paper does not: real-time fall detection and an emergency alert path with an 'I'm OK' countdown.", 14)
    set_notes(s, "Base paper: WiViHAR, IEEE Trans. Human-Machine Systems, 2026. The batch file describes it as improving vision HAR under lighting changes and occlusion with attention and multimodal fusion. We do not reproduce its figures and make no numeric comparison.")

    # 5 literature survey
    s = S[4]
    rows = [["Work", "Approach", "Data", "Reported result"],
            ["WiViHAR, 2026 (base) [1]", "WiFi + vision multimodal fusion, deep network with attention", "Not extracted", "Not quoted here"],
            ["Systematic review, 2024 [2]", "Deep learning for vision-based activity recognition and fall detection of the elderly", "Review of the literature", "Survey; no single result"],
            ["Review of deep HAR, 2025 [3]", "Review of deep-learning-based activity recognition methods", "Review of the literature", "Survey; no single result"],
            ["Vision HAR, 2024 [4]", "Vision-based activity recognition with deep learning", "Not retrieved", "Not retrieved"],
            ["Hybrid model, 2023 [5]", "Hybrid deep model for activity recognition and fall detection of the elderly", "Not retrieved", "Not retrieved"],
            ["Fall detection surveys [14], [15]; [16]", "Principles of wearable, ambient and vision fall detection", "Surveys", "Foundations for our rule-based detector"]]
    sz = table_size(rows, 1164, 520, [0.22, 0.33, 0.20, 0.25], 14, 9)
    set_table(shape(s, 6), rows, sz, header_size=sz)
    set_notes(s, "The five works [1] to [5] are the batch literature survey. Authors, data and results of [1] to [5] could not be retrieved independently, so no result is claimed for them. [14] to [16] are established surveys summarised in general terms.")

    # 6 supporting evidence
    s = S[5]
    set_paras(shape(s, 2), "Supporting evidence: pose keypoints carry the activity")
    pc = TM["per_class"]
    names = ["walking", "standing", "sitting", "lying", "drinking", "picking_up"]
    ch = replace_chart(s, 4, ["Walking", "Standing", "Sitting", "Lying", "Drinking", "Picking up"], [("F1 of our RandomForest on held-out windows (%)", [round(pc[n]["f1-score"] * 100, 1) for n in names])], number_format="0.0")
    style_chart(ch, "Our preliminary result: F1 per activity, 1,800 held-out windows (macro-F1 86.75 %)", ["2F6FB0"], number_format="0.0", legend=False, label_pt=11, axis_title="F1 (%)")
    ch.value_axis.minimum_scale = 50
    ch.value_axis.maximum_scale = 100
    set_paras(shape(s, 8), "Takeaway")
    fill(s, 9, "A 17-point body skeleton from a pretrained pose network is enough to separate six daily activities at 86.89 % accuracy on CPU, without storing video.", 14)
    set_paras(shape(s, 13), "Caveat")
    fill(s, 14, "Walking and picking up have no real video source: they are built by adding seeded motion to real poses, so their high scores are partly an artefact. Sitting is the weakest class (F1 71.3 %).", 14)
    set_notes(s, "These are our own preliminary measurements (experiments/metrics.json), not the base paper's. Test windows come only from held-out images. Walking and picking up are synthetic motion patterns, so their 96.6 % and 99.7 % F1 should not be read as real-world accuracy.")

    # 7 existing system
    s = S[6]
    set_paras(shape(s, 2), "Existing system and current approaches")
    steps = ["Person lives alone", "Wears a sensor or button", "Or camera watched by a person", "Fall happens", "Waits to be found", "Late help"]
    for sid, t in zip((5, 8, 11, 14, 17, 20), steps):
        fill(s, sid, t, 13)
    set_paras(shape(s, 24), "Wearables and panic buttons")
    fill(s, 25, "Accelerometer and gyroscope devices and panic buttons must be worn, charged and pressed; they miss a fall when forgotten.", 15)
    set_paras(shape(s, 29), "Research HAR systems")
    fill(s, 30, "CNN and LSTM vision models, and WiFi or multimodal methods, recognise activities in research settings but usually stop at recognition, with no alerting.", 16)
    set_notes(s, "Existing approaches from the batch literature survey: wearable sensors, vision HAR with CNN/LSTM, standalone fall devices and panic buttons, WiFi and multimodal research systems.")

    # 8 limitations
    s = S[7]
    set_paras(shape(s, 2), "Limitations of existing methods")
    for tid, bid, ttl, body in [
        (7, 8, "Small, controlled data", "Small datasets and controlled environments limit real-world accuracy."),
        (12, 13, "Low light and occlusion", "Accuracy drops in dim rooms and when part of the body is hidden."),
        (17, 18, "Separate systems", "Activity recognition and fall detection are different products."),
        (22, 23, "No automatic alert", "No automatic emergency alert; wearables must be worn and charged.")]:
        set_paras(shape(s, tid), ttl)
        fill(s, bid, body, 16)
    set_notes(s, "The limitations listed in the batch literature survey.")

    # 9 research gap
    s = S[8]
    gaps = [("Recognition focus", "HAR research focuses on recognition accuracy [2], [3]."),
            ("Fall detection", "Fall detection is studied separately [14], [15], [16]."),
            ("Emergency response", "Automatic emergency response is rarely part of the same system."),
            ("Real conditions", "Low light and occlusion are seldom handled together with falls."),
            ("Integration", "So one real-time system doing all three is missing.")]
    for (lid, tid), (lab, txt) in zip([(5, 6), (8, 9), (11, 12), (14, 15), (17, 18)], gaps):
        set_paras(shape(s, lid), lab)
        fill(s, tid, txt, 16)
    set_notes(s, "Research gap from the batch survey: HAR focuses on recognition accuracy while fall detection and emergency response are rarely integrated into the same real-time system.")

    # 10 problem statement
    s = S[9]
    fill(s, 5, "Build a robust monitoring system that recognises daily activities from video, stays reliable in low light and with partial occlusion, detects accidental falls in real time, and alerts caregivers and family immediately, without storing the person's video.", 22)
    set_paras(shape(s, 8), "Camera video (webcam, phone, file)")
    set_paras(shape(s, 11), "Activity, fall decision, alert, daily report")
    set_paras(shape(s, 14), "Privacy mode, 'I'm OK' countdown, inactivity warning")
    set_notes(s, "Input is camera video; outputs are the live activity, the fall decision, alerts and a daily report; the extra properties are privacy (skeleton only) and a chance for the person to cancel a false alarm.")

    # 11 objectives
    s = S[10]
    fill(s, 4, ["Recognise daily activities from video using deep learning.",
                "Improve robustness in low light and partial occlusion.",
                "Detect accidental falls in real time.",
                "Send automatic emergency alerts to caregivers and family.",
                "Provide continuous monitoring for elderly care and smart homes.",
                "Evaluate recognition accuracy and alert latency."], 22, bullet=True)
    set_notes(s, "The six objectives as stated in the batch file.")

    # 12 proposed approach
    s = S[11]
    for tid, bid, ttl, body in [
        (7, 8, "Pose estimation", "Pretrained YOLO11n-pose finds 17 keypoints per frame on CPU in about 30 ms."),
        (12, 13, "Activity recognition", "20-frame window, 123 features, RandomForest over six activities."),
        (17, 18, "Fall detection", "Rapid drop plus stillness, confirmed over a 3 s window; 'I'm OK' cancels."),
        (22, 23, "Low light and occlusion", "Gamma and CLAHE enhancement when dim; training on darkened and leg-occluded poses."),
        (27, 28, "Alerts and privacy", "Telegram photo and Gmail after a 20 s countdown; skeleton-only live view.")]:
        set_paras(shape(s, tid), ttl)
        fill(s, bid, body, 13)
    set_notes(s, "Five components. The base paper's multimodal network is replaced by pretrained pose estimation plus a lightweight classifier so that the system runs on an ordinary CPU.")

    # 13 architecture
    s = S[12]
    put_picture(s, DIAG / "01_system_architecture.png", (215, 118, 790, 482), remove_ids=(4,), name="System architecture diagram")
    set_paras(shape(s, 5), "Proposed architecture: camera, pose model, classifier and fall detector, database, alert watchdog, FastAPI and React")
    set_notes(s, "Camera frames go to the low-light check and the pose model; keypoints feed the activity classifier and the fall detector; events are stored in SQLite and the watchdog sends alerts when the countdown ends.")

    # 14 expected outcomes
    s = S[13]
    for tid, bid, ttl, body in [
        (7, 8, "Live activity timeline", "Walking, standing, sitting, lying, drinking, picking up."),
        (12, 13, "Fall detection", "Confirmed falls with an 'I'm OK' chance to cancel."),
        (17, 18, "Emergency alerts", "Telegram photo and email to every active contact."),
        (22, 23, "Robustness", "Reasonable accuracy in dim light and with hidden legs."),
        (27, 28, "Daily report", "Time per activity and long-inactivity warnings."),
        (32, 33, "Evaluation", "Accuracy, F1, fall sensitivity, specificity and latency.")]:
        set_paras(shape(s, tid), ttl)
        fill(s, bid, body, 16)
    set_notes(s, "Expected outcomes are targets at this stage; they are measured and reported honestly in the later reviews.")

    # 15 references
    s = S[14]
    fill(s, 4, [f"[{i}] {r}" for i, r in enumerate(REFERENCES[:10], 1)], 14, min_pt=8, bullet=True, gap_pt=2)
    set_notes(s, "References [1] to [10]; the full list is in the report. [1] to [5] were not independently retrieved.")

    set_notes(S[15], "Thank you. Questions are welcome.")
    prs.save(OUT)
    scrub_theme(OUT)
    print("saved", OUT, len(prs.slides._sldIdLst), "slides")


if __name__ == "__main__":
    build()
