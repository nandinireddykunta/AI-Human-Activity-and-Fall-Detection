"""Chapter 2 content: literature survey for CareWatch (base paper, related work by theme, datasets and algorithms, strengths, research gap).

References are numbered as in doc_common.REFERENCES: 1 = base paper, 2-5 = the batch survey list, 6-33 = methods, datasets and software.
Nothing is said about [1]-[5] beyond what their titles, venues and the batch documents support.
"""
from __future__ import annotations


def sec_lit_overview(d):
    d.h2("Overview of the Literature")
    d.p("The survey is organised around the four problems the project touches: recognising activities from vision, doing so robustly in poor "
        "light and with occlusion, detecting falls, and responding to an emergency. The batch literature survey lists five works; the first is the base "
        "paper and the other four are surveys or a hybrid model for the same field. Their bibliographic details could not all be retrieved "
        "(see the reference list), so the report describes them only at the level their titles and venues support. The remaining sources, "
        "numbered [6] to [33], are the methods, datasets and software that the implementation relies on or that the discussion needs, and "
        "each is a published work or documented software whose details are listed in the references.")
    d.table([["No.", "Work", "Year", "Venue", "Role in this report"],
             ["[1]", "WiViHAR: deep-learning HAR using WiFi and vision multimodal fusion (base paper)", "2026", "IEEE Trans. Human-Machine Systems", "Base paper"],
             ["[2]", "Deep learning for computer-vision-based activity recognition and fall detection of the elderly: a systematic review", "2024", "Applied Intelligence", "Batch survey: field overview"],
             ["[3]", "Human activity recognition: a review of deep-learning-based methods", "2025", "IET Computer Vision", "Batch survey: HAR methods"],
             ["[4]", "Vision-based human activity recognition using deep learning techniques", "2024", "SSRN Electronic Journal", "Batch survey: vision HAR"],
             ["[5]", "A hybrid deep learning model for human activity recognition and fall detection for the elderly", "2023", "IEEE MeMeA", "Batch survey: HAR plus fall detection"]],
            "The works listed in the batch literature survey", widths=[0.07, 0.43, 0.08, 0.2, 0.22], font=9)


def sec_lit_method(d):
    d.h2("Method of the Survey")
    d.p("Searching was limited to what the batch supplied and to well-known primary sources for each technique the implementation uses: pose "
        "estimation, classical classification, low-light enhancement, fall-detection principles, public datasets and the web and messaging "
        "software. Works were kept when they explained a design choice or a limit of the evidence. No claim is made that the review is exhaustive.")


def sec_base_paper(d):
    d.h2("Base Paper Analysis")
    d.p("The base paper is [1], \"WiViHAR: A Deep Learning-Based Human Activity Recognition Method Using WiFi and Vision Multimodal Fusion\", "
        "IEEE Transactions on Human-Machine Systems, 2026 (DOI 10.1109/THMS.2026.3675889). The batch base-paper document summarises what this project "
        "takes from it: the paper improves vision-based activity recognition under lighting changes and occlusion using dedicated deep networks "
        "with attention and multimodal fusion, and this project adopts robust deep-learning vision HAR for low-light and occluded conditions "
        "and adds real-time fall detection with emergency alerts.")
    d.p("From its title and that summary, three properties of the base paper are certain. It is a **recognition** method rather than a monitoring "
        "product. It is **multimodal**: it combines WiFi signals, which can sense motion through walls and in the dark in the way earlier device-free "
        "WiFi sensing did [24], with camera images, which carry detail but fail in poor light. And it relies on **deep networks with attention** to "
        "weigh the two streams. The specific datasets, accuracy figures and baselines reported in the paper were not extracted by this project, "
        "so none is quoted here.")
    d.table([["Aspect", "What can be said about [1]", "Consequence for CareWatch"],
             ["Problem", "Activity recognition that stays reliable under lighting change and occlusion", "Same two stress conditions are used as evaluation axes"],
             ["Sensing", "WiFi + vision fusion", "WiFi hardware and signals were not available; CareWatch is vision-only"],
             ["Model", "Dedicated deep networks with attention", "CareWatch uses a pretrained pose network and a Random Forest, which is lighter and easier to inspect but is not a like-for-like model"],
             ["Scope", "Recognition; no emergency pipeline described in the batch summary", "CareWatch adds fall detection, a countdown and caregiver alerts"],
             ["Evidence", "Reported in the paper (not extracted here)", "No numeric comparison is made; datasets and tasks differ"]],
            "Base paper analysis", widths=[0.16, 0.42, 0.42], font=9.5)
    d.p("**Strengths.** The motivation is the real weakness of single-camera HAR: accuracy collapses when the lamp is off or the body is partly hidden, "
        "and a second modality that does not depend on light is a principled answer. **Limits relevant to this project.** A WiFi-and-camera setup needs "
        "WiFi channel-state hardware and calibration that a household does not have; recognition alone does not tell a caregiver that a person is on the "
        "floor; and a camera-fusion model gives no statement about privacy or about what the family sees. These are the gaps that CareWatch addresses with "
        "a single camera, a rule-based fall detector and a privacy mode.")


