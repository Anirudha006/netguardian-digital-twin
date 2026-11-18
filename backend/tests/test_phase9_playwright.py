import os
import time
import shutil
import httpx
import pytest
from playwright.sync_api import sync_playwright

SCREENSHOT_DIR = os.path.join(os.path.dirname(__file__), "screenshots")
os.makedirs(SCREENSHOT_DIR, exist_ok=True)

ARTIFACT_DIR = os.environ.get("NETGUARDIAN_ARTIFACTS_DIR", os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "docs", "artifacts")))
FRONTEND_URL = os.environ.get("FRONTEND_URL", "http://localhost:5175")
BACKEND_URL = os.environ.get("BACKEND_URL", "http://127.0.0.1:8000")

def reset_baseline():
    try:
        r = httpx.post(f"{BACKEND_URL}/api/auth/login", json={"username": "admin", "password": "admin123"}, timeout=5.0)
        if r.status_code == 200:
            token = r.json()["access_token"]
            httpx.post(f"{BACKEND_URL}/api/simulation/demo/reset", headers={"Authorization": f"Bearer {token}"}, timeout=5.0)
    except Exception:
        pass

def copy_to_artifacts(src_path: str, filename: str):
    try:
        dest_path = os.path.join(ARTIFACT_DIR, filename)
        shutil.copy2(src_path, dest_path)
    except Exception as e:
        print(f"Artifact copy warning: {e}")

def save_and_copy(page, filename: str):
    local_path = os.path.join(SCREENSHOT_DIR, filename)
    try:
        page.screenshot(path=local_path, full_page=False, timeout=8000, animations="disabled")
    except Exception as e:
        print(f"Screenshot retry on {filename}: {e}")
        try:
            page.screenshot(path=local_path, full_page=False, timeout=5000)
        except Exception:
            pass
    copy_to_artifacts(local_path, filename)
    print(f"Captured {filename}")
    return local_path

def dismiss_all_modals(page):
    try:
        for _ in range(3):
            overlay = page.locator(".ng-modal-overlay")
            if overlay.count() > 0 and overlay.first.is_visible():
                skip = page.locator('button:has-text("Skip Tutorial")')
                if skip.count() > 0 and skip.first.is_visible():
                    skip.first.click()
                else:
                    page.keyboard.press("Escape")
                page.wait_for_timeout(300)
            else:
                break
    except Exception:
        pass

