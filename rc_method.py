"""Chapter 6 content: methodology and software implementation (CareWatch).

Every number comes from docs/REPORT_FACTS.md and experiments/**/metrics.json; code listings are cut from the real source files.
"""
from __future__ import annotations

import json

from doc_common import CHARTS, DIAG, ROOT, eval_metrics, train_metrics

TM = train_metrics()
EM = eval_metrics()
COND = EM["activity"]["conditions"]
FALL = EM["fall"]
LAT = EM["latency"]
PDR = EM["activity"]["person_detection_rate"]


def src(path: str, start: int, end: int) -> str:
    """Real source lines (1-based, inclusive) from the project."""
    lines = (ROOT / path).read_text(encoding="utf-8").splitlines()
    return "\n".join(lines[start - 1:end])


def grab(path: str, marker: str, n: int) -> str:
    """`n` real source lines starting at the first line that contains `marker`."""
    lines = (ROOT / path).read_text(encoding="utf-8").splitlines()
    i = next(k for k, line in enumerate(lines) if marker in line)
    return "\n".join(lines[i:i + n])


def pct(x, nd=1):
    return f"{x:.{nd}f} %"


def fig(d, path, caption, width=5.0):
    """Insert a figure; skipped (with a console note) when the picture has not been generated yet."""
    if path.exists():
        d.figure(path, caption, width=width)
    else:
        print("MISSING FIGURE", path)


# ---------------------------------------------------------------------------------------------------------------- 6.1
def sec_method_overview(d):
    d.h2("Overall Methodology")
    d.paras(
        "CareWatch turns a camera stream into three outputs: what the person is doing, whether they have fallen, and a message to their family if they have and "
        "do not say they are fine. The method is a pipeline of small, separately testable steps. A frame is first checked for brightness and, if the room is dim, "
        "enhanced. A pretrained pose network (YOLO11n-pose) [7] finds the largest person and returns 17 COCO keypoints [8]. Everything after that works on "
        "keypoints, not on pixels, which is what makes the system privacy-friendly and light enough for a CPU. The keypoints of the last 20 frames (about two "
        "seconds) are turned into a 123-value feature vector and classified by a RandomForest [10] into six activities, and the output is smoothed over time. "
        "In parallel a rule-based detector watches the same keypoints for a rapid drop to the floor followed by stillness.",
        "The design is a deliberate departure from the base paper. WiViHAR [1] fuses WiFi channel information with camera images in a deep network to make activity "
        "recognition robust to lighting and occlusion. CareWatch keeps the idea that robustness to dim light and partial occlusion is the goal, but pursues it "
        "with a different, cheaper route: low-light enhancement before pose estimation, training on darkened and occluded copies of the data, and a classifier "
        "that sees only body geometry. It then goes beyond the base paper's scope by adding fall detection and an emergency alert chain, which the literature "
        "survey identified as the gap between recognition research and a usable safety system.")
    d.h3("Steps of the method")
    d.numbered([
        "**Capture.** An OpenCV grabber thread reads a webcam, a phone IP-camera stream or a video file and keeps only the newest frame.",
        "**Enhance.** If the mean grey level is below 80 (or the setting is *always on*), the frame is blurred lightly, brightened by a gamma curve and "
        "equalised by CLAHE [12] on the lightness channel.",
        "**Pose.** YOLO11n-pose runs on the CPU at 480 pixels; the largest detected person with at least five visible keypoints is tracked.",
        "**Features.** Each frame becomes a 57-value posture vector; a window of 20 frames becomes a 123-value vector of means, standard deviations and motion.",
        "**Classify.** A RandomForest outputs probabilities for walking, standing, sitting, lying, drinking and picking up; the output is exponentially smoothed.",
        "**Timeline.** A label that holds for one second starts a new activity segment, stored in SQLite; no person for 1.5 s is recorded as *away*.",
        "**Fall logic.** A three-state detector (normal, possible fall, confirmed) applies the impact, confirmation and recovery rules.",
        "**Countdown.** A confirmed fall creates a pending alert with a 20 s deadline and a snapshot; the caregiver can press 'I'm OK'.",
        "**Dispatch.** When the deadline passes, Telegram and email messages go to every active contact and the per-contact results are stored.",
        "**Report.** The daily report, the inactivity warnings and the evaluation screens read the stored data and the metrics files."])
    d.figure(DIAG / "02_high_level_workflow.png", "High-level workflow of the method", width=4.8, max_h=3.4) if (DIAG / "02_high_level_workflow.png").exists() else None