def sec_related(d):
    d.h2("Related Work")
    d.h3("Activity recognition from video and skeletons")
    d.p("Early deep video models fed appearance and optical flow to two separate convolutional streams [22] and later inflated 2-D filters into 3-D "
        "ones trained on large action datasets [23]. A different route first estimates the body pose and then classifies the joints. OpenPose "
        "estimates many people's keypoints in real time with part affinity fields [9]; the YOLO family reframed detection as a single fast "
        "pass [6], and its pose variants, such as the Ultralytics YOLO11n-pose used here [7], predict the 17 COCO keypoints [8] in one network. "
        "Spatial-temporal graph convolutions treat the skeleton as a graph over time and classify actions from it [13]. Skeleton input hides "
        "clothing and background and shrinks the data by orders of magnitude, which helps both speed and privacy; its weakness is that errors in "
        "the pose estimate carry through to the classifier. The surveys in the batch list [2], [3], [4] review this field and its deep-learning methods.")
    d.h3("Robustness to light and occlusion")
    d.p("Low light lowers contrast and raises sensor noise, which degrades both detectors and pose networks. Contrast-limited adaptive histogram "
        "equalisation [12] is the standard cheap enhancement because it limits noise amplification by clipping the local histogram; gamma correction "
        "lifts dark tones. Occlusion is usually handled by training with missing joints or by modelling the body structure. The base paper handles both "
        "inside a multimodal network [1]; CareWatch treats them with pre-processing and with training augmentation, and measures the effect.")
    d.h3("Fall detection")
    d.p("Reviews separate fall detection into wearable, ambient and camera-based families and discuss the open problems: scarce real falls, the "
        "difference between simulated and real falls, false alarms from activities such as sitting down quickly, and acceptability [14], [15]. Early "
        "principles were already formulated around a rapid change of posture followed by inactivity [16], which is the structure CareWatch's rule follows. "
        "Camera-based systems have used depth maps with an accelerometer [17], spatio-temporal descriptors with support vector machine and Adaboost "
        "classifiers on a small video set [18], and convolutional networks over optical flow [19]. The hybrid model for HAR and fall detection for the "
        "elderly in the batch list [5] belongs to the group that handles both tasks in one network. Most of these works report results on small "
        "acted-fall datasets; none is reproduced here.")
    d.h3("Multimodal and non-visual sensing")
    d.p("Sensor-based recognition with deep networks is surveyed in [21]. Device-free WiFi sensing identifies activity from changes in the "
        "wireless channel [24] and is the idea that the base paper fuses with vision [1]. These approaches work in the dark and without cameras but need "
        "specific hardware, and none of them provides a visual snapshot for a caregiver.")
    d.h3("Alerting and software components")
    d.p("The alert path uses the Telegram Bot API [29], which delivers a photo with a caption to a chat identifier, and the Simple Mail "
        "Transfer Protocol [28] through Gmail. The service layer is built with FastAPI [30]; passwords are hashed with the adaptive bcrypt scheme [27] and "
        "sessions use signed JSON Web Tokens [26]; frames are grabbed and enhanced with OpenCV [25] and the classifier comes from scikit-learn [11].")
    d.table([["Theme", "Work", "Approach", "Limitation for this project"],
             ["Video HAR", "[22] two-stream CNN", "Appearance and optical flow streams", "Needs full frames; heavy; no alerting"],
             ["Video HAR", "[23] I3D", "Inflated 3-D convolutions on Kinetics", "GPU-scale model; privacy of raw video"],
             ["Pose", "[9] OpenPose", "Part affinity fields, multi-person keypoints", "Heavier than a single-network pose model on CPU"],
             ["Pose", "[6], [7] YOLO, YOLO11n-pose", "Single-pass detection and 17-keypoint pose", "Pose errors propagate; one 480 px frame at a time"],
             ["Skeleton HAR", "[13] ST-GCN", "Graph convolution over joints and time", "Needs a large labelled skeleton-sequence set"],
             ["Enhancement", "[12] CLAHE", "Local histogram equalisation with clipping", "Can lose detections on very dark stills (measured here)"],
             ["Fall detection", "[14], [15], [16]", "Reviews and principles: posture change + inactivity", "Do not provide a deployable pipeline"],
             ["Fall detection", "[17]", "Depth maps + accelerometer", "Needs extra sensors"],
             ["Fall detection", "[18]", "Spatio-temporal descriptors, SVM and Adaboost", "Small acted-fall data"],
             ["Fall detection", "[19]", "CNN over optical flow", "Needs video of falls; no alerting"],
             ["WiFi sensing", "[24] E-eyes", "Device-free activity identification from WiFi signatures", "Needs WiFi hardware; no visual evidence"],
             ["HAR + fall", "[5] hybrid model", "One deep model for both tasks (title)", "Details not retrieved"]],
            "Related work grouped by theme", widths=[0.13, 0.22, 0.34, 0.31], font=9)


