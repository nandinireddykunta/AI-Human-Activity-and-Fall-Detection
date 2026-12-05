"""Chapter 7 content: system testing (CareWatch).

CareWatch has no pytest suite. Its testing is: scripts/smoke_test.py (end-to-end, outcome in docs/smoke_test_output.txt), the held-out
evaluation of ml/train.py and ml/eval.py (experiments/**/metrics.json) and the screenshot walk-through. Numbers come from those files.
"""
from __future__ import annotations

import re

from doc_common import CHARTS, ROOT, eval_metrics, train_metrics

TM = train_metrics()
EM = eval_metrics()
FALL = EM["fall"]
LAT = EM["latency"]
COND = EM["activity"]["conditions"]
SC = FALL["by_scenario"]


def smoke_steps():
    """[(step title, [check texts])] parsed from the saved output of scripts/smoke_test.py."""
    steps, passed = [], False
    txt = (ROOT / "docs" / "smoke_test_output.txt").read_text(encoding="utf-8", errors="ignore")
    for line in txt.splitlines():
        if line.startswith("-- "):
            steps.append((line[3:].strip(), []))
        elif line.strip().startswith("ok:") and steps:
            steps[-1][1].append(line.strip()[3:].strip())
        elif "SMOKE TEST PASSED" in line:
            passed = True
    return steps, passed


STEPS, PASSED = smoke_steps()
N_CHECKS = sum(len(c) for _, c in STEPS)


def fig(d, name, caption, width=4.8):
    p = CHARTS / name
    if p.exists():
        d.figure(p, caption, width=width)
    else:
        print("MISSING FIGURE", p)


def _pc(a, n=80):
    return f"{a / n * 100:.1f} %"


# ---------------------------------------------------------------------------------------------------------------- 7.1
def sec_test_strategy(d):
    d.h2("Testing Strategy")
    d.paras(
        "CareWatch has two kinds of behaviour to test: the **learned and rule-based recognition** (does it find the right activity, does it catch a fall without "
        "crying wolf) and the **software around it** (do login, contacts, settings, the monitor, the countdown, the alerts and the report work together). The "
        "first is tested by measurement on held-out data; the second by an end-to-end smoke test against the running API. **There is no pytest or unit-test "
        "suite in the repository**, and this chapter does not pretend otherwise: the sections called *unit* and *integration* below describe what evidence "
        "exists at those levels and where it is thin.",
        "Four activities make up the testing that was done.")
    d.numbered([
        f"**Smoke test** (`scripts/smoke_test.py`): a scripted client drives the real back end with the sample video through login, contacts, settings, monitoring, a fall that is cancelled with 'I'm OK', a fall that is allowed to expire, alert dispatch, a test alert, the daily report and the metrics. It makes {N_CHECKS} checks and stops at the first failure.",
        f"**Held-out model evaluation** (`ml/train.py`): {TM['test_windows']:,} windows built only from images the classifier never saw: accuracy {TM['test_accuracy'] * 100:.2f} %, macro-F1 {TM['macro_f1'] * 100:.2f} %.",
        f"**Robustness and fall evaluation** (`ml/eval.py`): 1,500 windows under each of four conditions and {FALL['positives'] + FALL['negatives']} simulated fall and non-fall sequences run through the real `FallDetector` class.",
        "**Browser walk-through**: the application was driven with Playwright and Chrome at 1440 x 900 and 18 screens were captured with real data in them (Chapter 8)."])
    d.table([["Level", "Instrument", "What it exercises", "Outcome"],
             ["End to end", "`scripts/smoke_test.py`", "API, auth, monitor thread, pose, classifier, fall detector, countdown, watchdog, snapshot, report, metrics", f"{N_CHECKS} checks passed (first attempt failed, see 7.3)"],
             ["Model", "`ml/train.py` held-out split", "Activity classifier", f"Accuracy {TM['test_accuracy'] * 100:.2f} %, macro-F1 {TM['macro_f1'] * 100:.2f} %"],
             ["Component", "`ml/eval.py` sequences", "`FallDetector` and the classifier under dim light and occlusion", f"Sensitivity {FALL['sensitivity'] * 100:.2f} %, specificity {FALL['specificity'] * 100:.2f} %"],
             ["Interface", "Playwright capture", "All seven screens with data, the countdown dialog, a form dialog", "18 screens captured"],
             ["Unit tests", "none", "-", "Not written; a gap"]],
            "Testing instruments and outcomes", widths=[0.12, 0.24, 0.40, 0.24], font=9)


