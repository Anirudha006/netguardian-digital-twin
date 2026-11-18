# Chapter 5: System Architecture & Data Flow

## 5.1 Multi-Layer Platform Architecture
NetGuardian adopts a decoupled client-server layered architecture separating presentation, security/RBAC gateway, detection & ML pipelines, graph simulation, and persistent audit storage.

![System Architecture](../diagrams/01_system_architecture.svg)

### Core Architectural Tiers
1. **Presentation Layer (`frontend/`):** React 18 Single-Page Console enforcing light-theme visual clarity, responsive grids down to `768px`, inline `"What does this mean?"` contextual tooltips, an in-app `Help` center, and guided 12-step demo synchronization.
2. **API & Security Gateway (`backend/app/main.py`, `auth_service.py`):** Exposes 57 typed REST operations documented under OpenAPI 3.1 (`docs/API.md`), guarded by JWT verification, RBAC role guards (`ADMIN`, `ANALYST`), double-submit `X-CSRF-Token` validation, HTTP security headers (`Content-Security-Policy`, `X-Frame-Options: DENY`), and login brute-force rate limiting.
3. **Telemetry & Detection Tier (`simulation/`, `collector/`, `detection/`, `ml/`):** Evaluates recent flows through six deterministic heuristics alongside an 8-feature role-partitioned Isolation Forest ensemble.
4. **Digital Twin & Scoring Tier (`digital_twin/`, `services/health_calculator.py`):** Maintains the synchronized `NetworkX` graph, evaluates factorized device risk/trust/health, and runs non-destructive What-If lateral path analysis.
5. **Relational & Audit Store (`SQLite`):** Stores 11 normalized tables (`users`, `devices`, `network_connections`, `traffic_records`, `security_events`, `alerts`, `user_notifications_read`, `simulation_runs`, `attack_paths`, `audit_logs`, `system_settings`) with database triggers blocking `UPDATE`/`DELETE` on `audit_logs`.

## 5.2 End-to-End Telemetry Data Flow
Every packet header or simulated flow traverses a unified metadata pipeline ensuring provenance tagging (`SIMULATED` vs `OBSERVED`) from ingestion through analytics and PDF reporting.

![Data Flow Diagram](../diagrams/02_data_flow.svg)

Key invariant: **Raw payloads never enter the data flow.** Only Layer 3/4 header attributes (`source_ip`, `destination_ip`, `destination_port`, `protocol`, `packet_count`, `bytes`, `duration`, `failed_connections`) reach `traffic_records` and `feature_extractor.py`.