# ---------------------------------------------------------------------------------------------------------------- 6.2
def sec_dataset(d):
    d.h2("Dataset")
    d.paras(
        "No public dataset contains home video with all six activities and falls under the licence conditions needed here, and no video was recorded for this "
        "project. CareWatch therefore starts from three public **image** datasets, extracts keypoints from each image with the same pose network used at runtime, "
        "and builds activity windows from those real poses. The sources, licences and sizes are in the next table.")
    d.table([["Source", "Licence", "Used for", "Size"],
             ["CCTV Incident Dataset - Fall and Lying Down [31]", "CC BY-NC-SA 4.0", "Lying and standing, CCTV-style views", "111 images"],
             ["Fall Detection Dataset [32]", "As listed on Kaggle", "Fallen, walking and sitting, train and validation", "485 images"],
             ["Human Action Recognition (HAR) [33]", "As listed on Kaggle", "Drinking, sitting and sleeping (mapped to lying)", "2,520 images (900-image sample committed)"],
             ["Own clips (in-app recorder)", "Recorded with consent", "Real keypoint sequences", "0 clips recorded"],
             ["Sample video `demo_fall.mp4`", "Derived, sample data", "Smoke test and screenshots: 5 s standing, 15 s fallen", "20 s"]],
            "Data sources", widths=[0.32, 0.17, 0.33, 0.18], font=9)
    d.paras(
        "Running YOLO11n-pose on the three sources, on normal, darkened and darkened-and-enhanced copies of every image, produced **8,817 poses**: 3,231 lying, "
        "2,817 sitting, 2,456 drinking and 313 standing. They come from the HAR images (7,039 poses), the fall dataset (1,323) and the CCTV dataset (455). Of these, "
        "6,780 are in the training split and 2,037 in the test split. The label mapping is: CCTV *laying* to lying and *standing* to standing; Fall Detection *fall* "
        "to lying, *walking* to standing (an upright pose) and *sitting* to sitting; HAR *drinking* to drinking, *sitting* to sitting and *sleeping* to lying. The "
        "fall dataset keeps its own train and validation split; the CCTV and HAR images are split 75/25 per image with seed 42, and every test window is built "
        "only from held-out images.",
        "**Two classes have no real source.** The public data are still images, so there is no real walking or picking-up video. The seeded sequence builder "
        "(`ml/sequences.py`) therefore takes real extracted poses and adds motion: a small sway for still postures, a gait oscillation with translation across or "
        "towards the camera for walking, a forward bend with a hand to the floor for picking up, and gravity-eased transitions from standing to the floor for the "
        "fall evaluation. The generator is deterministic and comes only from the committed code. Because walking and picking up are generated patterns, the very "
        "high scores they reach (97 to 99 % F1) say that the classifier recognises the generator's motion, not that it recognises real walking; this is "
        "stated again in the results and limitations.",
        "The standing class is small: 313 poses in all and only **11 in the test split** (287 in training). Standing and sitting are consequently the weakest "
        "classes, especially when the legs are hidden. These dataset sizes (about 3,100 source images) are modest compared with what the abstract's call for 'a "
        "larger, more diverse dataset' implies, and the gap is listed among the limitations.")


