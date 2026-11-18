import os
import sys
import time
import json
import pytest
from playwright.sync_api import sync_playwright

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
AXE_PATH = os.path.join(ROOT_DIR, "frontend", "node_modules", "axe-core", "axe.min.js")
DOCS_DIR = os.path.join(ROOT_DIR, "docs")
AXE_RESULTS_JSON = os.path.join(DOCS_DIR, "axe_results.json")

FRONTEND_URL = os.environ.get("FRONTEND_URL")
BACKEND_URL = os.environ.get("BACKEND_URL")

PAGES_NAV = [
    ("Login Page", None, 'input[type="text"]'),
    ("Dashboard", "Dashboard", 'h1:has-text("Security Dashboard")'),
    ("Network Inventory", "Network", 'h1:has-text("Network Operations")'),
    ("Digital Twin", "Digital Twin", 'h1:has-text("Digital Twin")'),
    ("Threats", "Threats", 'h1:has-text("Threats & Security Alerts")'),
    ("What-If Simulation", "Simulation", 'h1:has-text("What-If Attack Simulation Engine")'),
    ("Analytics", "Analytics", 'h1:has-text("Analytics & Telemetry")'),
    ("Reports", "Reports", 'h1:has-text("NetGuardian Security Report")'),
    ("Settings", "Settings", 'h1:has-text("System Settings & Status")'),
    ("Profile", "Profile", 'h1:has-text("My Profile & Settings")'),
    ("Help", "Help", 'h1:has-text("Help Center & Platform Guide")')
]

def test_axe_accessibility_all_11_views_playwright():
    """
    Automated axe-core accessibility audit across all 11 application views using real navigation.
    Saves raw violations JSON to docs/axe_results.json and asserts zero critical or serious violations.
    """
    if not FRONTEND_URL or not BACKEND_URL:
        pytest.skip("Test harness URL environment variables (FRONTEND_URL, BACKEND_URL) required; dev servers must never be touched directly.")

    assert os.path.exists(AXE_PATH), f"axe.min.js not found at {AXE_PATH}"
    with open(AXE_PATH, "r", encoding="utf-8") as f:
        axe_js = f.read()

    os.makedirs(DOCS_DIR, exist_ok=True)
    all_results = {}

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1440, "height": 900})
        page = context.new_page()

        # 1. Login Page Audit
        context.clear_cookies()
        page.goto(FRONTEND_URL, wait_until="networkidle")
        page.evaluate("() => { localStorage.clear(); sessionStorage.clear(); }")
        page.reload(wait_until="networkidle")
        page.wait_for_selector('input[placeholder="Enter username"]', timeout=10000)
        time.sleep(1)

        page.evaluate(axe_js)
        res_login = page.evaluate("axe.run({ runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa'] } })")
        all_results["Login Page"] = res_login.get("violations", [])

        # Perform Login
        page.fill('input[placeholder="Enter username"]', "admin")
        page.fill('input[placeholder="Enter password"]', "admin123")
        page.click('button[type="submit"]')

        try:
            skip_btn = page.locator('button:has-text("Skip Tutorial")')
            skip_btn.wait_for(state="visible", timeout=4000)
            skip_btn.click()
            time.sleep(0.5)
        except Exception:
            pass

        # 2-11. Audit the remaining 10 pages using real UI navigation
        for page_name, nav_label, ready_selector in PAGES_NAV[1:]:
            if nav_label:
                nav_btn = page.locator(f'nav.ng-navlist button:has-text("{nav_label}")').first
                assert nav_btn.is_visible(), f"Navigation button for {nav_label} must be visible"
                nav_btn.click()

            page.wait_for_selector(ready_selector, timeout=10000)
            time.sleep(1)

            # Inject axe and execute audit
            page.evaluate(axe_js)
            res = page.evaluate("axe.run({ runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa'] } })")
            all_results[page_name] = res.get("violations", [])

        browser.close()

    # Save raw JSON to docs/axe_results.json
    with open(AXE_RESULTS_JSON, "w", encoding="utf-8") as f:
        json.dump(all_results, f, indent=2)
    print(f"\n[Axe Audit] Saved raw results to {AXE_RESULTS_JSON}")

    # Evaluate violations count
    critical_count = 0
    serious_count = 0
    total_violations = 0

    print("\n" + "=" * 80)
    print("AXE-CORE ACCESSIBILITY AUDIT SUMMARY (11 VIEWS)")
    print("=" * 80)
    for name, v_list in all_results.items():
        c_list = [v for v in v_list if v.get("impact") == "critical"]
        s_list = [v for v in v_list if v.get("impact") == "serious"]
        m_list = [v for v in v_list if v.get("impact") in ["moderate", "minor"]]
        critical_count += len(c_list)
        serious_count += len(s_list)
        total_violations += len(v_list)
        print(f"  {name:25} | Critical: {len(c_list)} | Serious: {len(s_list)} | Moderate/Minor: {len(m_list)} | Total: {len(v_list)}")
    print("=" * 80)
    print(f"TOTAL: {total_violations} violations across 11 views (Critical: {critical_count}, Serious: {serious_count})")
    print("=" * 80 + "\n")

    assert critical_count == 0, f"Found {critical_count} critical accessibility violations"
    assert serious_count == 0, f"Found {serious_count} serious accessibility violations"
