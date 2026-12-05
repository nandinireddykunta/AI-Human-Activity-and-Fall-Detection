"""Shared facts for the CareWatch submission documents. Every figure comes from docs/REPORT_FACTS.md and experiments/**/metrics.json."""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BATCH = ROOT.parent
DIAG = ROOT / "docs" / "diagrams"
SHOTS = ROOT / "docs" / "screenshots"
CHARTS = ROOT / "docs" / "charts"
EXPDIR = ROOT / "experiments"

PRODUCT = "CareWatch"
TITLE = "Enhanced AI-Based Human Activity Recognition with Fall Detection and Emergency Alert System"
SUBTITLE = "CareWatch - privacy-first activity recognition, fall detection and emergency alerts"
DEPT = "Department of Computer Science and Engineering (Data Science)"
BATCH_NAME = "Batch B8 (CSE - Data Science, Section B)"
COLLEGE = "[COLLEGE NAME]"
YEAR = "[ACADEMIC YEAR]"
GUIDE = "MR. M. AROKIA MUTHU"
GUIDE_DESIG = "[DESIGNATION]"
HOD = "[HOD NAME]"
PRINCIPAL = "[PRINCIPAL NAME]"

STUDENTS = [
    ("KUNTA NANDINI REDDY", "23K91A6797"),
    ("KETHAVATH MALLISHWARI", "23K91A6787"),
    ("KARATLAPELLY VIVEK", "23K91A6781"),
    ("MEDUDHULA SAGAR", "23K91A67B4"),
]


def train_metrics() -> dict:
    """experiments/metrics.json (written by ml/train.py)."""
    return json.loads((EXPDIR / "metrics.json").read_text(encoding="utf-8"))


def eval_metrics() -> dict:
    """experiments/eval/metrics.json (written by ml/eval.py)."""
    return json.loads((EXPDIR / "eval" / "metrics.json").read_text(encoding="utf-8"))


# Chart files produced by scripts/make_charts.py (docs/charts/)
CHART_FILES = {
    "confusion": "01_activity_confusion.png",
    "conditions": "02_condition_accuracy.png",
    "per_class": "03_per_class_f1.png",
    "fall_scenarios": "04_fall_scenarios.png",
    "fall_latency": "05_fall_latency.png",
    "person_detection": "06_person_detection.png",
    "latency_budget": "07_latency_budget.png",
}