# ---------------------------------------------------------------------------------------------------------------- 6.3
def sec_preprocessing(d):
    d.h2("Preprocessing and Feature Engineering")
    d.h3("Low-light enhancement")
    d.p("A frame whose mean grey level is below 80 is treated as dim. The enhancement is a light 5 x 5 Gaussian blur, a gamma lift with gamma = 0.5, and CLAHE with clip "
        "limit 1.5 on the L channel of the LAB image. The order was chosen by measurement: on 159 held-out images, darkened, the pose model found the person in 96 % "
        "of the frames with blur first, in 94 % with no enhancement and in only 89 % with the first version (gamma plus CLAHE with clip 2.5), which amplified "
        "sensor noise. The listing shows the function.")
    d.code(grab("backend/app/services/pose.py", "def enhance", 14), "services/pose.py: low-light enhancement")
    d.h3("Simulated degradations for training")
    d.p("Every training image is used three ways: normal, *dark* (exposure multiplied by 0.18 to 0.35, gamma 1.5 to 2.2, plus Gaussian sensor noise), and *dark "
        "enhanced*, which is the dark copy passed through the runtime enhancement. Poses from all three go into training, so the classifier has seen the pose "
        "errors that dim light causes. For occlusion, training windows randomly hide the legs or one arm and drop up to 12 % of the keypoints.")
    d.h3("Body geometry and per-frame features")
    d.p("Keypoints with confidence above 0.3 count as visible. The body centre is the mean of the visible shoulder and hip keypoints, the scale is the larger side "
        "of the keypoint bounding box, and the torso angle is measured from the vertical between the mid-shoulder and mid-hip points. The 57 per-frame values are "
        "34 centred and scaled coordinates, 17 visibility flags and six posture values: torso angle, box aspect, wrist-to-head distance (for drinking), mean knee "
        "angle (for sitting), hip-to-knee height and wrist height relative to the hip (for picking up).")
    d.code(grab("backend/app/services/features.py", "def body_geometry", 21), "services/features.py: body geometry")
    d.h3("Window features")
    d.p("A window holds 20 frames. The window vector is the mean and standard deviation of the 57 frame values (114 values) followed by nine motion values: mean and "
        "maximum body-centre speed, mean horizontal and vertical speed, vertical displacement, wrist speed and leg speed relative to the body, the range of the "
        "torso angle, and the fraction of frames in which a person was visible. All speeds are in body sizes per second, so they do not depend on the distance "
        "from the camera. A window with fewer than three usable frames returns nothing.")


# ---------------------------------------------------------------------------------------------------------------- 6.4
def sec_algorithm_choice(d):
    d.h2("Algorithm Choice and Justification")
    d.p("The table compares the main options considered for each part of the pipeline and the reason for the choice made. The comparisons are reasoned from "
        "the project's constraints (CPU only, small data, explainability, privacy); only the chosen options were implemented and measured.")
    d.table([["Part", "Chosen", "Alternatives considered", "Reason"],
             ["Person and keypoints", "YOLO11n-pose, pretrained [7]", "OpenPose [9]; training a pose model", "One network gives box and 17 keypoints in 29.6 ms per frame on a CPU; no pose training data needed; COCO-17 format [8]"],
             ["Activity classifier", "RandomForest, 300 trees [10]", "ST-GCN [13]; CNN-LSTM on raw frames; two-stream and 3D CNNs [22], [23]", "About 3,100 source images and 9,000 generated windows are too few for a deep sequence model; trains in 30.7 s; 12.4 ms per window; feature importance can be inspected"],
             ["Fall detection", "Rules on keypoint geometry with a confirmation window", "Learned fall classifier; wearable accelerometer [16]", "No real fall video to train on; thresholds are explainable to a caregiver; the window and countdown give a human a chance to veto"],
             ["Low light", "Blur, gamma and mild CLAHE [12], plus training on darkened data", "Low-light enhancement networks; infrared camera", "Runs on a CPU in milliseconds and was measured to improve person detection over the stronger variant"],
             ["Alert channels", "Telegram Bot API [29], Gmail SMTP [28]", "SMS gateway; push notifications", "Free, scriptable, supports a photo; SMS needs a paid gateway and was left out"],
             ["Modality", "Camera only", "WiFi plus camera as in WiViHAR [1]; wearables", "Needs no special hardware or worn device; WiFi sensing needs channel-state access that ordinary PCs and routers do not give [24]"]],
            "Algorithm choices", widths=[0.15, 0.20, 0.25, 0.40], font=8.5)
    d.paras(
        "The central trade-off is between a deep model, which the abstract hopes for, and a shallow model that is honest about its small data. A deep sequence "
        "model trained on a few thousand poses, most of them made from still images, would be likely to learn the generator and the datasets' quirks rather than "
        "movement. The RandomForest on engineered geometry is easier to defend, and the deep-learning part of the system, the pose network, is pretrained on a large "
        "dataset by its authors. The price is that the classifier cannot learn motion patterns that the 123 features do not describe.",
        "A RandomForest also suits the evaluation that follows: it needs no feature scaling, handles the mixed ranges of angles and ratios, and its probability "
        "output is used both for the live bars on the monitor and, through the *lying* probability, as one input to the fall detector.")


