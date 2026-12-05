"""Capture real screenshots of CareWatch at 1440x900 into docs/screenshots (system python + playwright).

Prereq: backend :8208 and frontend :5208 running. Drives the real pipeline with data/sample/demo_fall.mp4.
"""
import time
from pathlib import Path

import requests
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "screenshots"
OUT.mkdir(parents=True, exist_ok=True)
VIDEO = str(ROOT / "data" / "sample" / "demo_fall.mp4")
API = "http://127.0.0.1:8208/api"
WEB = "http://localhost:5208"
S = requests.Session()


def call(m, p, **kw):
    r = S.request(m, API + p, timeout=60, **kw)
    r.raise_for_status()
    return r.json()


def wait_state(pred, timeout=40):
    t0 = time.time()
    while time.time() - t0 < timeout:
        st = call("GET", "/monitor/state")
        if pred(st):
            return st
        time.sleep(0.25)
    return None


def main():
    tok = call("POST", "/auth/login", json={"email": "demo@carewatch.app", "password": "CareWatch123"})["token"]
    S.headers["Authorization"] = f"Bearer {tok}"
    # contacts (placeholders - no real addresses)
    have = {c["name"] for c in call("GET", "/contacts")}
    for n, rel, em, tg in [("Anita Sharma", "Daughter", "anita.family@example.com", "100200301"),
                           ("Ravi Sharma", "Son", "ravi.family@example.com", ""),
                           ("Meera Nair", "Neighbour", "", "100200302")]:
        if n not in have:
            call("POST", "/contacts", json={"name": n, "relation": rel, "email": em, "telegram_chat_id": tg})
    call("PUT", "/settings", json={"countdown_seconds": 20, "confirm_seconds": 3, "privacy_mode": True,
                                   "room_name": "Living room"})

    with sync_playwright() as p:
        b = p.chromium.launch(channel="chrome", args=["--use-gl=swiftshader", "--enable-unsafe-swiftshader"])
        pg = b.new_page(viewport={"width": 1440, "height": 900})

        def shot(name, wait=1.2):
            time.sleep(wait)
            pg.screenshot(path=str(OUT / f"{name}.png"))
            print("shot", name)

        pg.goto(WEB, wait_until="domcontentloaded")
        shot("01_landing", 8)
        pg.mouse.wheel(0, 900)
        shot("02_landing_features", 2.5)
        pg.goto(WEB + "/login", wait_until="domcontentloaded")
        shot("03_login", 2)
        pg.fill('input[type="email"]', "demo@carewatch.app")
        pg.fill('input[type="password"]', "CareWatch123")
        shot("04_login_filled", 0.5)
        pg.click('button[type="submit"]')
        pg.wait_for_url("**/app/**", timeout=20000)
        time.sleep(2)
        shot("05_monitor_idle", 1.5)

        # monitoring: standing -> fall -> countdown -> I'm OK
        call("POST", "/monitor/start", json={"source": VIDEO})
        wait_state(lambda s: s["running"] and s["fps"] > 0 and s["activity"] in ("standing", "walking", "picking_up"), 40)
        shot("06_monitor_standing", 0.5)
        st = wait_state(lambda s: s.get("alert"), 40)
        time.sleep(1.5)
        shot("07_fall_countdown", 0.3)
        if st and st.get("alert"):
            call("POST", f"/alerts/{st['alert']['id']}/ok")
        shot("08_after_im_ok", 1.5)
        call("POST", "/monitor/stop")

        # second fall: let the countdown expire so the alert is dispatched
        call("POST", "/monitor/start", json={"source": VIDEO})
        st = wait_state(lambda s: s.get("alert"), 45)
        aid = st["alert"]["id"] if st else None
        t0 = time.time()
        while aid and time.time() - t0 < 40:
            a = next(x for x in call("GET", "/alerts") if x["id"] == aid)
            if a["status"] in ("sent", "undelivered"):
                break
            time.sleep(0.5)
        shot("09_monitor_lying", 1.0)
        call("POST", "/monitor/stop")
        call("POST", "/alerts/test")

        for name, path in [("10_alerts", "alerts"), ("12_contacts", "contacts"),
                           ("13_report", "report"), ("14_performance", "performance")]:
            pg.goto(f"{WEB}/app/{path}", wait_until="domcontentloaded")
            shot(name, 4)
            if path == "performance":
                pg.mouse.wheel(0, 800)
                shot("15_performance_2", 2)
                pg.mouse.wheel(0, 800)
                shot("16_performance_3", 2)
            if path == "report":
                pg.mouse.wheel(0, 700)
                shot("13b_report_2", 1.5)
            if path == "alerts":
                pg.mouse.wheel(0, 600)
                shot("11_alerts_2", 1.2)
        pg.goto(f"{WEB}/app/contacts", wait_until="domcontentloaded")
        time.sleep(3)
        try:
            pg.get_by_text("Add contact").first.click()
            shot("17_contact_form", 1.2)
        except Exception as e:
            print("no modal", e)
        b.close()


if __name__ == "__main__":
    main()
