# Chapter 11: Testing and Verification

## 11.1 Test Isolation Architecture
Every automated test executes against ephemeral temporary SQLite databases (`ng_pytest_api_*.db` and `ng_pytest_pw_*.db`) configured in [`backend/tests/conftest.py`](../../backend/tests/conftest.py). SHA-256 verification before and after executing the complete 130-test suite (`docs/test_output_phase10.txt`) confirmed bit-for-bit identity on both development database files:
- Root `netguardian.db`: `D43D1E46F28B350FDF09D2C2E38E1202940978E7C52FF7C80896BF4B5C1B428F` (unchanged)
- Backend `backend/netguardian.db`: `E17D7BBA238A56A9E3CEB8CC6101B9F7A3FED58D6C8834D860CCB85D9D5035E0` (unchanged)

## 11.2 Latest Full-Suite Pytest Execution Summary (`docs/test_output_phase10.txt`)
The complete test suite verifies 130 automated tests across 17 modules: **`130 PASSED (100%)`**, **`0 FAILED`**, **`0 DESELECTED`**, **`0 IGNORED`** with complete database isolation:

> [!NOTE]
> **Audit Reconciliation on Test Counts**: Earlier phase reporting cited 138 tests (133 passed, 5 failed due to port collisions). The 9 legacy individual scripts (`test_100_devices_playwright.py`, `test_phase2_playwright.py` through `test_phase7b_playwright.py`, and `test_e2e_playwright.py`) were previously ignored in `pytest.ini`. These superseded files were cleanly deleted because their coverage is fully consolidated into `test_phase9_playwright.py` (17-step flow, 100 devices, and XSS), `test_phase8_playwright.py` (analytics and reporting), `test_phase10_playwright.py` (tablet layout), and `test_axe_playwright.py` (WCAG 2.1 AA audit). All `--ignore` flags in `pytest.ini` were removed.

| Suite Group | Modules Included | Passed | Failed | Notes |
| :--- | :--- | :---: | :---: | :--- |
| **Backend, API, ML, Twin & Parity** | `test_backend.py` (20), `test_phase2.py` (10), `test_phase3.py` (10), `test_phase4.py` (11), `test_phase5.py` (9), `test_phase6.py` (9), `test_phase7a.py` (6), `test_phase7b.py` (8), `test_phase8.py` (9), `test_phase9.py` (21), `test_phase10.py` (2), `test_security_audit.py` (4), `test_soak.py` (3) | **123** | **0** | 100% pass rate across all API, detection, risk/health, security, soak, methodology parity, and OpenAPI checks |
| **Playwright Browser & Accessibility E2E** | `test_axe_playwright.py` (1), `test_phase8_playwright.py` (1), `test_phase9_playwright.py` (4), `test_phase10_playwright.py` (1) | **7** | **0** | 100% pass rate verifying the 17-step flow, 100-device topology map, XSS protection, CSP headers, live recovery, analytics charts, 768px tablet layout, and automated axe-core WCAG 2.1 AA compliance |

*(Additionally, `vite build` for the React frontend succeeded cleanly in `7.19s` transforming `2,400` modules with `0` errors.)*

## 11.3 Backend Code Coverage (`pytest-cov`, `3,372` Statements, `88%` Total)
Observed module coverage from `docs/test_output_phase10.txt`:
- **100% Covered:** `config.py`, `dashboard.py`, `audit_service.py`, `feature_extractor.py`, `seed_data.py`, `time_utils.py`, and all SQLAlchemy `models/*` & Pydantic `schemas/*`.
- **90%–99% Covered:** `routes/analytics.py` (`98%`), `routes/traffic.py` (`98%`), `simulation/scenario_manager.py` (`98%`), `collector/live_collector.py` (`97%`), `services/health_calculator.py` (`95%`), `ml/explainer.py` (`94%`), `routes/digital_twin.py` (`94%`), `database.py` (`93%`), `routes/reports.py` (`93%`), `main.py` (`91%`), `ml/model.py` (`91%`), `routes/collector.py` (`91%`), `routes/settings.py` (`90%`).
- **80%–89% Covered:** `digital_twin/twin_engine.py` (`89%`), `simulation/traffic_generator.py` (`88%`), `routes/auth.py` (`87%`), `services/auth_service.py` (`87%`), `routes/devices.py` (`86%`), `detection/rule_engine.py` (`82%`), `routes/alerts.py` (`81%`), `routes/simulation.py` (`81%`).
- **Low Coverage (Offline Script):** `ml/dataset_generator.py` (`7%`, invoked offline when generating training CSV rather than during API requests).

## 11.4 Verification Against Security Controls & Methodology Parity
- **Methodological Constant Parity (`test_phase10.py`):** Asserts `docs/METHODOLOGY.md` matches live Python constants (`CRITICALITY_MULTIPLIERS`, `BASE_TRUST_MAP`, `BASE_ALERT_IMPACT`, `-10.0` isolation containment credit, `0.30/0.35/0.15/0.20` What-If weights, `8` `FEATURE_NAMES`, `ROLE_BASELINES`).
- **OpenAPI & `docs/API.md` Parity (`test_phase10.py`):** Verifies `ErrorResponse` schema and complete endpoint documentation.
- **Security Suite (`test_phase9.py`, `test_security_audit.py`):** Verifies PBKDF2 `600,000` iterations, RBAC `401/403`, CSRF double-submit enforcement, `TRUSTED_PROXIES` rate-limit anti-spoofing, Stored XSS inertness (`window.__xss === undefined`), strict CSP headers, SQL injection parameterization, and append-only `audit_logs` triggers.