# ---------------------------------------------------------------------------------------------------------------- 7.2
def sec_unit(d):
    d.h2("Unit-Level Testing")
    d.paras(
        "No unit tests were written, so individual functions such as `body_geometry`, `window_features` or `FallDetector.update` have no assertions of their "
        "own. The nearest equivalents are measurements that drive one component in isolation with controlled input:",
        "**Activity classifier.** `ml/train.py` builds 300 windows per class from held-out poses and compares the prediction with the label. The result is the "
        "confusion matrix of Chapter 8: every class has recall of at least 69 %, and the worst confusions are sitting taken for standing (32), drinking (30) "
        "and lying (27).",
        "**Fall detector.** `ml/eval.py` feeds 640 synthetic 10 fps sequences, each a known scenario, to the real `FallDetector` together with the classifier's "
        "smoothed lying probability, and counts alerts. This works as a parameterised unit test with eight cases of 80 runs each. The table shows the "
        "expected and observed behaviour.")
    rows = [["Scenario", "Expected", "Runs", "Alerts raised", "Correct"]]
    for key, name, is_fall in [("fall_fast", "Fast fall (0.3-0.6 s)", True), ("fall_slow_collapse", "Slow collapse (0.8-1.4 s)", True),
                               ("fall_legs_occluded", "Fall, legs hidden after the fall", True),
                               ("sit_down", "Sitting down", False), ("sit_then_lie_down", "Sitting, then lying back on a sofa", False),
                               ("pick_up_object", "Picking up an object", False), ("walking", "Walking", False), ("standing", "Standing", False)]:
        s = SC[key]
        ok = s["alerts"] if is_fall else s["n"] - s["alerts"]
        rows.append([name, "Alert" if is_fall else "No alert", str(s["n"]), str(s["alerts"]), f"{ok} ({_pc(ok)})"])
    d.table(rows, "Fall detector behaviour per simulated scenario", widths=[0.36, 0.12, 0.10, 0.20, 0.22], font=9)
    d.p("The detector behaves best on the routine upright activities (standing and walking never raise an alert, picking up raises one in 80) and worst on the "
        "two hard cases a rule-based system cannot easily separate from a fall: a slow collapse is missed 23 times in 80, hidden legs 34 times in 80, and sitting "
        "down then lying back raises 20 false alerts in 80. Chapter 8 discusses these cases.")
    d.p("**Not covered.** The feature code (57 and 123 values), the enhancement function, the settings casting and the timeline logic have no direct tests. A "
        "regression in them would show up only as a change in the smoke test or in the evaluation figures. Adding a `pytest` suite for the pure functions "
        "(`body_geometry`, `window_features`, `FallDetector`, `_cast`) is the first item of future work.")


# ---------------------------------------------------------------------------------------------------------------- 7.3
def sec_integration(d):
    d.h2("Integration Testing")
    d.p(f"The smoke test is the integration test. It needs the back end running on port 8208 and the sample video `data/sample/demo_fall.mp4` (5 s standing, "
        f"15 s fallen, built from validation images of the fall dataset). It registers a throw-away user, uses the demo account, and cleans up the contact and "
        f"countdown setting it changed. The {N_CHECKS} checks of the successful run are listed by step in the table; every one passed, and the script ended "
        f"with `SMOKE TEST PASSED`.")
    rows = [["Step", "Checks passed"]]
    for title, checks in STEPS:
        if checks:
            rows.append([title, "; ".join(c.replace("`", "") for c in checks)])
    d.table(rows, "Checks of the smoke test and their outcome (all passed)", widths=[0.24, 0.76], font=8.5)
    d.p("**The first attempt failed.** The first run stopped at *monitor running at 0 fps* in monitoring run 1: the script waits 2.5 s after starting the "
        "monitor, and the back end had only just started, so the pose model and classifier were still loading and no frame had been processed. Nothing was "
        "changed in the code; a second run, with the models already in memory, passed all checks. The lesson is recorded in the how-to-run guide: the first "
        "*Start monitoring* after a restart can take several seconds. A more robust test would poll until the first frame instead of sleeping.")
    d.p("What the run shows beyond the individual checks: with the countdown set to 5 s, an unacknowledged fall produced an alert whose detection-to-send "
        "time was 5,199 ms, which is the 5 s countdown plus about 0.2 s of watchdog and dispatch overhead; the cancelled fall recorded an impact-to-confirmation "
        "latency of 3,149 ms with a 3 s confirmation window; and the alert status was `undelivered` because neither channel had credentials, which is the "
        "designed behaviour and not a failure of the test.")


