# Chapter 12: Results and Evaluation

## 12.1 Eight Canonical Detection & What-If Case Results
All eight named functional verification cases in `backend/tests/test_phase9.py` passed (`PASSED` in `docs/test_output_phase10.txt`):
1. **Normal Traffic Baseline:** `3` synthetic normal ticks yield `0` alerts and `100.0` health (`test_case_1_normal_traffic_gives_no_alert`).
2. **Unknown Device Joins:** Unregistered host `192.168.1.99` triggers `MEDIUM`/warning alert (`"Unknown Device Detected"`) and registers an untrusted node (`risk_score == 36.0`) (`test_case_2_unknown_device_gives_warning`).
3. **Port Scan Reconnaissance:** Rapid multi-port sweep triggers `HIGH` `PORT_SCAN` alert (`test_case_3_port_scan_gives_high_alert`).
4. **Traffic Volume Spike:** Burst triggers `MEDIUM` `TRAFFIC_ANOMALY` alert with anomalous flow markers (`test_case_4_traffic_spike_gives_anomaly`).
5. **Failed Authentication Storm:** Repeated handshake failures trigger `HIGH` `FAILED_AUTH` alert (`"Possible Brute-Force Pattern Detected"`) (`test_case_5_failed_authentication_gives_warning_or_high`).
6. **What-If Lateral Path Traversal:** Selected endpoint traces paths across structural links (`reachable_nodes_count >= 1`, `path_risk_score >= 50.0`, tagged `HYPOTHETICAL`) (`test_case_6_what_if_on_compromised_device_generates_attack_path`).
7. **Simulated Isolation Path Severance:** Isolating source reduces reachable targets to `0` (`is_isolated == True`) (`test_case_7_simulated_isolation_interrupts_path`).
8. **Baseline Reset Recovery:** `/api/simulation/demo/reset` restores baseline (`12` clean devices, `is_isolated == False`, health `100.0`) (`test_case_8_resetting_simulation_restores_baseline`).

## 12.2 Scalability & Latency Evaluation (50,000 Rows, 100 Devices)
Measured previously under the Phase 9 performance audit (`TEST_RESULTS.md`, 15 runs per API over 50,000 SQLite flow rows + 100 devices):

| API Endpoint | Median | p95 | Max | Target Budget |
| :--- | :---: | :---: | :---: | :---: |
| `GET /api/dashboard` | `34.6 ms` | `47.9 ms` | `49.4 ms` | `< 500 ms` |
| `GET /api/devices` | `5.5 ms` | `6.9 ms` | `7.2 ms` | `< 500 ms` |
| `GET /api/digital-twin/topology` | `9.0 ms` | `11.9 ms` | `13.2 ms` | `< 500 ms` |
| `GET /api/alerts` | `5.2 ms` | `11.1 ms` | `19.5 ms` | `< 500 ms` |
| `GET /api/analytics` | `62.5 ms` | `80.5 ms` | `89.5 ms` | `< 500 ms` |
| `GET /api/reports/summary` | `42.6 ms` | `45.4 ms` | `46.0 ms` | `< 500 ms` |

Browser rendering benchmarks under Playwright with 100 devices and 50,000 flows measured `194.2 ms` (Network Inventory), `190.7 ms` (100-node SVG Topology Map with zero overlaps), `450.9 ms` (Analytics 7 charts), and `236.8 ms` (11-Section Report). PDF report export generated a verified 3-page multi-section PDF (`docs/sample_report.pdf`).

## 12.3 Visual Console, Tablet Layout & E2E Evidence
Real headless Chromium verification captured full workflows across desktop (`1440px`) and tablet (`768px`) viewports without horizontal overflow (`scrollWidth <= innerWidth + 2`):
- **17-Step Full Success Flow:** [`phase9_step_01_login.png`](../../backend/tests/screenshots/phase9_step_01_login.png) through [`phase9_step_17_report.png`](../../backend/tests/screenshots/phase9_step_17_report.png).
- **Analytics & 100-Device Map:** [`phase8_01_analytics_charts.png`](../../backend/tests/screenshots/phase8_01_analytics_charts.png), [`phase9_network_map_100_devices.png`](../../backend/tests/screenshots/phase9_network_map_100_devices.png).
- **768px Tablet Layout Polish & Help Page:** [`phase10_tablet_02_dashboard.png`](../../backend/tests/screenshots/phase10_tablet_02_dashboard.png), [`phase10_tablet_07_analytics.png`](../../backend/tests/screenshots/phase10_tablet_07_analytics.png), [`phase10_tablet_11_help.png`](../../backend/tests/screenshots/phase10_tablet_11_help.png).
- **XSS Inertness Verification:** [`phase9_xss_protection.png`](../../backend/tests/screenshots/phase9_xss_protection.png).