# ------------------------------------------------------------------ references (IEEE style; the numbering is the order here)
# 1 = base paper. 2-5 = the batch literature-survey entries (authors could not be retrieved for 1-5).
# 6-35 = methods, datasets and software used or discussed. Entries may only be APPENDED after 35; never renumber.
REFERENCES = [
    '"WiViHAR: A deep learning-based human activity recognition method using WiFi and vision multimodal fusion," IEEE Transactions on Human-Machine Systems, 2026, doi: 10.1109/THMS.2026.3675889 (authors not retrieved).',
    '"Deep learning for computer vision based activity recognition and fall detection of the elderly: a systematic review," Applied Intelligence, 2024 (listed in the batch literature survey; authors, volume and pages not retrieved).',
    '"Human activity recognition: A review of deep learning-based methods," IET Computer Vision, 2025 (listed in the batch literature survey; authors, volume and pages not retrieved).',
    '"Vision-based human activity recognition using deep learning techniques," SSRN Electronic Journal, 2024 (listed in the batch literature survey; authors not retrieved).',
    '"A hybrid deep learning model for human activity recognition and fall detection for the elderly," in Proc. 2023 IEEE Int. Symp. Medical Measurements and Applications (MeMeA), 2023 (listed in the batch literature survey; authors and pages not retrieved).',
    'J. Redmon, S. Divvala, R. Girshick, and A. Farhadi, "You only look once: Unified, real-time object detection," in Proc. IEEE Conf. Computer Vision and Pattern Recognition (CVPR), 2016, pp. 779-788.',
    'G. Jocher and J. Qiu, "Ultralytics YOLO11," software, 2024. [Online]. Available: https://github.com/ultralytics/ultralytics',
    'T.-Y. Lin et al., "Microsoft COCO: Common objects in context," in Proc. European Conf. Computer Vision (ECCV), 2014, pp. 740-755.',
    'Z. Cao, G. Hidalgo, T. Simon, S.-E. Wei, and Y. Sheikh, "OpenPose: Realtime multi-person 2D pose estimation using part affinity fields," IEEE Trans. Pattern Analysis and Machine Intelligence, vol. 43, no. 1, pp. 172-186, 2021.',
    'L. Breiman, "Random forests," Machine Learning, vol. 45, no. 1, pp. 5-32, 2001.',
    'F. Pedregosa et al., "Scikit-learn: Machine learning in Python," Journal of Machine Learning Research, vol. 12, pp. 2825-2830, 2011.',
    'K. Zuiderveld, "Contrast limited adaptive histogram equalization," in Graphics Gems IV, P. S. Heckbert, Ed. San Diego, CA, USA: Academic Press, 1994, pp. 474-485.',
    'S. Yan, Y. Xiong, and D. Lin, "Spatial temporal graph convolutional networks for skeleton-based action recognition," in Proc. AAAI Conf. Artificial Intelligence, 2018, pp. 7444-7452.',
    'M. Mubashir, L. Shao, and L. Seed, "A survey on fall detection: Principles and approaches," Neurocomputing, vol. 100, pp. 144-152, 2013.',
    'R. Igual, C. Medrano, and I. Plaza, "Challenges, issues and trends in fall detection systems," BioMedical Engineering OnLine, vol. 12, Art. no. 66, 2013.',
    'N. Noury et al., "Fall detection - Principles and methods," in Proc. 29th Annu. Int. Conf. IEEE Engineering in Medicine and Biology Society (EMBC), 2007, pp. 1663-1666.',
    'B. Kwolek and M. Kepski, "Human fall detection on embedded platform using depth maps and wireless accelerometer," Computer Methods and Programs in Biomedicine, vol. 117, no. 3, pp. 489-501, 2014.',
    'I. Charfi, J. Miteran, J. Dubois, M. Atri, and R. Tourki, "Optimized spatio-temporal descriptors for real-time fall detection: Comparison of support vector machine and Adaboost-based classification," Journal of Electronic Imaging, vol. 22, no. 4, Art. no. 041106, 2013.',
    'A. Nunez-Marcos, G. Azkune, and I. Arganda-Carreras, "Vision-based fall detection with convolutional neural networks," Wireless Communications and Mobile Computing, vol. 2017, Art. no. 9474806, 2017.',
    'World Health Organization, "WHO global report on falls prevention in older age," WHO Press, Geneva, Switzerland, 2007.',
    'J. Wang, Y. Chen, S. Hao, X. Peng, and L. Hu, "Deep learning for sensor-based activity recognition: A survey," Pattern Recognition Letters, vol. 119, pp. 3-11, 2019.',
    'K. Simonyan and A. Zisserman, "Two-stream convolutional networks for action recognition in videos," in Advances in Neural Information Processing Systems 27, 2014, pp. 568-576.',
    'J. Carreira and A. Zisserman, "Quo vadis, action recognition? A new model and the Kinetics dataset," in Proc. IEEE Conf. Computer Vision and Pattern Recognition (CVPR), 2017, pp. 6299-6308.',
    'Y. Wang, J. Liu, Y. Chen, M. Gruteser, J. Yang, and H. Liu, "E-eyes: Device-free location-oriented activity identification using fine-grained WiFi signatures," in Proc. 20th Annu. Int. Conf. Mobile Computing and Networking (MobiCom), 2014, pp. 617-628.',
    'G. Bradski, "The OpenCV library," Dr. Dobb\'s Journal of Software Tools, 2000.',
    'M. Jones, J. Bradley, and N. Sakimura, "JSON Web Token (JWT)," RFC 7519, Internet Engineering Task Force, May 2015.',
    'N. Provos and D. Mazieres, "A future-adaptable password scheme," in Proc. USENIX Annual Technical Conf., 1999, pp. 81-91.',
    'J. Klensin, "Simple Mail Transfer Protocol," RFC 5321, Internet Engineering Task Force, Oct. 2008.',
    'Telegram FZ-LLC, "Telegram Bot API," documentation. [Online]. Available: https://core.telegram.org/bots/api',
    'S. Ramirez, "FastAPI," software documentation. [Online]. Available: https://fastapi.tiangolo.com',
    'Simuletic, "CCTV incident dataset - Fall and lying down detection," Kaggle dataset, licence CC BY-NC-SA 4.0. [Online]. Available: https://www.kaggle.com/datasets/simuletic/cctv-incident-dataset-fall-and-lying-down-detection',
    'U. K. Kandagatla, "Fall detection dataset," Kaggle dataset. [Online]. Available: https://www.kaggle.com/datasets/uttejkumarkandagatla/fall-detection-dataset',
    'M. Nagadia, "Human action recognition (HAR) dataset," Kaggle dataset. [Online]. Available: https://www.kaggle.com/datasets/meetnagadia/human-action-recognition-har-dataset',
]
BASE_PAPER = REFERENCES[0]
# reference numbers whose bibliographic details could not be independently verified
NOT_RETRIEVED: set[int] = {1, 2, 3, 4, 5}
