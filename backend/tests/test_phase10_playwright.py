import os
import httpx
from playwright.sync_api import sync_playwright

SCREENSHOT_DIR = os.path.join(os.path.dirname(__file__), "screenshots")
os.makedirs(SCREENSHOT_DIR, exist_ok=True)

FRONTEND_URL = os.environ.get("FRONTEND_URL", "http://localhost:5175")
BACKEND_URL = os.environ.get("BACKEND_URL", "http://127.0.0.1:8000")


def _reset_baseline():
    try:
        r = httpx.post(
            f"{BACKEND_URL}/api/auth/login",
            json={"username": "admin", "password": "admin123"},
            timeout=5.0,
        )
        if r.status_code == 200:
            token = r.json()["access_token"]
            httpx.post(
                f"{BACKEND_URL}/api/simulation/demo/reset",
                headers={"Authorization": f"Bearer {token}"},
                timeout=5.0,
            )
    except Exception:
        pass


def _dismiss_modals(page):
    for _ in range(3):
        overlay = page.locator(".ng-modal-overlay")
        if overlay.count() > 0 and overlay.first.is_visible():
            skip = page.locator('button:has-text("Skip Tutorial")')
            if skip.count() > 0 and skip.first.is_visible():
                skip.first.click()
            else:
                page.keyboard.press("Escape")
            page.wait_for_timeout(250)
        else:
            break


def _assert_light_and_no_overflow(page, label: str):
    metrics = page.evaluate(
        """() => {
            const bg = getComputedStyle(document.body).backgroundColor;
            return {
                bg,
                scrollWidth: document.documentElement.scrollWidth,
                innerWidth: window.innerWidth,
            };
        }"""
    )
    # Light theme check (#f8fafc -> rgb(248, 250, 252))
    assert "248, 250, 252" in metrics["bg"] or "255, 255, 255" in metrics["bg"], (
        f"{label}: expected light background, got {metrics['bg']}"
    )
    assert metrics["scrollWidth"] <= metrics["innerWidth"] + 2, (
        f"{label}: horizontal overflow at 768px ({metrics['scrollWidth']} > {metrics['innerWidth']})"
    )


def test_phase10_ui_polish_tablet_768px():
    """
    Phase 10 Task 1 verification:
    - Light theme only across Login + all 10 authenticated views
    - 768px tablet layout checked with zero horizontal overflow + screenshots
    - "What does this mean?" tooltip interaction
    - Help page content + prominent Start Demo launch
    """
    _reset_baseline()

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 768, "height": 1024})
        page = context.new_page()
        page.route("**/*fonts.g*", lambda route: route.abort())
        page.add_init_script("localStorage.setItem('ng_onboarded', 'true');")

        # 1. Login page at 768px
        page.goto(FRONTEND_URL, wait_until="domcontentloaded")
        page.wait_for_selector('input[placeholder="Enter username"]', timeout=10000)
        page.wait_for_timeout(400)
        _assert_light_and_no_overflow(page, "login")
        page.screenshot(path=os.path.join(SCREENSHOT_DIR, "phase10_tablet_01_login.png"))

        # Log in as admin
        page.fill('input[placeholder="Enter username"]', "admin")
        page.fill('input[placeholder="Enter password"]', "admin123")
        page.click('button[type="submit"]')
        page.wait_for_selector("header.ng-navbar", timeout=10000)
        page.wait_for_timeout(600)
        _dismiss_modals(page)

        # Verify tooltips work on Dashboard
        tooltip_btn = page.locator('button.ng-tooltip-btn').first
        tooltip_btn.wait_for(state="visible", timeout=5000)
        tooltip_btn.click()
        popover = page.locator('[role="tooltip"]')
        assert popover.is_visible(), "Tooltip popover did not open on click"
        tooltip_btn.click()  # close

        # Visit all 10 authenticated nav tabs at 768px
        nav_tabs = [
            ("Dashboard", "02_dashboard"),
            ("Network", "03_devices"),
            ("Digital Twin", "04_digital_twin"),
            ("Threats", "05_threats"),
            ("Simulation", "06_what_if"),
            ("Analytics", "07_analytics"),
            ("Reports", "08_reports"),
            ("Settings", "09_settings"),
            ("Profile", "10_profile"),
            ("Help", "11_help"),
        ]

        for label, slug in nav_tabs:
            nav_btn = page.locator(f"header.ng-navbar button:has-text('{label}')").first
            nav_btn.click()
            page.wait_for_timeout(700)
            _assert_light_and_no_overflow(page, slug)
            page.screenshot(path=os.path.join(SCREENSHOT_DIR, f"phase10_tablet_{slug}.png"))

        # On Help page, verify Start Demo button exists and opens the Guided Demo modal
        start_demo_btn = page.locator('main button:has-text("Start Demo")').first
        assert start_demo_btn.is_visible(), "Start Demo button not visible on Help page"
        start_demo_btn.click()
        page.wait_for_selector(".ng-modal-overlay", timeout=5000)
        modal_text = page.locator(".ng-modal-overlay").inner_text()
        assert "12" in modal_text or "Demo" in modal_text

        browser.close()