# ---------------------------------------------------------------------------------------------------------------- 6.5
def _eq(d, num, text):
    d.p(f"({num})   {text}", indent=0.4, line=1.25, space_after=3)


def sec_math(d):
    d.h2("Mathematical Formulation")
    d.p("The formulas below are the ones the code evaluates, written in the notation of the next table.")
    d.table([["Symbol", "Meaning"],
             ["k_i = (x_i, y_i, c_i)", "Keypoint i of the 17 COCO keypoints in pixels with confidence c_i; visible if c_i > 0.3"],
             ["c, s", "Body centre (mean of visible shoulders and hips) and body scale = max(width, height) of the keypoint box"],
             ["theta, a", "Torso angle from the vertical in degrees (0 upright, 90 horizontal); box aspect a = h / (w + h)"],
             ["H", "Upright body height: median keypoint-box height over frames judged upright in the last 15 s"],
             ["D, v", "Drop ratio of the body centre and its speed after impact, in body heights and body heights per second"],
             ["tau_c, T_c", "Confirmation window (3 s default) and countdown (20 s default)"]],
            "Notation", widths=[0.24, 0.76], font=9.5)
    d.h3("Normalised keypoints and torso angle")
    _eq(d, 1, "x̂_i = ((x_i - c) / s) · v_i,   v_i = 1 if c_i > 0.3 else 0")
    _eq(d, 2, "theta = degrees( atan2( |Δx|, -Δy ) ),   (Δx, Δy) = mid-shoulder - mid-hip,  0 <= theta <= 180")
    _eq(d, 3, "phi_knee = arccos( (u · w) / (|u| |w|) ),   u = hip - knee,  w = ankle - knee")
    d.p("Equation (1) gives the 34 position values and makes them independent of where the person stands and how large they appear. Equation (2) is the "
        "torso angle used by the fall rules and as a feature; when shoulders or hips are not visible the angle is set to 90 degrees if the box is wider than tall and 0 "
        "otherwise. Equation (3) is the knee angle, averaged over the visible legs, divided by 180 and used as a sitting cue.")
    d.h3("Window features and classifier")
    _eq(d, 4, "f = [ mean_t F_t ,  std_t F_t ,  m ] ∈ R^123,   F_t ∈ R^57,  m ∈ R^9")
    _eq(d, 5, "speed_t = |c_t - c_(t-1)| / (s · Δt),   P(class | f) = (1/B) Σ_b P_b(class | f),  B = 300")
    _eq(d, 6, "p̃_t = 0.6 · p̃_(t-1) + 0.4 · p_t,   label = argmax p̃_t,   confidence = max p̃_t")
    d.p("The window vector (4) is 57 means, 57 standard deviations and nine motion values. Equation (5) gives the body speed in body sizes per second and the "
        "forest's probability as the average of its 300 trees. Equation (6) is the exponential smoothing applied to the probabilities before the label is read; it "
        "damps one-frame errors at the cost of a short lag. The trees use `min_samples_leaf = 2` and `class_weight = balanced_subsample`.")
    d.h3("Low-light enhancement")
    _eq(d, 7, "if mean_grey(I) < 80:   I' = CLAHE_L( LUT_γ( Blur_5x5(I) ) ),   LUT_γ(i) = 255 · (i / 255)^γ,  γ = 0.5,  clip = 1.5,  tiles 8 x 8")
    d.h3("Fall detection")
    _eq(d, 8, "down = (theta > 50) or (a < 0.4) or (p_lying > 0.6);     up = (theta < 30) and (a > 0.45) and (p_lying < 0.5)")
    _eq(d, 9, "D = ( cy_t - min_(τ ∈ [t-1.2 s, t]) cy_τ ) / H")
    _eq(d, 10, "impact  <=>  down  and  ( D > 0.35   or   ( tipped and D > 0.15 ) ),   tipped = ( theta_t > 60  and  ∃ frame in window with theta < 30 and height > 0.85 H )")
    _eq(d, 11, "v = ( Σ |c_j - c_(j-1)| ) / H / (t_last - t_first),   confirmed  <=>  elapsed >= tau_c  and  frac_down >= 0.6  and  ( v < 0.35  or  elapsed >= 3 tau_c )")
    d.p("Equation (8) classifies each frame as down or up. Equation (9) is the vertical drop of the body centre inside the last 1.2 s, normalised by the person's "
        "own upright height so that it does not depend on camera distance. Equation (10) is the impact test: either a clear drop of more than 0.35 body heights, or, "
        "for a wall camera in which a person on the floor still spans much of the image height, a torso that swung from upright to near-horizontal with a drop of "
        "at least 0.15, but only from a full standing height, so that sitting down on a sofa and leaning back is not a fall. Equation (11) is the confirmation "
        "rule: after the window the person must have been down in at least 60 % of the frames and nearly still (below 0.35 body heights per second); someone "
        "who is struggling on the floor is still confirmed after three windows (9 s). The fall is cancelled if the person is upright for one second or is down in "
        "fewer than 30 % of the frames, and after a confirmation the detector re-arms only after five seconds of upright posture.")
    d.h3("Inactivity and evaluation measures")
    _eq(d, 12, "m_t = mean_(i visible in both frames) |k_i,t - k_i,(t-1)| / median(s),   timer resets if m_t > 0.02;  warning if idle >= threshold (30 min default)")
    _eq(d, 13, "Sensitivity = TP / (TP + FN),   Specificity = TN / (TN + FP),   F1_c = 2 P_c R_c / (P_c + R_c),   macro-F1 = mean_c F1_c")
    _eq(d, 14, "L_alert = L_confirm + T_c + L_dispatch")
    d.p("Equation (12) is the movement measure behind the long-inactivity warning. Equation (13) gives the definitions used in the evaluation: for falls, "
        "a positive is a simulated fall sequence and a *detection* is an alert raised for it; for activities, the per-class precision P_c, recall R_c and F1. "
        "Equation (14) is the end-to-end time from impact to message: the confirmation latency, the countdown and the delivery time. Only the first two terms "
        "were measured in this project (mean 4.18 s and the configured 20 s); the delivery time could not be measured because no channel was configured with real "
        "credentials.")


