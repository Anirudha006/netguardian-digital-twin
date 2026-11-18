# Chapter 9: Digital Twin & What-If Simulation Methodology

## 9.1 Synchronized Digital Twin Graph Architecture
The Digital Twin (`backend/app/digital_twin/twin_engine.py`) mirrors persisted SQLite assets and links into an in-memory `NetworkX` graph, differentiating persistent `structural` wiring from dynamic `observed` session edges:

![Digital Twin Architecture](../diagrams/04_digital_twin_architecture.svg)

`check_sync_status()` verifies node count parity, IDs, operational statuses, rounded risk scores, and Switch structural edges to report real synchronization state (`SYNCHRONIZED` or `OUT OF SYNC`).

## 9.2 Non-Circular, Zero-Double-Counting Device Risk & Trust
In `backend/app/services/health_calculator.py`, device exposure derives additively from four independent causes with **zero baseline risk** on clean nodes and **zero circular feedback** from Trust:
- **Cause 1 — Active Alerts (`NEW` / `INVESTIGATING`):** $\text{Base Impact} \times M_{\text{crit}}$ (`CRITICAL=1.4`, `HIGH=1.2`, `MEDIUM=1.0`, `LOW=0.8`). Base alert impacts: `COMPROMISED_HOST=35.0`, `CRITICAL_ASSET_ACCESS=30.0`, `PORT_SCAN=25.0`, `SUSPICIOUS_OUTBOUND=25.0`, `FAILED_AUTH=20.0`, `UNKNOWN_DEVICE=20.0`, `AI_ANOMALY=20.0`, `TRAFFIC_ANOMALY=15.0`.
- **Cause 2 — Offline Availability Failure:** `+10.0` pts when `status == OFFLINE`.
- **Cause 3 — Unregistered Identity:** `+20.0` pts when unregistered or rogue.
- **Cause 4 — Simulated Isolation Containment Credit:** `-10.0` pts when `is_isolated == True`.
- **One-Way Trust Derivation:** $\text{Trust Score} = \max(0.0, \min(100.0, \text{Base Trust} - \text{Risk Score}))$ where Base Trust is `HIGH=95.0`, `MEDIUM=80.0`, `LOW=50.0`, `UNTRUSTED=20.0`.

## 9.3 What-If Lateral Attack Traversal & Simulated Isolation
When evaluating hypothetical compromise on any host, NetGuardian filters out `Internet`, `OFFLINE`, and `ISOLATED` nodes, traverses `structural` edges via BFS shortest paths, and scores paths (`HYPOTHETICAL`):

![What-If Attack Path & Isolation Flow](../diagrams/07_what_if_simulation.svg)

$$\text{Simulated Path Risk} = 0.30 \times R_{\text{source}} + 0.35 \times C_{\text{target}} + 0.15 \times H_{\text{proximity}} + 0.20 \times T_{\text{avg}}$$

where $C_{\text{target}} \in \{95.0, 70.0, 45.0, 20.0\}$, $H_{\text{proximity}} = \max(0, 100 - 20 \times (\text{hops} - 1))$, and tiers map as `<30.0` `LOW`, `30.0–54.9` `MEDIUM`, `55.0–79.9` `HIGH`, `>=80.0` `CRITICAL`. Triggering **Simulated Isolation** cuts twin graph edges (`0` reachable targets, `0.0` path risk), transitions open alerts to `CONTAINED`, silences synthetic rogue traffic, and preserves a `-10.0` health reflection until rogue hardware is removed from inventory.
