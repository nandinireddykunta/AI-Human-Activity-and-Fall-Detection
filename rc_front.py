"""Front-matter content for the CareWatch documents: abbreviations, the abstract, the keywords and the novelty section.

Every figure comes from docs/REPORT_FACTS.md and experiments/**/metrics.json. References are numbered as in doc_common.REFERENCES.
"""
from __future__ import annotations

ABBREVIATIONS = [
    ("AI", "Artificial Intelligence"), ("API", "Application Programming Interface"), ("bcrypt", "Adaptive password-hashing function"),
    ("CCTV", "Closed-Circuit Television"), ("CLAHE", "Contrast-Limited Adaptive Histogram Equalisation"), ("CNN", "Convolutional Neural Network"),
    ("COCO", "Common Objects in Context"), ("CORS", "Cross-Origin Resource Sharing"), ("CPU", "Central Processing Unit"),
    ("CSI", "Channel State Information (WiFi)"), ("DFD", "Data-Flow Diagram"), ("ER", "Entity-Relationship"), ("F1", "Harmonic mean of precision and recall"),
    ("FK", "Foreign Key"), ("FN", "False Negative"), ("FP", "False Positive"), ("fps", "Frames per second"), ("GPU", "Graphics Processing Unit"),
    ("HAR", "Human Activity Recognition"), ("HTTP", "Hypertext Transfer Protocol"), ("JSON", "JavaScript Object Notation"),
    ("JWT", "JSON Web Token"), ("LSTM", "Long Short-Term Memory"), ("ML", "Machine Learning"), ("ORM", "Object-Relational Mapping"),
    ("REST", "Representational State Transfer"), ("RF", "Random Forest"), ("SMTP", "Simple Mail Transfer Protocol"), ("SMS", "Short Message Service"),
    ("SPA", "Single-Page Application"), ("SQL", "Structured Query Language"), ("TN", "True Negative"), ("TP", "True Positive"),
    ("UI", "User Interface"), ("UML", "Unified Modeling Language"), ("YOLO", "You Only Look Once"),
]

ABSTRACT = [
    "Falls are a leading cause of injury among elderly people who live alone, and most activity-recognition research stops at "
    "recognising what a person is doing: it is trained on small, controlled datasets, loses accuracy in low light or when the body is "
    "partly hidden, and does not call for help. The base paper (WiViHAR, IEEE Transactions on Human-Machine Systems, 2026) improves "
    "activity recognition under lighting change and occlusion with deep networks and multimodal fusion of WiFi and vision; it does "
    "not describe an emergency-alert pipeline.",
    "This project builds CareWatch, a privacy-first monitoring application that runs on one CPU. A webcam, a phone used as a network "
    "camera, or a video file feeds YOLO11n-pose, which finds 17 body keypoints per frame; a 20-frame window is turned into 123 features "
    "and classified by a 300-tree Random Forest into walking, standing, sitting, lying, drinking water and picking up objects. A "
    "rule-based fall detector looks for a rapid drop followed by stillness inside a 3 s confirmation window, then opens a 20 s "
    "'I'm OK' countdown; if nobody answers, a Telegram photo and an e-mail are sent to the family contacts. Automatic gamma and "
    "CLAHE enhancement handles dim rooms, privacy mode shows only a skeleton, and a daily report lists time per activity and long "
    "inactivity. The stack is FastAPI, SQLite, React and Vite.",
    "On held-out images the classifier reaches 86.89% test accuracy and 86.75% macro-F1 (1,800 windows); accuracy is 86.27% in normal "
    "light, 85.40% in dim light without enhancement, 86.20% with it, and 79.13% with the legs hidden. On 640 simulated fall and "
    "non-fall sequences the detector catches 65.42% of falls (157 of 240) and ignores 92.25% of non-falls, with a mean impact-to-confirmation "
    "time of 4.18 s; the pose model takes 29.6 ms per frame and the pipeline runs at 23.8 fps. An end-to-end smoke test of 22 checks "
    "passes. The study is also candid about its gaps: the public data are still images (about 3,100 source images), so walking, "
    "picking up and every fall are synthetic motion added to real poses; no real fall video and no clips recorded in the app were used; "
    "Telegram and e-mail delivery are implemented but were never exercised against the real services, so no alert delivery time is "
    "measured; and CareWatch is vision-only, so it neither reproduces nor is compared numerically with the base paper's WiFi-and-vision results.",
]
KEYWORDS = "Keywords: human activity recognition, fall detection, pose estimation, YOLO11n-pose, random forest, emergency alert, low-light enhancement, elderly care, privacy."