# ---------------------------------------------------------------------------------------------------------------- 7.4
def sec_functional(d):
    d.h2("Functional Testing")
    d.p("The table lists the functional test cases, the expected result, and the observed result. Where the observation comes from the smoke test the check is "
        "named; where it comes from the evaluation or the screenshots that is stated. All cases passed except where marked.")
    d.table([["ID", "Function", "Expected", "Observed", "Source"],
             ["F-01", "Register and log in", "Token returned; demo login works", "Passed", "Smoke test"],
             ["F-02", "Add an emergency contact", "Contact created with an id", "Passed", "Smoke test"],
             ["F-03", "Change a setting", "Countdown saved as 5", "Passed", "Smoke test"],
             ["F-04", "Start monitoring on a video", "Running with frames per second above 0", "15.0 fps in the smoke test; 14.7 fps on the live monitor screen", "Smoke test, screenshot 06"],
             ["F-05", "Stream the skeleton", "17 keypoints per state", "Passed", "Smoke test"],
             ["F-06", "Recognise standing before a fall", "Standing or walking seen", "Passed (activities seen: lying, picking_up, standing)", "Smoke test"],
             ["F-07", "Confirm a fall", "Countdown starts", "Passed; latency 3,149 ms", "Smoke test, screenshot 07"],
             ["F-08", "'I'm OK' cancels an alert", "Status cancelled", "Passed", "Smoke test, screenshot 08"],
             ["F-09", "Unacknowledged fall is dispatched", "Alert leaves pending after the countdown", "Passed; status undelivered (no credentials)", "Smoke test"],
             ["F-10", "Snapshot stored and downloadable", "image/jpeg returned", "Passed", "Smoke test"],
             ["F-11", "Test alert", "Processed", "Passed; undelivered (no credentials)", "Smoke test"],
             ["F-12", "Daily report", "Timeline and totals for the day", "Passed; standing 15.0 s, lying 7.2 s, picking up 2.7 s", "Smoke test, screenshot 13"],
             ["F-13", "Metrics", "Training metrics available", "Passed", "Smoke test, screenshot 14"],
             ["F-14", "Low-light enhancement", "Badge on when brightness is below 80", "Badge shown at brightness 51.5", "Screenshot 06"],
             ["F-15", "Deliver a message to Telegram or Gmail", "Message received by a contact", "**Not tested: no credentials were configured**", "-"],
             ["F-16", "Inactivity warning", "Warning after the threshold of idle time", "**Not tested: no run was long enough** (report shows 0 warnings)", "Screenshot 13"],
             ["F-17", "Record a keypoint-only clip", "Clip saved in `data/own_clips`", "**Not tested: 0 clips recorded**", "-"]],
            "Functional test cases", widths=[0.07, 0.22, 0.24, 0.30, 0.17], font=8.5)


# ---------------------------------------------------------------------------------------------------------------- 7.5
def sec_security_test(d):
    d.h2("Security Testing")
    d.p("Security testing was limited to the behaviours the smoke test asserts and to code review. No penetration test, dependency audit or fuzzing was done.")
    d.table([["ID", "Test", "Expected", "Observed", "Source"],
             ["S-01", "Log in with a wrong password", "HTTP 401", "401 returned", "Smoke test"],
             ["S-02", "Save an invalid setting (countdown 1, below the minimum of 5)", "HTTP 400", "400 returned", "Smoke test"],
             ["S-03", "Request the live frame while privacy mode is on", "HTTP 404, no image", "404 returned; no image field in the state", "Smoke test"],
             ["S-04", "Call a protected route without a token", "HTTP 401 'Not signed in'", "By code review (`current_user`); not asserted by the smoke test", "Code review"],
             ["S-05", "Use an expired or forged token", "HTTP 401", "By code review (JWT decode failure maps to 401); not tested", "Code review"],
             ["S-06", "Password storage", "Hash, not plain text", "bcrypt hash with salt in `users.password_hash`", "Code review"],
             ["S-07", "SQL injection through inputs", "No string-built SQL", "ORM with bound parameters; not fuzzed", "Code review"],
             ["S-08", "Secrets in responses", "Never returned", "Settings route returns only configured / not configured", "Code review"],
             ["S-09", "Per-user data isolation", "-", "Not provided by design: all caregivers share one household's data", "Design"]],
            "Security test cases", widths=[0.07, 0.30, 0.16, 0.33, 0.14], font=8.5)
    d.p("Findings. The three asserted behaviours pass. The other cases rest on code review and are weaker evidence. There is no login rate limit, the default "
        "JWT secret is a placeholder, and data are not isolated between users; all three are listed as limitations.")