# ---------------------------------------------------------------------------------------------------------------- 6.6
def sec_model_training(d):
    d.h2("Model Architecture and Training")
    pc = TM["per_class"]
    d.p("The pose network is used as released by Ultralytics (YOLO11n-pose, 6.3 MB, version 8.3.61 of the package) and is **not** retrained. Only the activity "
        "classifier is trained. The configuration is listed in the next table; the training script is `ml/train.py` and the seed is 42 throughout.")
    d.table([["Item", "Value"],
             ["Model", "scikit-learn RandomForestClassifier, 300 trees, min_samples_leaf 2, class_weight balanced_subsample"],
             ["Input", "123-value window vector from 20 frames of YOLO11n-pose keypoints"],
             ["Classes", "walking, standing, sitting, lying, drinking, picking_up"],
             ["Training windows", f"{TM['train_windows']:,} (1,500 per class) built from the training split of poses in all light variants"],
             ["Own-clip windows", f"{TM['own_clip_train_windows']} (no clips have been recorded)"],
             ["Base poses (train)", "standing 287, sitting 2,087, lying 2,255, drinking 1,711"],
             ["Test windows", f"{TM['test_windows']:,} (300 per class) from held-out images, normal light"],
             ["Training time", f"{TM['train_seconds']} s on the CPU"],
             ["Saved to", "`models/activity_rf.joblib` (about 19 MB); metrics to `experiments/metrics.json`"]],
            "Training configuration", widths=[0.24, 0.76], font=9.5)
    d.p(f"On the 1,800 held-out test windows the classifier reaches an accuracy of **{TM['test_accuracy'] * 100:.2f} %** and a macro-F1 of **{TM['macro_f1'] * 100:.2f} %**. "
        f"Walking ({pc['walking']['f1-score'] * 100:.1f} % F1) and picking up ({pc['picking_up']['f1-score'] * 100:.1f} %) are almost perfect because they are generated "
        f"motion patterns; sitting ({pc['sitting']['f1-score'] * 100:.1f} %) is the weakest, with 32 windows mistaken for standing, 30 for drinking and 27 for lying. The full "
        "confusion matrix and the robustness conditions are in Chapter 8.")
    fig(d, CHARTS / "01_activity_confusion.png", "Confusion matrix of the activity classifier on 1,800 held-out windows", width=4.4)
    d.p("Training uses no validation set for tuning: the hyper-parameters were set once and not searched, so the test figures are not tuned to the test split. "
        "A single seed was run; no multi-seed study was done, so the variance of the accuracy is not known.")