def novelty(d):
    d.h2("Novelty Compared with the Base Paper")
    d.p("The base paper [1] (WiViHAR, IEEE Transactions on Human-Machine Systems, 2026) is a recognition method: it fuses WiFi and vision "
        "streams with dedicated deep networks and attention so that activity recognition stays reliable under lighting change and occlusion, "
        "as summarised in the batch base-paper document. CareWatch adopts the aim, robust vision-based recognition in low light and with partial "
        "occlusion, but meets it with a different and much lighter design: a pretrained pose network [7], [9] reduces every frame to a "
        "17-point skeleton, and a classical classifier [10] reads motion over a short window. The part that goes beyond the base paper is "
        "what happens after recognition: a fall detector, a human-in-the-loop countdown and automatic alerts to caregivers, wrapped "
        "in a privacy-preserving application. None of these additions is claimed as new to the field, and no number from the base paper is "
        "quoted or compared, because its data, sensors and tasks differ from ours.")
    d.table([["Element", "Base paper [1]", "CareWatch (this project)"],
             ["Goal", "Robust activity recognition under lighting change and occlusion", "Recognise activities, detect falls and alert caregivers in one real-time system"],
             ["Sensing", "WiFi and vision multimodal fusion", "Vision only (webcam, phone camera or video file); no WiFi signal is used"],
             ["Recogniser", "Dedicated deep networks with attention and fusion", "Pretrained YOLO11n-pose keypoints, then a 300-tree Random Forest over 123 window features; not an end-to-end deep network"],
             ["Low light", "Handled inside the learned model", "Runtime gamma + CLAHE when mean brightness < 80, plus training on darkened images; measured: 85.40% unenhanced, 86.20% enhanced"],
             ["Occlusion", "Handled inside the learned model", "Training windows hide legs or an arm and drop up to 12% of keypoints; measured 79.13% with legs hidden"],
             ["Fall detection", "Not an emergency pipeline in the batch summary", "Drop + posture + 3 s stillness rule; 65.42% sensitivity, 92.25% specificity on simulated sequences"],
             ["Emergency response", "Not covered", "20 s 'I'm OK' countdown, then Telegram photo and Gmail e-mail; delivery code written but never run against the real services"],
             ["Privacy", "Not discussed", "Skeleton-only live view by default, frames never stored, only an alert snapshot saved"],
             ["Monitoring features", "Not covered", "Activity timeline, daily report, long-inactivity warning, evaluation screen"],
             ["Data", "Larger multimodal research data (details not retrieved)", "About 3,100 public still images; walking, picking up and falls are synthetic motion over real poses; no own clips recorded"]],
            "What differs from the base paper", widths=[0.18, 0.38, 0.44], font=9.5)
    d.p("State the limits plainly: the base paper's multimodal fusion, attention networks and large-scale evaluation are not implemented here, and "
        "nothing in this report reproduces or tests its reported gains. The abstract of this project promised alerts through SMS, e-mail, notifications "
        "or alarms; the build delivers an on-screen countdown dialog, Telegram and e-mail, and has no SMS or audible alarm. The practical contribution "
        "of CareWatch is the integration: a working and measured prototype in which the same skeleton stream drives the activity timeline, the fall "
        "rule, the privacy view and the alert, on an ordinary CPU.")
