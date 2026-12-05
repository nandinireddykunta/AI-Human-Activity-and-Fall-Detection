"""Build 19.IEEE_Paper.docx: a six-page, two-column IEEE conference paper on CareWatch.

    python scripts/build_paper.py ; python scripts/paper_finish.py

Every number comes from docs/REPORT_FACTS.md and experiments/**/metrics.json. References are chosen from doc_common.REFERENCES and
numbered in order of first citation.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paper_kit as K  # noqa: E402
from docx.enum.section import WD_SECTION  # noqa: E402
from docx.enum.table import WD_TABLE_ALIGNMENT  # noqa: E402
from docx.enum.text import WD_ALIGN_PARAGRAPH  # noqa: E402
from docx.oxml import OxmlElement  # noqa: E402
from docx.oxml.ns import qn  # noqa: E402
from docx.shared import Inches, Pt  # noqa: E402
from doc_common import BATCH, GUIDE, GUIDE_DESIG, REFERENCES, ROOT, STUDENTS  # noqa: E402

OUT = BATCH / "19.IEEE_Paper.docx"
FIG = ROOT / "docs" / "charts"

# key -> reference number in doc_common.REFERENCES (index = number - 1)
KEYS = {"base": 1, "sr": 2, "iet": 3, "hyb": 5, "ultra": 7, "coco": 8, "rf": 10, "sklearn": 11, "clahe": 12,
        "stgcn": 13, "mub": 14, "igual": 15, "noury": 16, "kwolek": 17, "nunez": 19, "who": 20, "wifi": 24,
        "tg": 29, "cctv": 31, "har": 33}
ORDER: list[str] = ["base"]  # base paper is reference [1]


def C(text: str) -> str:
    """Replace [@a,b] by [n], [m] numbered in order of first citation."""
    def sub(m):
        out = []
        for k in m.group(1).split(","):
            if k not in ORDER:
                ORDER.append(k)
            out.append(f"[{ORDER.index(k) + 1}]")
        return ", ".join(out)
    return re.sub(r"\[@([a-z,]+)\]", sub, text)


class Paper(K.Paper):
    def front(self):
        p = self.d.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(K.TITLE)
        K.font(r, 24)
        p.paragraph_format.space_after = Pt(6)
        authors = [(n, f"Roll No. {rn}") for n, rn in STUDENTS] + [(GUIDE, f"{GUIDE_DESIG}, Project Guide")]
        t = self.d.add_table(rows=1, cols=len(authors))
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        t.autofit = False
        w = 7.12 / len(authors)
        for ci, (name, sub) in enumerate(authors):
            cell = t.rows[0].cells[ci]
            cell.width = Inches(w)
            first = True
            for line, bold in ((name, True), (sub, False), ("Dept. of CSE (Data Science)", False), ("[COLLEGE NAME]", False), ("[CITY]", False), ("[EMAIL]", False)):
                p = cell.paragraphs[0] if first else cell.add_paragraph()
                first = False
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                run = p.add_run(line)
                K.font(run, 9, bold=bold)
        sp = self.d.add_paragraph()
        sp.paragraph_format.space_after = Pt(2)
        sec = self.d.add_section(WD_SECTION.CONTINUOUS)
        sectpr = sec._sectPr
        cols = sectpr.find(qn("w:cols"))
        if cols is None:
            cols = OxmlElement("w:cols")
            sectpr.append(cols)
        cols.set(qn("w:num"), "2")
        cols.set(qn("w:space"), "360")

    def references(self):
        self.h1("References")
        for i, key in enumerate(ORDER, 1):
            p = self.d.add_paragraph()
            r = p.add_run(f"[{i}]\t{REFERENCES[KEYS[key] - 1]}")
            K.font(r, 8)
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.left_indent = Inches(0.3)
            p.paragraph_format.first_line_indent = Inches(-0.3)
            p.paragraph_format.tab_stops.add_tab_stop(Inches(0.3))
            p.paragraph_format.space_after = Pt(1.5)


K.TITLE = "Enhanced AI-Based Human Activity Recognition with Fall Detection and Emergency Alert System"
K.ABSTRACT = (
    "Older adults who live alone are at risk from falls, yet activity-recognition systems rarely detect falls or call for help. This paper "
    "presents CareWatch, a privacy-first monitoring application that reads a webcam or phone camera, extracts 17 body keypoints per frame "
    "with the pretrained YOLO11n-pose network on a CPU, recognises six activities with a random forest over 20-frame keypoint windows, "
    "confirms falls with a rule-based detector and, after an ‘I’m OK’ countdown, sends Telegram and email alerts. Low-light "
    "enhancement and occlusion-aware training address the robustness goals. On held-out windows the classifier reached 86.9% accuracy "
    "(macro-F1 86.8%); accuracy fell to 79.1% with the legs hidden. On 640 simulated sequences built from real poses, the detector caught "
    "65.4% of falls and ignored 92.3% of non-falls. Walking, picking-up and falls use synthetic motion, and no alert was delivered to a "
    "real service."
)
K.KEYWORDS = "elderly care, emergency alert, fall detection, human activity recognition, low-light enhancement, pose estimation, random forest"


def build():
    P = Paper()
    P.front()
    P.abstract()
    para = lambda t, **k: P.para(C(t), **k)

    # ---------------------------------------------------------------- I
    P.h1("I. Introduction")
    para("Falls are a leading cause of injury among older people, and the harm grows with the time a person lies on the floor before help "
         "arrives [@who]. Many elderly people live alone, so a fall at home can go unnoticed. Today the options are wearable sensors that must be "
         "worn and charged all day, panic buttons that need the person to be conscious and able to press them, and camera systems in research "
         "settings [@mub,igual]. Activity-recognition research, including the base paper of this project [@base], concentrates on recognition "
         "accuracy; fall detection and emergency response are usually separate systems. The cost to a family is either constant checking "
         "or an unnoticed emergency.")
    para("The base paper, WiViHAR [@base], improves recognition under lighting change and occlusion by fusing WiFi signals with vision in "
         "dedicated deep networks. CareWatch adopts the goal of robustness to dim light and partial occlusion but takes a lighter route: a "
         "pretrained pose network turns every frame into a skeleton, and everything after that is small enough to run on a CPU. It then adds "
         "what the base paper does not address, a real-time fall detector and an alert chain. The contributions are:")
    P.numbered([C(t) for t in [
        "an end-to-end pipeline from camera to alert: YOLO11n-pose keypoints [@ultra], a 123-feature window classifier, a three-stage "
        "fall detector and an ‘I’m OK’ countdown before Telegram and email alerts;",
        "robustness measures that are tested: automatic low-light enhancement, training on darkened and occluded copies of every pose, and a "
        "four-condition evaluation;",
        "a privacy design in which the browser receives only 17 keypoints and no video is stored;",
        "an honest evaluation that states what is simulated and what was not measured."]])
    para("Section II surveys related work, Section III describes the method, Section IV reports results and Section V concludes.")
    P.h2("A. System Hardware")
    para("All measurements were taken on one Windows 11 PC with an Intel Core i5-12500 CPU and 15.7 GB of RAM, using no GPU. The pose "
         "model, the classifier and the web application all run on the CPU.")
    P.h2("B. Software Requirements")
    para("Python 3.11.9 with FastAPI 0.115.6, SQLAlchemy 2.0.36 on SQLite, OpenCV 4.10, Ultralytics 8.3.61 and scikit-learn 1.6.1 [@sklearn]; "
         "Node 24 with React and Vite for the browser interface; the Telegram Bot API [@tg] and Gmail SMTP for alerts.")

    # ---------------------------------------------------------------- II
    P.h1("II. Literature Survey")
    para("The base paper [@base] is WiViHAR, a deep-learning method that fuses WiFi channel signals with camera images to recognise human "
         "activity. Its motivation is that cameras fail in poor light or when the body is occluded, and radio signals fail in other ways, so "
         "combining the two raises robustness. Its networks, datasets and accuracy figures were not extracted in this project, so none of "
         "its numbers is quoted here; the batch literature survey adopts its idea of robust vision recognition under lighting change and "
         "occlusion. A vision-only system cannot reproduce its WiFi branch, and the comparison in Section IV is therefore qualitative.")
    para("Fall detection has been surveyed repeatedly. Early reviews classify methods by sensor and principle [@noury,mub] and list the "
         "open challenges of false alarms, privacy and real-world data [@igual]. Wearable and depth-sensing systems combine accelerometers with "
         "depth maps [@kwolek]; camera systems apply convolutional networks to image sequences [@nunez]. Recent reviews cover deep learning for "
         "activity recognition and fall detection in the elderly [@sr], for activity recognition in general [@iet] and for a hybrid model "
         "that serves both tasks [@hyb]. Skeleton-based recognition works on joint sequences with graph convolution [@stgcn] over keypoints of the "
         "kind defined by the COCO dataset [@coco], and WiFi sensing identifies activity from radio signatures [@wifi]. Table I summarises "
         "the works; entries marked n/s state no figure because the full text was not read.")
    T1 = [["Work", "Approach", "Data", "Reported result", "Limitation"],
          ["[@base]", "WiFi + vision fusion, deep nets", "n/s", "n/s (not quoted)", "WiFi hardware needed"],
          ["[@sr]", "Review: vision HAR and falls", "review", "n/s", "No system"],
          ["[@iet]", "Review: deep-learning HAR", "review", "n/s", "No fall alerts"],
          ["[@hyb]", "Hybrid deep model, HAR + falls", "n/s", "n/s", "Abstract-level"],
          ["[@mub]", "Survey of fall principles", "review", "review", "No system"],
          ["[@kwolek]", "Depth maps + accelerometer", "own recordings", "n/s", "Extra sensors"],
          ["[@nunez]", "CNN on image sequences", "public falls", "n/s", "No alerting"],
          ["[@stgcn]", "Graph convolution on skeletons", "action data", "n/s", "No fall logic"],
          ["[@wifi]", "WiFi signatures for activity", "radio traces", "n/s", "Not vision"]]
    T1 = [[C(x) for x in row] for row in T1]
    P.table(T1, "Related work (n/s: not stated in what was read)", [0.13, 0.30, 0.17, 0.22, 0.18], size=6.2)
    para("Two design families recur. End-to-end video networks learn activity directly from pixels [@nunez] and need large labelled video "
         "collections and, for good speed, a GPU; skeleton-based methods first estimate joints and then reason on the geometry [@stgcn], which "
         "discards appearance, lowers the data needed for the second stage and makes a privacy-preserving display natural, because only "
         "joints need leave the camera. Fall detectors split the same way between threshold rules on body geometry and learned classifiers "
         "[@mub,igual]; rules are transparent and cheap but sensitive to camera placement, learned models need real falls, which are "
         "dangerous to record. CareWatch combines a learned classifier for activity with a rule-based detector for falls, so that a "
         "family can read why an alert fired, and keeps both light enough for a single CPU.")
    para("The data of this field are mostly still images or staged recordings. CareWatch uses three public Kaggle image sets, a CCTV "
         "fall-and-lying set under CC BY-NC-SA 4.0 [@cctv], a fall-detection set and a human-action set [@har], none of which contains "
         "walking or picking-up video; Section III states how that gap is handled.")
    para("The survey has its own limits. Authors, volumes and pages of the five works listed in the batch survey could not be retrieved, and "
         "reported figures come from the authors, not from replication, so the works are used to place this project, not as numbers to beat. "
         "The gap, as the batch survey states it, is that HAR research focuses on recognition accuracy, while fall detection and emergency "
         "response are rarely integrated into the same real-time system. CareWatch addresses that gap with an inspectable implementation and "
         "measures where it breaks.")

    # ---------------------------------------------------------------- III
    P.h1("III. Methodology")
    P.h2("A. Architecture and Main Flow")
    para("A camera source (webcam, phone IP-Webcam stream or video file) is read by a grabber thread that keeps only the newest frame. "
         "A monitor thread runs the pipeline and a FastAPI back end exposes 17 routes over six SQLite tables (users, contacts, settings, "
         "activity segments, alerts, warnings); a React interface polls the skeleton state (Fig. 1). A watchdog thread checks every 0.25 s for "
         "alerts whose countdown has expired and dispatches them. The main flow (Fig. 2) is: grab frame, enhance if dim, estimate pose, "
         "build the window features, classify, update the fall detector, record the timeline and, on a confirmed fall, start the countdown.")
    P.figure(FIG / "p_arch.png", "System architecture of CareWatch.", width=3.4)
    P.figure(FIG / "p_flow.png", "Main flow: from frame to alert.", width=3.4)
    P.h2("B. Data")
    para("Keypoints were extracted by YOLO11n-pose from 3,100 public images, giving 8,817 poses (lying 3,231, sitting 2,817, drinking 2,456, "
         "standing 313) of which 6,780 are for training and 2,037 for testing. CCTV and action images were split 75/25 per image with seed 42; "
         "the fall set keeps its own split. Every test window is built only from held-out images. Each image is processed three ways, "
         "normal, darkened (exposure ×0.18–0.35, gamma 1.5–2.2, sensor noise) and darkened then enhanced. Because the sources "
         "are still images, **walking and picking up have no real data**: a seeded sequence builder adds motion to real poses, that is sway for "
         "still postures, gait oscillation for walking, a forward bend with a hand to the floor for picking up and gravity-eased "
         "stand-to-floor transitions for falls. No clip recorded in the application was available (0 own-clip windows).")
    P.h2("C. Features and Classifier")
    para("Per frame, 57 values are computed: 34 torso-centred, size-normalised keypoint coordinates, 17 keypoint confidences, the torso angle "
         "from vertical, the box aspect ratio, the wrist-to-head distance, the knee angle and the hip-to-knee and wrist heights. A "
         "window of 20 frames (about 2 s) yields the mean and standard deviation of the 57 values plus nine motion features, 123 in total. "
         "A scikit-learn random forest [@rf] of 300 trees with balanced class weights was chosen because it trains in 31 s on a CPU, needs no "
         "feature scaling, works with 9,000 windows and is fast at inference; a deep sequence model would need far more real video. "
         "Output probabilities are exponentially smoothed and a timeline segment starts only after a label has held for 1 s.")
    para("Training builds 1,500 windows per class (9,000 in all) from the training poses of each variant; testing builds 300 windows per "
         "class (1,800) from held-out poses only. Standing has 287 training poses, sitting 2,087, lying 2,255 and drinking 1,711, so "
         "walking and picking up reuse the 287 standing poses as starting skeletons. Windows are generated with a fixed seed, so the "
         "evaluation is repeatable, but it is a single draw of a seeded generator, not a distribution over splits.")
    P.h2("D. Low-Light Handling and Fall Detection")
    para("If the mean grey level of a frame is below 80, the frame receives a 5×5 blur, a gamma of 0.5 and CLAHE [@clahe] with clip "
         "limit 1.5 before pose estimation. The blur-first order was chosen by measurement: on 159 darkened held-out images the person was "
         "found in 96% of frames with it, 94% with no enhancement and 89% with an earlier gamma-plus-CLAHE (clip 2.5) version. "
         "Training windows also hide the legs or an arm at random and drop up to 12% of keypoints.")
    para("The fall detector has three stages. With H the median upright body height over the last 15 s and y_c the body-centre height, the "
         "centre drop within a 1.2 s window is")
    P.eq("D = (y_{c}(t) − min y_{c}) / H", 1)
    para("An impact is declared when the posture is ‘down’ (torso more than 50° from vertical, a wide body box or classifier "
         "lying probability above 0.6) and either D > 0.35, or the torso tipped from below 30° at full standing height to above 60° "
         "with D > 0.15, which covers a wall camera where a person on the floor still spans image height. In the 3 s confirmation window the "
         "person must be down in at least 60% of frames and nearly still (centre speed below 0.35 body-heights per second); standing "
         "up for 1 s cancels. A person who disappears keeps the last posture, so a fall behind furniture is still confirmed. Confirmation "
         "starts a 20 s ‘I’m OK’ countdown (5–300 s configurable); if nobody presses the button, Telegram (photo) and "
         "Gmail messages go to every active contact and the per-contact result is stored. The expected impact-to-alert time is")
    P.eq("T = T_{conf} + T_{count} + T_{send}", 2)
    para("with T_send measured only when Telegram and Gmail keys are present.")
    P.h2("E. Privacy and Security")
    para("Privacy mode is on by default: the browser receives 17 keypoints and draws a skeleton, frames are never written to disk and the live "
         "frame route answers 404. Only the snapshot attached to a fall alert is saved. Accounts use bcrypt password hashes and signed "
         "bearer tokens, and every route except sign-in needs a valid token.")

    P.h2("F. Implementation and Alert Delivery")
    para("The monitor runs in a back-end thread, so monitoring continues with the browser closed, and a stored setting resumes it after a "
         "restart. The interface offers a live monitor with per-activity probabilities, an alerts history with per-contact delivery status "
         "and timings, contact and settings management, a daily report with time per activity and long-inactivity warnings (default 30 min "
         "without movement), and a model-performance screen. A Telegram message carries the snapshot and a short text naming the room and "
         "time; the email carries the same text with the snapshot attached. A failure on one channel or contact is recorded and never "
         "stops the others. Recording a consented keypoint-only clip from the application adds real sequences that the next training run "
         "uses automatically.")

    # ---------------------------------------------------------------- IV
    P.h1("IV. Results")
    P.h2("A. Test Conditions")
    para("The classifier was tested on 1,800 held-out windows (300 per class). The robustness study used 1,500 windows for each of four "
         "conditions: normal light, dimmed without enhancement, dimmed with the CareWatch enhancement and legs occluded. The fall study ran the real "
         "detector on 640 simulated 10 fps sequences built from real poses, 80 for each of three fall types (fast, slow collapse, legs hidden "
         "afterwards) and five non-fall types. A smoke test of 27 checks exercised the running application with a sample video. All runs are a single "
         "seed on the machine of Section I-A.")
    P.table([["Measure", "Result"],
             ["Test accuracy / macro-F1 (1,800 windows)", "86.89% / 86.75%"],
             ["Normal light (acc. / F1)", "86.27% / 86.17%"],
             ["Dim, no enhancement", "85.40% / 85.35%"],
             ["Dim + enhancement", "86.20% / 86.18%"],
             ["Legs occluded", "79.13% / 79.08%"],
             ["Person found: normal / dark / dark+enh.", "99.2% / 92.0% / 88.4%"],
             ["Fall sensitivity (157 of 240)", "65.42%"],
             ["Fall specificity (369 of 400)", "92.25%"],
             ["Impact-to-confirmation, mean / median / p95", "4.18 / 3.0 / 9.0 s"],
             ["Pose / classifier time", "29.6 ms / 12.4 ms"],
             ["Pipeline speed", "23.8 fps (7–15 live)"]],
            "Measured results", [0.62, 0.38], size=7)
    P.h2("B. Activity Recognition")
    para("Walking (F1 96.6%) and picking up (99.7%) score highest, but both are synthetic motion patterns and the figures say little about real "
         "walking. Standing (87.3%), lying (84.2%) and drinking (81.5%) follow; sitting is weakest (F1 71.3%, recall 69.0%), confused with standing (32 "
         "of 300), drinking (30) and lying (27). Only 11 standing poses were available for testing, so the standing figures are unreliable (confusion matrix in Fig. 3).")
    P.table([["Activity", "Precision", "Recall", "F1"],
             ["Walking", "0.946", "0.987", "0.966"],
             ["Standing", "0.854", "0.893", "0.873"],
             ["Sitting", "0.737", "0.690", "0.713"],
             ["Lying", "0.850", "0.833", "0.842"],
             ["Drinking", "0.821", "0.810", "0.815"],
             ["Picking up", "0.993", "1.000", "0.997"]],
            "Per-activity test results (300 windows each)", [0.40, 0.20, 0.20, 0.20], size=7)
    P.figure(FIG / "01_activity_confusion.png", "Confusion matrix on the 1,800 held-out windows (rows: true, columns: predicted).", width=3.0)
    para("Dimming costs little: accuracy 86.3% to 85.4% without enhancement. Enhancement restores it to 86.2% for the people the pose model finds, "
         "but it finds fewer of them in heavily darkened stills (92.0% to 88.4%), so the gain is not free. Hiding the legs is the harder "
         "case: accuracy drops to 79.1%, standing recall from 90.4% to 62.0% and sitting from 71.2% to 57.6%, while walking, lying and "
         "picking up hold (Figs. 4 and 5).")
    P.table([["Activity", "Normal", "Dim", "Dim + enh.", "Legs hidden"],
             ["Walking", "98.0", "99.6", "99.6", "98.0"],
             ["Standing", "90.4", "85.6", "84.8", "62.0"],
             ["Sitting", "71.2", "70.0", "74.0", "57.6"],
             ["Lying", "81.2", "77.6", "82.8", "79.2"],
             ["Drinking", "76.8", "79.6", "76.0", "78.0"],
             ["Picking up", "100", "100", "100", "100"],
             ["Overall", "86.3", "85.4", "86.2", "79.1"]],
            "Per-activity recall (%) by test condition", [0.28, 0.16, 0.16, 0.20, 0.20], size=7)
    para("Lying and drinking vary by a few points between conditions, which is within what a different seed could change; the large effects "
         "are the standing and sitting drops under occlusion. Because only the legs were hidden, the classes that depend on knee and hip "
         "geometry suffer most, which is what the feature design predicts: the knee angle and hip-to-knee height are the main sitting cues.")
    P.figure(FIG / "06_person_detection.png", "Share of images in which a person was found: normal, darkened, darkened and enhanced.", width=3.0)
    P.figure(FIG / "p_results.png", "Per-activity F1 (%) under the four test conditions.", width=3.4)
    P.h2("C. Fall Detection and Alert Latency")
    para("The detector caught 157 of 240 simulated falls (65.4%): 54 of 80 fast falls, 57 of 80 slow collapses and 46 of 80 with the legs hidden. "
         "It raised no alert for 80 walking or 80 standing sequences and one for picking up (79 of 80 correct), but did alert on 10 of "
         "80 sit-downs and 20 of 80 ‘sit then lie back’ cases, giving a specificity of 92.3% (31 false alarms in 400). The "
         "20 s countdown and the ‘I’m OK’ button exist to absorb such alarms. Confirmation took 4.18 s on average (median 3.0 s, "
         "95th percentile 9.0 s), so with a 20 s countdown the estimated impact-to-alert time is about 24.2 s before delivery. These "
         "sequences use real poses with synthetic motion; the sensitivity is a simulation result, not a clinical one, and 83 falls (34.6%) were missed.")
    para("In the live smoke test, a sample video built from still images ran at 15 fps, a fall was confirmed 3,149 ms after impact, the "
         "‘I’m OK’ button cancelled one alert and a second expired and was dispatched 5.2 s after detection (countdown set to 5 s). "
         "All 27 checks passed on the second attempt; the first failed at the frame-rate check because the pose model was still loading. "
         "No Telegram or Gmail keys were configured, so every alert was logged as undelivered: delivery code exists but real delivery "
         "time was not measured.")
    P.table([["Scenario (80 each)", "Fall?", "Alerts", "Correct"],
             ["Fast fall (0.3–0.6 s)", "yes", "54", "54"],
             ["Slow collapse (0.8–1.4 s)", "yes", "57", "57"],
             ["Fall, legs hidden", "yes", "46", "46"],
             ["Sit down", "no", "10", "70"],
             ["Sit, then lie back", "no", "20", "60"],
             ["Pick up object", "no", "1", "79"],
             ["Walking", "no", "0", "80"],
             ["Standing", "no", "0", "80"]],
            "Fall detector by scenario", [0.46, 0.14, 0.18, 0.22], size=7)
    P.figure(FIG / "p_screen_alert.png", "Live monitor: fall confirmed, ‘I’m OK’ countdown at 19 s.", width=3.4)
    P.figure(FIG / "p_screen_report.png", "Daily report from the sample-video run: time per activity.", width=3.4)
    P.h2("D. Comparison with the Base Paper")
    para("The base paper [@base] fuses WiFi and vision and targets recognition accuracy; CareWatch is vision-only, adds fall detection and alerting, "
         "and was evaluated on different, much smaller data with a different, simpler model. Neither accuracies nor tasks match, so no "
         "numeric comparison is made. What CareWatch adds is the closed loop from recognition to alert. What it lacks is the WiFi branch and "
         "any evaluation on the base paper's data.")
    P.h2("E. Objectives Against Outcomes")
    para("Recognising daily activities from video was met for six activities at 86.9% accuracy, with the walking and picking-up classes resting on "
         "synthetic motion. Robustness to low light was met to within one accuracy point; robustness to occlusion was only partly met (79.1% with "
         "the legs hidden). Real-time fall detection was met in function but at 65.4% simulated sensitivity. Automatic alerts to caregivers is "
         "implemented and exercised up to the dispatch step, but no message was delivered to a real service. Continuous monitoring works "
         "(a back-end thread, resume after restart, a daily report). Evaluation of accuracy and latency was done for the classifier and the "
         "detector; the alert-delivery latency is the one latency that was not measured. The confirmation window (3 s) and the countdown (20 s) "
         "were evaluated at their defaults only; they are configurable, but no sweep over them was run, so the trade between faster "
         "confirmation and more false alarms is not quantified.")
    P.figure(FIG / "07_latency_budget.png", "Latency budget from impact to alert (delivery time not measured).", width=3.0)
    P.h2("F. Failure Cases and Limits")
    para("Missed falls are concentrated in legs-hidden cases (46 of 80 caught) and when confirmation does not see enough stillness. Sitting "
         "down quickly and lying back on a sofa still triggers countdowns. The evaluation has no real recorded fall, no multi-person or multi-camera "
         "test, no night infrared test, no pytest suite, no multi-seed study and no measured delivery time. Walking and picking-up scores come "
         "from synthetic motion, and standing is tested on 11 poses.")

    P.h2("G. Threats to Validity")
    para("Four threats limit what the numbers mean. First, the test windows share image sources with the training windows at the level of the "
         "dataset, although never at the level of the image, so subject and background overlap may flatter accuracy. Second, the generated motion is "
         "produced by the same code family for training and testing, so the classifier may learn the generator’s patterns, which is "
         "most likely for walking and picking up. Third, the fall sequences start from clean upright skeletons and end in poses taken from "
         "people on the floor, a cleaner situation than a real home with furniture and partial views. Fourth, all runs use one seed and one "
         "machine, so no confidence intervals can be given. The honest reading is that the results show the pipeline works end to end and "
         "locate its weakest classes, not that it will reach these rates in a real home.")

    # ---------------------------------------------------------------- V
    P.h1("V. Conclusion and Future Scope")
    para("CareWatch achieved the integration the objectives asked for: continuous recognition of six activities, real-time fall confirmation, "
         "automatic alerting after a countdown, low-light and occlusion handling and a privacy-preserving interface, with the pose "
         "network and classifier running at about 24 frames per second on a CPU. The classifier reached 86.9% accuracy on held-out windows and "
         "the fall detector 65.4% sensitivity and 92.3% specificity on simulated sequences. The key finding is that occlusion hurts far more than "
         "darkness: hiding the legs costs 7 points of accuracy, dimming under one point.")
    para("The limits are equally clear. The motion data are synthetic, no real fall was recorded, the fall detector misses a third of "
         "simulated falls, and alert delivery to Telegram and Gmail is implemented but unverified. Future work: record consented real clips with "
         "the in-app recorder and retrain; test the detector on public fall videos and real recordings; add a sequence model over keypoints; "
         "measure delivery time with real keys; and support several people and cameras, SMS and an audible alarm.")
    P.references()
    P.d.core_properties.title = K.TITLE
    P.d.core_properties.author = "Batch B8"
    P.d.save(OUT)
    print("saved", OUT, "refs", len(ORDER))
    unused = [k for k in KEYS if k not in ORDER]
    print("unused keys:", unused)


if __name__ == "__main__":
    build()