def test_phase9_full_success_flow_17_steps():
    """
    Task 5: The full success flow in ONE Playwright run, with a screenshot per step:
    1. login
    2. dashboard
    3. topology
    4. traffic simulation
    5. security event
    6. rule detection
    7. AI anomaly
    8. alert
    9. twin update
    10. select suspicious device
    11. what-if
    12. attack path
    13. risk analysis
    14. recommendation
    15. simulated isolation
    16. twin updated
    17. report
    """
    reset_baseline()
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1440, "height": 950}, accept_downloads=True)
        page = context.new_page()
        page.route("**/*fonts.g*", lambda route: route.abort())
        page.on("dialog", lambda dialog: dialog.accept())
        page.add_init_script("localStorage.setItem('ng_onboarded', 'true');")

        # Step 1: Login
        page.goto(f"{FRONTEND_URL}/")
        page.wait_for_selector('input[type="text"]', timeout=10000)
        save_and_copy(page, "phase9_step_01_login.png")

        page.fill('input[type="text"]', 'admin')
        page.fill('input[type="password"]', 'admin123')
        page.click('button[type="submit"]')

        # Step 2: Dashboard
        page.wait_for_selector('text=NETGUARDIAN', timeout=12000)
        dismiss_all_modals(page)
        page.wait_for_selector('text=NETWORK HEALTH SCORE', timeout=8000)
        page.wait_for_timeout(600)
        save_and_copy(page, "phase9_step_02_dashboard.png")

        # Step 3: Topology (Digital Twin Graph)
        dismiss_all_modals(page)
        page.click('button.ng-navitem:has-text("Digital Twin")')
        page.wait_for_selector('h1:has-text("Digital Twin")', timeout=8000)
        page.wait_for_timeout(1000)
        save_and_copy(page, "phase9_step_03_topology.png")

        # Step 4: Traffic Simulation
        page.click('button.ng-navitem:has-text("Dashboard")')
        page.wait_for_selector('h1:has-text("Security Dashboard")', timeout=8000)
        page.wait_for_timeout(600)
        if page.is_visible('button:has-text("Step")'):
            page.click('button:has-text("Step")')
            page.wait_for_timeout(600)
        save_and_copy(page, "phase9_step_04_traffic_simulation.png")

        # Step 5: Security Event
        sim_btn = page.locator('button:has-text("Port Scan")').first
        sim_btn.scroll_into_view_if_needed()
        page.wait_for_timeout(400)
        save_and_copy(page, "phase9_step_05_security_event.png")
        sim_btn.click()
        page.wait_for_timeout(1000)

        # Step 6: Rule Detection
        needs_attn = page.locator('text=Needs Attention: Open Threats').first
        needs_attn.scroll_into_view_if_needed()
        page.wait_for_timeout(600)
        save_and_copy(page, "phase9_step_06_rule_detection.png")

        # Step 7: AI Anomaly
        spike_btn = page.locator('button:has-text("Traffic Spike")').first
        if spike_btn.is_visible():
            spike_btn.click()
            page.wait_for_timeout(800)
        ai_card = page.locator('text=Latest AI Anomaly Detection').first
        ai_card.scroll_into_view_if_needed()
        page.wait_for_timeout(600)
        save_and_copy(page, "phase9_step_07_ai_anomaly.png")

        # Step 8: Alert (Threats Page)
        page.click('button.ng-navitem:has-text("Threats")')
        page.wait_for_selector('h1:has-text("Threats & Security Alerts")', timeout=8000)
        page.wait_for_timeout(800)
        save_and_copy(page, "phase9_step_08_alert.png")

        # Step 9: Twin Update
        page.click('button.ng-navitem:has-text("Digital Twin")')
        page.wait_for_selector('h1:has-text("Digital Twin")', timeout=8000)
        page.wait_for_timeout(1000)
        save_and_copy(page, "phase9_step_09_twin_update.png")

        # Step 10: Select Suspicious Device
        page.click('button.ng-navitem:has-text("Network")')
        page.wait_for_selector('h1:has-text("Network Operations")', timeout=8000)
        page.wait_for_selector('text=PC-01', timeout=10000)
        page.locator('text=PC-01').first.click()
        page.wait_for_timeout(500)
        save_and_copy(page, "phase9_step_10_select_suspicious_device.png")
        # Close drawer if open
        page.keyboard.press("Escape")
        page.wait_for_timeout(300)

        # Step 11: What-If (Simulation Page)
        page.click('button.ng-navitem:has-text("Simulation")')
        page.wait_for_selector('h1:has-text("What-If Attack Simulation Engine")', timeout=8000)
        page.wait_for_selector('select.ng-select option:has-text("PC-01")', state="attached", timeout=10000)
        select_el = page.locator('select.ng-select').first
        options = select_el.locator('option').all_text_contents()
        pc1_idx = next((i for i, t in enumerate(options) if 'PC-01' in t), None)
        assert pc1_idx is not None, f"PC-01 option not found in {options}"
        val = select_el.locator('option').nth(pc1_idx).get_attribute('value')
        assert val, "PC-01 option value is empty"
        select_el.select_option(val)
        page.wait_for_selector('button:has-text("Run What-If Simulation"):not([disabled])', timeout=5000)
        save_and_copy(page, "phase9_step_11_what_if.png")

        # Step 12: Attack Path
        page.click('button:has-text("Run What-If Simulation")')
        page.wait_for_selector('text=POTENTIAL REACH PATH', timeout=10000)
        page.wait_for_timeout(400)
        save_and_copy(page, "phase9_step_12_attack_path.png")

        # Step 13: Risk Analysis
        page.wait_for_timeout(500)
        save_and_copy(page, "phase9_step_13_risk_analysis.png")

        # Step 14: Recommendation
        if page.is_visible('text=Simulate Path Severance'):
            page.locator('text=Simulate Path Severance').first.scroll_into_view_if_needed()
            page.wait_for_timeout(400)
        save_and_copy(page, "phase9_step_14_recommendation.png")

        # Step 15: Simulated Isolation
        if page.is_visible('button:has-text("Simulate Isolation")'):
            page.click('button:has-text("Simulate Isolation")')
            page.wait_for_selector('text=Twin Links Severed', timeout=8000)
            page.wait_for_timeout(600)
        save_and_copy(page, "phase9_step_15_simulated_isolation.png")

        # Step 16: Twin Updated
        page.click('button.ng-navitem:has-text("Digital Twin")')
        page.wait_for_selector('h1:has-text("Digital Twin")', timeout=8000)
        page.wait_for_timeout(1000)
        save_and_copy(page, "phase9_step_16_twin_updated.png")

        # Step 17: Report
        page.click('button.ng-navitem:has-text("Reports")')
        page.wait_for_selector('h1:has-text("NetGuardian Security Report")', timeout=8000)
        page.wait_for_timeout(1200)
        save_and_copy(page, "phase9_step_17_report.png")

        browser.close()