# ---------------------------------------------------------------------------------------------------------------- 6.7
def sec_app_arch(d):
    d.h2("Application Architecture")
    d.paras(
        "The application is a FastAPI service (port 8208) and a React single-page app built with Vite (port 5208). The service has five route modules and seven "
        "service modules. At start-up it creates the tables, creates the demo user if missing, starts the alert watchdog thread and, if the `monitor_running` "
        "setting is true, restarts monitoring in a background thread. Cross-origin requests are allowed only from the two local front-end origins.",
        "**Threads.** Three kinds of background thread run next to the web server: the grabber (one per camera, reading frames), the monitor loop (pose, "
        "recognition, fall logic, persistence) and the alert watchdog. The monitor loop publishes a state dictionary under a lock; `/api/monitor/state` returns "
        "a copy of it together with the pending alert, and the front end polls it. Pose inference is serialised by a lock, so even if two monitors were started "
        "they could not run the model at the same time.",
        "**Persistence rhythm.** The current activity segment is written to the database when it starts and refreshed every five seconds, so a crash loses at most five "
        "seconds of timeline. Inactivity warnings are opened when the idle time passes the threshold and closed when movement resumes. When a video file ends, the "
        "monitor stops and clears `monitor_running`; for a live camera, an unrecoverable read failure (50 consecutive failed reads) ends monitoring the same way.",
        "**Front end.** A `MonitorProvider` polls the state and shares it with all screens, so the countdown dialog works anywhere in the app. Pages are loaded "
        "lazily; the skeleton view draws the 17 keypoints and 14 bones on a canvas. The production build is a static bundle that could be served by any web "
        "server; during development Vite serves it on port 5208.")
    d.figure(DIAG / "01_system_architecture.png", "Architecture of the application (see Chapter 5)", width=6.0, max_h=3.4) if (DIAG / "01_system_architecture.png").exists() else None


# ---------------------------------------------------------------------------------------------------------------- 6.8
def sec_walkthrough(d):
    d.h2("Key Code Walkthroughs")
    d.p("Five fragments of the real source carry the behaviour measured in the later chapters. They are reproduced exactly; comments are the authors' own.")
    d.h3("Impact detection")
    d.code(grab("backend/app/services/fall.py", "H = self.body_height(max(", 11), "services/fall.py: impact test in the normal state")
    d.p("The fragment implements equations (9) and (10). `H` falls back to the largest recent box scale until the detector has seen an upright person. The "
        "`tipped` condition requires that one frame in the last 1.2 s had an upright torso at more than 85 % of the standing height, which is what excludes sitting "
        "down and lying back. The returned event carries the drop ratio, and the state moves to `possible_fall`.")
    d.h3("Confirmation")
    d.code(grab("backend/app/services/fall.py", "recent = [a for a in self.after", 14), "services/fall.py: confirmation of the fall")
    d.p("After the window the detector looks only at the frames of the last `confirm_seconds`. The speed is the path length of the body centre divided by the "
        "upright height and by the elapsed time, which is equation (11). A hidden person (`g is None`) is recorded with the last known posture, so a fall behind "
        "furniture is still confirmed; this is the logic behind the 46 of 80 alerts in the legs-occluded fall scenario.")
    d.h3("Activity smoothing")
    d.code(grab("backend/app/services/activity.py", "p = self.model.predict_proba", 6), "services/activity.py: probability smoothing")
    d.p("Equation (6) in four lines. The first window after a start has no history and is taken as it is; `no_person` is returned if nobody was seen for 1.5 s, which "
        "also clears the smoothing state.")
    d.h3("Alert dispatch")
    d.code(grab("backend/app/services/alerts.py", "for c in contacts:", 12), "services/alerts.py: per-contact delivery")
    d.p("Each contact is attempted on each channel they have; a channel that is not configured does not raise an error but records `ok: false` with an explanation, so "
        "the alerts screen can tell the caregiver exactly why nothing was delivered. The alert becomes `sent` if at least one delivery succeeded, otherwise `undelivered`.")
    d.h3("Watchdog")
    d.code(grab("backend/app/services/alerts.py", "due = db.query(Alert)", 7), "services/alerts.py: the countdown watchdog")
    d.p("Pending alerts whose deadline has passed are marked `sending` inside one transaction before dispatch starts, so a second poll 0.25 s later cannot "
        "send the same alert twice. Pressing 'I'm OK' changes the status to `cancelled` before the deadline, and the watchdog's query then no longer finds it.")


