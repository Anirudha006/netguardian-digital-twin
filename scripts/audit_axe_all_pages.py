import os
import sys
import time
import json
from playwright.sync_api import sync_playwright

AXE_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "frontend", "node_modules", "axe-core", "axe.min.js"))
FRONTEND_URL = os.environ.get("FRONTEND_URL", "http://localhost:5175")
BACKEND_URL = os.environ.get("BACKEND_URL", "http://127.0.0.1:8000")

PAGES = [
    ("Login Page", None, 'input[placeholder="Enter username"]'),
    ("Dashboard", "Dashboard", 'h1:has-text("Security Posture Dashboard")'),
    ("Network Inventory", "Network", 'h1:has-text("Network Inventory")'),
    ("Digital Twin", "Digital Twin", 'h1:has-text("Digital Twin")'),
    ("Threats", "Threats", 'h1:has-text("Threats & Security Alerts")'),
    ("What-If Simulation", "Simulation", 'h1:has-text("What-If Attack Simulation Engine")'),
    ("Analytics", "Analytics", 'h1:has-text("Network Analytics & Telemetry")'),
    ("Reports", "Reports", 'h1:has-text("Security Audit Reports")'),
    ("Settings", "Settings", 'h1:has-text("System Settings & Status")'),
    ("Profile", "Profile", 'h1:has-text("User Profile & Credentials")'),
    ("Help", "Help", 'h1:has-text("Help & Documentation Center")')
]

def main():
    if not os.path.exists(AXE_PATH):
        print(f"ERROR: axe.min.js not found at {AXE_PATH}")
        sys.exit(1)

    with open(AXE_PATH, "r", encoding="utf-8") as f:
        axe_js = f.read()

    results = {}

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1440, "height": 900})
        page = context.new_page()

        # Step 1: Login Page
        context.clear_cookies()
        page.goto(FRONTEND_URL, wait_until="networkidle")
        page.evaluate("() => { localStorage.clear(); sessionStorage.clear(); }")
        page.reload(wait_until="networkidle")
        time.sleep(1)

        # Audit Login Page
        page.evaluate(axe_js)
        res_login = page.evaluate("axe.run({ runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa'] } })")
        results["Login Page"] = res_login.get("violations", [])

        # Perform Login
        page.fill('input[placeholder="Enter username"]', "admin")
        page.fill('input[placeholder="Enter password"]', "admin123")
        page.click('button[type="submit"]')

        try:
            skip_btn = page.locator('button:has-text("Skip Tutorial")')
            skip_btn.wait_for(state="visible", timeout=3000)
            skip_btn.click()
            time.sleep(0.5)
        except Exception:
            pass

        # Audit other 10 pages
        for page_name, nav_label, ready_selector in PAGES[1:]:
            if nav_label:
                nav_btn = page.locator(f'nav.ng-navlist button:has-text("{nav_label}")').first
                if nav_btn.is_visible():
                    nav_btn.click()
                else:
                    print(f"Warning: nav button {nav_label} not found")
            
            try:
                page.wait_for_selector(ready_selector, timeout=6000)
            except Exception:
                pass
            time.sleep(1)

            # Inject and run axe
            page.evaluate(axe_js)
            res = page.evaluate("axe.run({ runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa'] } })")
            results[page_name] = res.get("violations", [])

        browser.close()

    print("\n================ AXE-CORE ACCESSIBILITY AUDIT SUMMARY (11 PAGES) ================")
    total_violations = 0
    total_serious_critical = 0

    for name, v_list in results.items():
        critical = [v for v in v_list if v.get("impact") == "critical"]
        serious = [v for v in v_list if v.get("impact") == "serious"]
        moderate = [v for v in v_list if v.get("impact") == "moderate"]
        minor = [v for v in v_list if v.get("impact") == "minor"]
        total_violations += len(v_list)
        total_serious_critical += len(critical) + len(serious)

        print(f"\n[{name}] Total Violations: {len(v_list)} (Critical: {len(critical)}, Serious: {len(serious)}, Moderate: {len(moderate)}, Minor: {len(minor)})")
        if critical or serious:
            for v in critical + serious:
                print(f"  - [{v.get('impact').upper()}] {v.get('id')}: {v.get('help')} ({len(v.get('nodes', []))} instances)")

    print(f"\nOVERALL SUMMARY: {total_violations} total violations across all 11 pages ({total_serious_critical} Critical/Serious).")

if __name__ == "__main__":
    main()
