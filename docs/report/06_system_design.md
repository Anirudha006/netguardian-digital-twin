# Chapter 6: System Design, Database Schema & Use Cases

## 6.1 Canonical Campus / Lab Topology
NetGuardian initializes a reproducible 12-device baseline representing an instructional subnet (`192.168.1.0/24`) protected behind an Edge Router and L2/L3 Managed Switch, isolating the Crown-Jewel Database (`192.168.1.21`) behind the Application Server (`192.168.1.20`):

![Canonical Campus Network Topology](../diagrams/03_network_topology.svg)

## 6.2 Relational Database Entity-Relationship Model
Eleven tables model identity, inventory, flow telemetry, correlated alerts, hypothetical simulations, and immutable audit trails:

![Relational Database ER Diagram](../diagrams/08_database_er.svg)

Notable integrity mechanisms applied on startup (`backend/app/main.py`):
- Composite and single-column indexes on `traffic_records` (`idx_tr_timestamp`, `idx_tr_data_source`, `idx_tr_protocol`, `idx_tr_source_ip`, `idx_tr_ds_ts`) enabling sub-100ms SQL aggregations at 50,000 rows.
- `audit_logs_prevent_update` and `audit_logs_prevent_delete` SQLite triggers guaranteeing append-only tamper resistance.

## 6.3 Role-Based Use Cases (Admin & Analyst)
Capabilities are cleanly partitioned between `ADMIN` (system lifecycle, thresholds, user provisioning, device CRUD, live mode toggle, full reset) and `ANALYST` (triage, What-If modeling, simulated isolation, analytics, PDF exports):

![Role-Based Use Cases Diagram](../diagrams/09_use_case.svg)

## 6.4 End-to-End Detection & Twin Update Sequence
The sequence below illustrates how incoming telemetry flows sequentially through metadata collection, 8-feature extraction, Rule + AI correlation, DB persistence, Twin graph update, and Analyst UI display:

![End-to-End Sequence Diagram](../diagrams/10_sequence_detection.svg)