# ---------------------------------------------------------------------------------------------------------------- 6.9
API_ROWS = [
    ["POST", "/api/auth/register", "Public", "Create an account; validates name, email and a password of at least 6 characters; returns a token"],
    ["POST", "/api/auth/login", "Public", "Check the bcrypt hash; returns a token valid for 7 days; 401 on a wrong password"],
    ["GET", "/api/auth/me", "Signed in", "Current user"],
    ["POST", "/api/monitor/start", "Signed in", "Open the camera source (default from settings) and start the monitor thread; 400 if the source cannot be opened"],
    ["POST", "/api/monitor/stop", "Signed in", "Stop monitoring and clear the resume flag"],
    ["GET", "/api/monitor/state", "Signed in", "Keypoints, activity, probabilities, fall state, fps, brightness, enhancement flag, inactivity time, pending alert"],
    ["GET", "/api/monitor/frame.jpg", "Signed in", "Live annotated frame; 404 while privacy mode is on"],
    ["POST", "/api/monitor/record", "Signed in", "Record a 2-30 s keypoint-only training clip with a label"],
    ["GET", "/api/alerts", "Signed in", "Alert history with status, timings, per-contact delivery"],
    ["POST", "/api/alerts/{id}/ok", "Signed in", "'I'm OK': cancel a pending alert; 400 if it is no longer pending"],
    ["POST", "/api/alerts/test", "Signed in", "Send a test alert to all active contacts"],
    ["GET", "/api/alerts/{id}/snapshot", "Signed in", "Snapshot JPEG of a fall alert; 404 if none"],
    ["GET", "/api/contacts", "Signed in", "List emergency contacts"],
    ["POST/PUT/DELETE", "/api/contacts[/{id}]", "Signed in", "Create, edit, delete; needs a name and an email or a Telegram chat ID"],
    ["GET", "/api/telegram/chats", "Signed in", "Chats that messaged the bot recently, to find chat IDs"],
    ["GET/PUT", "/api/settings", "Signed in", "Read or update settings; PUT validates ranges (countdown 5-300, confirmation 1-30, inactivity 0.5-720)"],
    ["GET", "/api/reports/daily, /api/reports/days", "Signed in", "Time per activity, timeline, inactivity warnings and falls for a day; days that have data"],
    ["GET", "/api/metrics", "Signed in", "Training metrics, evaluation metrics and live alert metrics"],
    ["GET", "/api/health", "Public", "Backend status and whether monitoring is running"],
]


def sec_api(d):
    d.h2("API Design")
    d.paras(
        "The API is a set of JSON routes under `/api`, served by FastAPI [30]. Request bodies are validated by Pydantic models, which return HTTP 422 for a "
        "missing or mistyped field; the routes add domain checks of their own, such as the valid ranges of the settings and the rule that a contact must have an "
        "email or a Telegram chat ID. Authentication is a bearer token in the `Authorization` header; the snapshot route also accepts `?token=` because an `<img>` "
        "tag cannot send headers. A missing, forged or expired token gives 401. The interactive documentation generated by FastAPI is served at `/docs`.")
    d.table([["Method", "Path", "Access", "Purpose"]] + API_ROWS, "API operations", widths=[0.14, 0.27, 0.11, 0.48], font=8.5)
    d.p("A note on authorisation: every signed-in user has the same rights and sees the same monitor, contacts and alerts. There are no roles and no per-user "
        "data, because CareWatch monitors one room for one household. A deployment for several households would need a tenant column on the contacts, "
        "settings, timeline and alert tables.")