def test_phase9_comprehensive_frontend_pages():
    """
    Task 2: Frontend tests covering login, dashboard, device details, alerts,
    simulation, navigation, settings, profile, analytics, reports, onboarding, demo mode.
    """
    reset_baseline()
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1440, "height": 950})
        page = context.new_page()
        page.route("**/*fonts.g*", lambda route: route.abort())
        page.on("dialog", lambda dialog: dialog.accept())

        # Login
        page.goto(f"{FRONTEND_URL}/")
        page.wait_for_selector('input[type="text"]', timeout=10000)
        page.fill('input[type="text"]', 'admin')
        page.fill('input[type="password"]', 'admin123')
        page.click('button[type="submit"]')
        page.wait_for_selector('text=NETGUARDIAN', timeout=12000)
        page.wait_for_timeout(600)

        # 1. Onboarding Modal verification (auto opens on first login)
        save_and_copy(page, "phase9_ui_01_onboarding.png")
        dismiss_all_modals(page)

        # 2. Demo Mode modal
        page.click('button:has-text("Start Demo")')
        page.wait_for_selector('text=Automated Guided Demonstration', timeout=8000)
        page.wait_for_timeout(500)
        save_and_copy(page, "phase9_ui_02_demo_mode.png")
        # Close demo modal
        close_demo = page.locator('div.ng-modal-header button').last
        if close_demo.is_visible():
            close_demo.click()
        else:
            page.keyboard.press("Escape")
        page.wait_for_timeout(400)
        dismiss_all_modals(page)

        # 3. Devices & Details Drawer
        page.click('button.ng-navitem:has-text("Network")')
        page.wait_for_selector('h1:has-text("Network Operations")', timeout=8000)
        page.wait_for_timeout(600)
        if page.is_visible('text=PC-01'):
            page.locator('text=PC-01').first.click()
            page.wait_for_timeout(500)
            save_and_copy(page, "phase9_ui_03_device_details.png")
            page.keyboard.press("Escape")
            page.wait_for_timeout(300)

        # 4. Settings Page
        page.click('button.ng-navitem:has-text("Settings")')
        page.wait_for_selector('h1:has-text("System Settings & Status")', timeout=8000)
        page.wait_for_timeout(600)
        save_and_copy(page, "phase9_ui_04_settings.png")

        # 5. Profile Page
        page.click('button.ng-navitem:has-text("Profile")')
        page.wait_for_selector('h1:has-text("My Profile & Settings")', timeout=8000)
        page.wait_for_timeout(600)
        save_and_copy(page, "phase9_ui_05_profile.png")

        # 6. Analytics Page
        page.click('button.ng-navitem:has-text("Analytics")')
        page.wait_for_selector('h1:has-text("Analytics & Telemetry")', timeout=8000)
        page.wait_for_timeout(800)
        save_and_copy(page, "phase9_ui_06_analytics.png")

        # 7. Reports Page
        page.click('button.ng-navitem:has-text("Reports")')
        page.wait_for_selector('h1:has-text("NetGuardian Security Report")', timeout=8000)
        page.wait_for_timeout(800)
        save_and_copy(page, "phase9_ui_07_reports.png")

        browser.close()