# ---------------------------------------------------------------------------------------------------------------- 7.6
def sec_validation(d):
    d.h2("Validation and Edge Cases")
    d.p("Validation asks whether the system works under the conditions it was built for. Two groups of evidence exist: the robustness evaluation of the "
        "activity classifier under dim light and occlusion, and the behaviour of the code in situations that a real room produces.")
    rows = [["Condition (1,500 windows each)", "Accuracy", "Macro-F1", "Person detected"]]
    for key, name, pdr in [("normal", "Normal light", "normal"), ("dim_no_enhancement", "Dim, no enhancement", "dark"),
                           ("dim_enhanced", "Dim, with CareWatch enhancement", "dark_enh"), ("occluded_legs", "Legs occluded", None)]:
        c = COND[key]
        p = EM["activity"]["person_detection_rate"].get(pdr) if pdr else None
        rows.append([name, f"{c['accuracy'] * 100:.2f} %", f"{c['macro_f1'] * 100:.2f} %", f"{p * 100:.2f} %" if p else "not measured"])
    d.table(rows, "Activity recognition under four conditions", widths=[0.40, 0.18, 0.18, 0.24], font=9.5)
    d.p("Enhancement raises accuracy on the people it finds from 85.40 % to 86.20 %, close to the normal-light 86.27 %, but it loses some detections on "
        "heavily darkened stills (person found in 92.02 % of dark images, 88.38 % after enhancement). Hiding the legs costs about seven points (79.13 %), "
        "almost all of it in standing (recall 90.4 % to 62.0 %) and sitting (71.2 % to 57.6 %), because both rely on the leg keypoints.")
    d.p("The edge cases below are handled by the code. Each was verified by reading the logic; the first two are also reflected in the evaluation scenarios, and "
        "none has its own automated test.")
    d.table([["Edge case", "Behaviour in the code", "Evidence"],
             ["Person hidden after the impact (behind furniture)", "The detector keeps the last posture, so the fall can still be confirmed", "46 of 80 alerts in the legs-hidden scenario"],
             ["Person gets up during the confirmation window", "Upright for 1 s cancels the possible fall", "Code path in `FallDetector`; no non-fall run needed it"],
             ["Sitting down, then lying back", "Impact requires a start from at least 85 % of standing height", "20 of 80 false alerts remain"],
             ["Nobody in view for 1.5 s", "Activity is `no_person`; timeline records *away*; smoothing resets", "Code review"],
             ["Fewer than 5 keypoints visible", "The frame counts as no person", "Code review"],
             ["Dim room", "Enhancement below mean grey 80, badge on the monitor", "Screenshot 06 (brightness 51.5)"],
             ["No active contacts", "Alert result note 'No active contacts'; status undelivered", "Code review"],
             ["Telegram or email not configured", "Per-contact `ok: false` with the reason; alert `undelivered`; banner on the Alerts screen", "Smoke test and screenshot 10"],
             ["Video file ends", "Monitor stops and clears the resume flag", "Code review"],
             ["Camera cannot be opened", "HTTP 400 with the source name", "Code review"],
             ["Pose model still loading at start", "First frames may take seconds; 0 fps shown", "First smoke-test attempt failed for this reason"],
             ["Second alert while one is pending or just confirmed", "The detector stays in `confirmed` until 5 s of upright posture", "Code review"]],
            "Edge cases", widths=[0.30, 0.43, 0.27], font=8.5)
    fig(d, "02_condition_accuracy.png", "Activity-recognition accuracy under four conditions", width=4.4)