def sec_lit_algorithms(d):
    d.h2("Datasets and Algorithms Used in the Literature")
    d.p("**Datasets.** Fall-detection research has relied on small, acted collections such as the UR Fall Detection data recorded with depth cameras "
        "and accelerometers [17] and the video set of [18]; activity research uses large benchmarks such as Kinetics [23]. Real falls by older people "
        "are rare and ethically hard to record, which is why almost all published figures come from simulated falls. CareWatch uses three public Kaggle "
        "image collections: the CCTV Incident Dataset on falling and lying down (111 images, CC BY-NC-SA 4.0) [31], a Fall Detection Dataset with fallen, walking "
        "and sitting classes (485 images) [32], and the Human Action Recognition dataset for drinking, sitting and sleeping (2,520 images, of which a 900-image "
        "sample is committed) [33]. All three are still images, which shapes everything that follows.")
    d.p("**Algorithms.** Random forests [10] average many decorrelated decision trees and are robust on small tabular feature sets, quick to train and "
        "to run on a CPU, and give feature importances; they are a sensible choice when the input has been reduced to a few hundred hand-built features. "
        "Deep sequence models are the usual alternative but need far more labelled sequences than were available. Fall rules built from posture change and "
        "inactivity [16] are transparent and tunable, which suits a safety feature whose behaviour must be explained to a family.")


def sec_lit_strengths(d):
    d.h2("Strengths and Limitations of the Existing Work")
    d.table([["Family", "Strengths", "Limitations"],
             ["Wearable sensors [21]", "Direct motion measurement; works in the dark", "Must be worn and charged; forgotten or removed"],
             ["Vision HAR with deep networks [2], [3], [4], [22], [23]", "High accuracy on benchmarks; rich appearance", "Small, controlled data; drops in low light and with occlusion; heavy; privacy"],
             ["Skeleton-based HAR [9], [13]", "Compact, private, fast", "Depends on pose quality; needs sequence data"],
             ["Fall-detection devices and panic buttons [14], [15]", "Simple and cheap", "Need the person to act or wear a device; separate from activity recognition"],
             ["WiFi and multimodal HAR [1], [24]", "Works through walls and without light; robust fusion", "Research hardware; no emergency response; no visual evidence"],
             ["Hybrid HAR + fall models [5]", "One model for two tasks", "Reported on research data; alerting not part of the model"]],
            "Strengths and limitations of the existing approaches", widths=[0.3, 0.32, 0.38], font=9.5)
    d.p("Across all families the common limitations are the ones the batch survey states: small datasets and controlled environments, lost accuracy in low "
        "light and with occlusion, recognition and fall detection kept apart, no automatic alerting, and devices that must be worn and charged.")


def sec_gap(d):
    d.h2("Research Gap")
    d.p("The batch survey states the gap in one sentence: HAR research focuses on recognition accuracy, while fall detection and emergency response are rarely "
        "integrated into the same real-time system. Reading the literature above sharpens it into four open points that this project tries to close at "
        "prototype level:")
    d.numbered([
        "**Integration.** Recognition, fall detection and alerting are developed and evaluated separately. CareWatch runs them from one skeleton stream in one application.",
        "**Robustness that is measured on its own axes.** Light and occlusion are named as problems [1] but are rarely reported as separate conditions. CareWatch reports normal, dim, dim-enhanced and leg-hidden accuracy and the pose-detection rate for each.",
        "**A deployable, private, low-cost design.** Multimodal and deep systems assume special hardware or a GPU. CareWatch runs on one CPU with a single camera and shows a skeleton instead of video by default.",
        "**Human-in-the-loop response.** False alarms are a known obstacle [14], [15]. CareWatch adds a cancellable countdown before contacting anyone and measures how often non-falls would trigger it.",
    ])
    d.p("The gap is closed only in part. The activity classifier is not an end-to-end deep model, the data are small and synthetic in motion, falls "
        "were never recorded in a real home, and alert delivery was not exercised against live services; Chapters 8 to 10 return to each of these.")