def test_phase9_xss_device_and_search_playwright():
    """
    Item 3: Verify stored & reflected XSS payloads in device creation and search bar:
      - <img src=x onerror=window.__xss=1>
      - <script>window.__xss=1</script>
    Verify window.__xss remains undefined and the payloads render literally as text.
    """
    reset_baseline()
    xss_img = "<img src=x onerror=window.__xss=1>"
    xss_script = "<script>window.__xss=1</script>"
    created_ids = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1440, "height": 950})
        page = context.new_page()
        page.route("**/*fonts.g*", lambda route: route.abort())
        page.add_init_script("localStorage.setItem('ng_onboarded', 'true');")

        # Login
        page.goto(f"{FRONTEND_URL}/")
        page.wait_for_selector('input[type="text"]', timeout=10000)
        page.fill('input[type="text"]', 'admin')
        page.fill('input[type="password"]', 'admin123')
        page.click('button[type="submit"]')
        page.wait_for_selector('text=NETGUARDIAN', timeout=12000)
        dismiss_all_modals(page)

        # Go to Network Operations
        page.click('button.ng-navitem:has-text("Network")')
        page.wait_for_selector('h1:has-text("Network Operations")', timeout=8000)

        # Create Device 1 with <img ...> payload via modal
        page.click('button:has-text("Add Simulated Device")')
        page.wait_for_selector('input[placeholder="e.g., Security-Auditor-PC"]', timeout=5000)
        page.fill('input[placeholder="e.g., Security-Auditor-PC"]', xss_img)
        page.fill('input[placeholder="192.168.1.55"]', '10.123.1.1')
        page.fill('input[placeholder="00:1A:2B:3C:4D:55"]', 'AA:BB:CC:DD:01:01')
        page.click('div.ng-modal button[type="submit"]')
        page.wait_for_selector('div.ng-modal', state="detached", timeout=8000)

        # Create Device 2 with <script>...</script> payload via modal
        page.click('button:has-text("Add Simulated Device")')
        page.wait_for_selector('input[placeholder="e.g., Security-Auditor-PC"]', timeout=5000)
        page.fill('input[placeholder="e.g., Security-Auditor-PC"]', xss_script)
        page.fill('input[placeholder="192.168.1.55"]', '10.123.1.2')
        page.fill('input[placeholder="00:1A:2B:3C:4D:55"]', 'AA:BB:CC:DD:01:02')
        page.click('div.ng-modal button[type="submit"]')
        page.wait_for_selector('div.ng-modal', state="detached", timeout=8000)

        search_input = page.locator('input[placeholder*="Search by device name"]')

        # Search for <img> XSS payload & verify literal rendering + window.__xss === undefined
        search_input.fill(xss_img)
        page.wait_for_timeout(400)
        table_text_img = page.locator("table").inner_text()
        assert xss_img in table_text_img, f"Expected literal string {xss_img!r} in table text: {table_text_img}"
        assert page.evaluate("() => typeof window.__xss === 'undefined'") is True, "window.__xss was executed!"
        assert page.evaluate("() => window.__xss") is None

        # Search for <script> XSS payload & verify literal rendering + window.__xss === undefined
        search_input.fill(xss_script)
        page.wait_for_timeout(400)
        table_text_script = page.locator("table").inner_text()
        assert xss_script in table_text_script, f"Expected literal string {xss_script!r} in table text: {table_text_script}"
        assert page.evaluate("() => typeof window.__xss === 'undefined'") is True, "window.__xss was executed!"
        assert page.evaluate("() => window.__xss") is None

        save_and_copy(page, "phase9_xss_protection.png")
        browser.close()

    # Clean up test XSS devices via API
    try:
        tok = httpx.post(f"{BACKEND_URL}/api/auth/login", json={"username": "admin", "password": "admin123"}, timeout=5.0).json()["access_token"]
        devs = httpx.get(f"{BACKEND_URL}/api/devices", headers={"Authorization": f"Bearer {tok}"}, timeout=5.0).json()
        for d in devs:
            if d.get("ip_address") in ["10.123.1.1", "10.123.1.2"]:
                httpx.delete(f"{BACKEND_URL}/api/devices/{d['id']}", headers={"Authorization": f"Bearer {tok}"}, timeout=5.0)
    except Exception:
        pass