# ---------------------------------------------------------------------------------------------------------------- 7.7
def sec_performance(d):
    d.h2("Performance Testing")
    d.p("All timings were measured on one machine: an Intel Core i5-12500 with 15.7 GB of RAM running Windows 11, using the CPU only (no GPU). Other programs ran on the "
        "same PC during the measurements, which is why the live frame rate is lower than the benchmark frame rate. The model timings come from `ml/eval.py`; the "
        "frame rates and the alert timings come from the smoke test and the live monitor screen.")
    d.table([["Measure", "Result", "Note"],
             ["Pose model, 480 px", f"{LAT['pose_ms_per_frame']} ms per frame", "YOLO11n-pose on the CPU"],
             ["Activity classifier", f"{LAT['classifier_ms_per_window']} ms per window", "123 features, 300 trees, one window at a time"],
             ["Pipeline throughput", f"{LAT['pipeline_fps']} fps", "Benchmark; the live monitor ran at 14.7-15.0 fps beside other applications"],
             ["Impact to confirmation (simulated falls)", f"mean {FALL['detection_latency_s']['mean']} s, median {FALL['detection_latency_s']['median']} s, 95th percentile {FALL['detection_latency_s']['p95']} s, maximum {FALL['detection_latency_s']['max']} s", f"3 s confirmation window; 640 sequences"],
             ["Countdown", f"{LAT['countdown_s']} s (5-300 s configurable)", "Setting"],
             ["Alert delivery (Telegram, email)", "**not measured**", "No credentials configured; recorded as `dispatch_ms` null"],
             ["Impact to alert sent (estimate)", f"about {LAT['end_to_end_s']} s", "Confirmation 4.18 s plus countdown 20 s; delivery time not included"],
             ["Smoke test: detection to sent", "5,199 ms", "With the countdown set to 5 s"],
             ["Activity model training", f"{TM['train_seconds']} s", "9,000 windows, CPU"]],
            "Performance measurements", widths=[0.28, 0.40, 0.32], font=9)
    d.p("The pipeline processes a frame in about 42 ms (29.6 ms for the pose model, 12.4 ms for the classifier once per window), so a PC of this class "
        "handles a single camera in real time. The dominant delay in the alert chain is deliberate: the countdown. The slow tail of the confirmation latency "
        "(95th percentile 9.0 s) comes from the rule that a person who is still struggling on the floor is confirmed after three confirmation windows.")
    fig(d, "07_latency_budget.png", "Where the time goes between a fall and an alert", width=4.4)
    d.p("**Not measured:** behaviour with several cameras, with a long-running monitor over days (memory growth), with a slower CPU, or under heavy load from other "
        "applications beyond what the live demo ran alongside.")


# ---------------------------------------------------------------------------------------------------------------- 7.8
def sec_uat(d):
    d.h2("User Acceptance Testing")
    d.p("**No acceptance test with real users, elderly people or caregivers was carried out.** The team walked through the application as developers: signing in, "
        "adding contacts, starting the monitor on the sample video, watching the fall countdown, pressing 'I'm OK' and letting a countdown expire, and reading the "
        "alerts, report and performance screens (screenshots 01-17). This shows that the flow is complete and understandable to the people who built it; it "
        "is not evidence that a caregiver would find it clear, nor that elderly people would accept a camera in their home.")
    d.p("Questions an acceptance study should answer before any real deployment: is a 20 s countdown the right length (long enough to cancel a false alarm, short "
        "enough in a real emergency), is the skeleton-only view acceptable for privacy, do caregivers tolerate about one false alarm in every four sit-then-lie "
        "events, and does an alert on Telegram reach the family quickly enough in practice.")


# ---------------------------------------------------------------------------------------------------------------- 7.9
def sec_test_limits(d):
    d.h2("Limits of the Testing Done")
    d.bullets([
        "**No automated test suite.** There are no unit tests, no regression tests and no continuous integration. The smoke test is a single scripted path.",
        "**Simulated falls.** The 640 fall and non-fall sequences are built from real poses with a seeded motion model. No real recorded fall video was available, so "
        "the sensitivity of 65.42 % and the specificity of 92.25 % describe the detector on simulated sequences, not on real falls, and are not clinical figures.",
        "**Two classes are generated.** Walking and picking up have no real source, so their near-perfect scores show only that the classifier recognises the generator's motion.",
        "**Small, imbalanced test data.** The standing class has 11 held-out poses; the test windows are built from about 2,000 test poses of three public datasets.",
        "**One seed.** The classifier and the evaluation were run once; the variance across seeds is unknown, and the figures may be a favourable draw.",
        "**Delivery never verified.** Telegram and email delivery were not exercised against the real services, so the end-to-end latency from impact to a delivered message is an estimate that excludes delivery time.",
        "**Smoke-test fragility.** The first attempt failed on a model-loading race, and the test does not assert authentication failures other than a wrong password.",
        "**One machine.** All timing and frame-rate figures come from one PC with other programs running; no other hardware was tried.",
        "**No user study, no real homes, no night-vision or multi-person testing.**"])