# ---------------------------------------------------------------------------------------------------------------- 6.10
def sec_security(d):
    d.h2("Security, Privacy and Error Handling")
    d.table([["Concern", "Measure"],
             ["Passwords", "Hashed with bcrypt [27] with a per-password salt; the hash is never returned by the API"],
             ["Sessions", "HS256 JSON Web Tokens [26] with a 7-day expiry; the secret comes from `JWT_SECRET` in `.env`; an invalid or expired token gives 401"],
             ["Input validation", "Pydantic bodies; range checks on settings (400); contact needs a name and a channel (400); `low_light` limited to auto, on, off; `monitor_running` cannot be set through the settings route"],
             ["Camera privacy", "Privacy mode is on by default: the browser receives 17 keypoints only and `frame.jpg` answers 404; frames are never written to disk; only the alert snapshot (`data/snapshots/`, git-ignored) and keypoint-only clips are stored"],
             ["Secrets", "Telegram token and SMTP credentials are read from `.env` (git-ignored in normal use); the settings route reports only whether each channel is configured, never the value"],
             ["Cross-origin", "CORS limited to `http://localhost:5208` and `http://127.0.0.1:5208`"],
             ["Database", "SQLAlchemy ORM with bound parameters, so there is no string-built SQL"],
             ["Alert reliability", "Each channel failure is caught and stored per contact; the dispatcher never raises; the watchdog marks an alert `sending` before dispatch to prevent double sends"],
             ["Monitor resilience", "An exception in the monitor loop is caught and shown on the Live monitor as 'Monitoring stopped: ...'; a failed alert write sets an error string and monitoring continues; a missing activity model gives a clear instruction to run `ml/train.py`"]],
            "Security, privacy and error handling", widths=[0.2, 0.8], font=9.5)
    d.p("Three weaknesses are known. The demo account's credentials are in the documentation and the default `JWT_SECRET` in `.env.example` is a placeholder "
        "that must be changed for any real use. There is no rate limit on login attempts. And the Telegram and SMTP code paths have **never delivered a real message "
        "in this project**, because no bot token or app password was configured; the failure handling is exercised, the success path is not.")


# ---------------------------------------------------------------------------------------------------------------- 6.11
def sec_install(d):
    d.h2("Installation and Execution")
    d.p("The target is Windows 10 or 11 with Python 3.11, Node.js 18 or later and Git; a webcam or a phone running an IP-camera app is optional because a sample "
        "video is included. The software used in this project is listed in the table.")
    d.table([["Component", "Version used"],
             ["Python", "3.11.9"],
             ["Ultralytics (YOLO11n-pose)", "8.3.61"],
             ["scikit-learn", "1.6.1"],
             ["FastAPI / SQLAlchemy / PyJWT / bcrypt", "0.115.6 / 2.0.36 / 2.10.1 / 4.2.1"],
             ["OpenCV", "4.10.0.84"],
             ["Node.js / React / Vite", "Node 24, React and Vite as pinned in `frontend/package.json`"]],
            "Software versions", widths=[0.5, 0.5], font=9.5)
    d.numbered([
        "Run `setup.bat` once: it creates `venv`, installs the CPU build of PyTorch and the packages in `requirements.txt`, and runs `npm install` (5 to 10 minutes).",
        "Fill in `TELEGRAM_BOT_TOKEN`, `SMTP_USER` and `SMTP_PASSWORD` in `.env` if real alerts are wanted (see `docs/ALERTS_SETUP_WARNING.md`).",
        "Run `run.bat`: it starts the back end on port 8208 and the front end on port 5208 and opens the browser at `http://localhost:5208`.",
        "Sign in with the demo account `demo@carewatch.app` / `CareWatch123`, or register.",
        "On *Contacts and settings* add contacts; on *Live monitor* enter the camera source (`0` for the webcam, a phone URL, or the full path of `data\\sample\\demo_fall.mp4`) and press *Start monitoring*. The first start can take several seconds while the pose model loads.",
        "To retrain: `python scripts\\download_data.py`, `python ml\\extract_keypoints.py` (15 to 30 minutes on a CPU), `python ml\\train.py` and `python ml\\eval.py`.",
        "To check the whole system, run `python scripts\\smoke_test.py` with the back end running; it ends with `SMOKE TEST PASSED`."])
    d.p("Experience from this project: the very first **Start monitoring** after the back end starts may report 0 frames per second for a few seconds because the pose "
        "model is still loading; the smoke test failed once for this reason and passed on the second run (Chapter 7).")