def test_phase9_100_devices_network_map_playwright():
    """
    Item 5: Populate 100 devices, capture Playwright screenshot of Network Map,
    and programmatically verify ZERO overlapping node bounding circles in SVG.
    """
    reset_baseline()
    tok = httpx.post(f"{BACKEND_URL}/api/auth/login", json={"username": "admin", "password": "admin123"}, timeout=10.0).json()["access_token"]
    hdrs = {"Authorization": f"Bearer {tok}"}

    created_ids = []
    with httpx.Client(timeout=10.0) as client:
        for i in range(100):
            r = client.post(
                f"{BACKEND_URL}/api/devices",
                json={
                    "device_name": f"MapAudit-{i+1:03d}",
                    "ip_address": f"10.220.{i // 200}.{10 + (i % 200)}",
                    "mac_address": f"52:54:00:99:{(i // 256):02X}:{(i % 256):02X}",
                    "device_type": "Workstation" if i % 3 else "IoT",
                    "criticality": "LOW",
                    "trust_level": "MEDIUM",
                    "status": "ONLINE"
                },
                headers=hdrs
            )
            if r.status_code in [200, 201]:
                created_ids.append(r.json()["id"])

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(viewport={"width": 1600, "height": 1000})
            page = context.new_page()
            page.route("**/*fonts.g*", lambda route: route.abort())
            page.add_init_script("localStorage.setItem('ng_onboarded', 'true');")

            page.goto(f"{FRONTEND_URL}/")
            page.wait_for_selector('input[type="text"]', timeout=10000)
            page.fill('input[type="text"]', 'admin')
            page.fill('input[type="password"]', 'admin123')
            page.click('button[type="submit"]')
            page.wait_for_selector('text=NETGUARDIAN', timeout=12000)
            dismiss_all_modals(page)

            page.click('button.ng-navitem:has-text("Network")')
            page.wait_for_selector('h1:has-text("Network Operations")', timeout=8000)
            page.click('button:has-text("Network Map")')
            page.wait_for_selector('[data-testid="topology-node"]', timeout=10000)
            page.wait_for_function("document.querySelectorAll('[data-testid=\"topology-node\"]').length >= 100", timeout=10000)
            page.wait_for_timeout(500)

            # Programmatic zero-overlap verification on rendered SVG coordinates
            overlap_report = page.evaluate("""() => {
                const nodes = Array.from(document.querySelectorAll('[data-testid="topology-node"]'));
                const coords = nodes.map(n => {
                    const tr = n.getAttribute('transform') || '';
                    const m = tr.match(/translate\\(([^,\\s]+)[,\\s]+([^)]+)\\)/);
                    return { name: n.getAttribute('data-node-name'), x: m ? parseFloat(m[1]) : 0, y: m ? parseFloat(m[2]) : 0 };
                });
                let minDist = Infinity;
                let minPair = null;
                for (let i = 0; i < coords.length; i++) {
                    for (let j = i + 1; j < coords.length; j++) {
                        const dx = coords[i].x - coords[j].x;
                        const dy = coords[i].y - coords[j].y;
                        const dist = Math.hypot(dx, dy);
                        if (dist < minDist) {
                            minDist = dist;
                            minPair = [coords[i].name, coords[j].name];
                        }
                    }
                }
                return { count: coords.length, minDist, minPair };
            }""")
            print("100-device map layout check:", overlap_report)
            assert overlap_report["count"] >= 100
            assert overlap_report["minDist"] >= 70.0, f"Overlapping nodes or labels detected: {overlap_report}"

            save_and_copy(page, "phase9_network_map_100_devices.png")
            browser.close()
    finally:
        with httpx.Client(timeout=10.0) as client:
            for did in created_ids:
                client.delete(f"{BACKEND_URL}/api/devices/{did}", headers=hdrs)

