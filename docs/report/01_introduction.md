# Chapter 1: Introduction

## 1.1 Overview
Modern campus, laboratory, and enterprise networks operate heterogeneous devices including routers, switches, student laptops, faculty workstations, printers, IoT cameras, application servers, and sensitive databases. Perimeter firewalls alone do not address **east-west lateral movement** once an internal or unauthorized unregistered host enters the subnet.

**NetGuardian** transforms raw network flow telemetry into structured defensive intelligence through a six-stage pipeline:
$$\text{Observe} \longrightarrow \text{Analyze} \longrightarrow \text{Visualize} \longrightarrow \text{Simulate} \longrightarrow \text{Recommend} \longrightarrow \text{Respond}$$

Rather than functioning as a static topology diagram or an opaque log viewer, NetGuardian maintains an active in-memory **NetworkX Digital Twin** synchronized with a relational SQLite store, enabling analysts to see real-time risk evolution, inspect transparent score breakdowns, run hypothetical compromise traversals, and verify simulated quarantine outcomes cleanly.

## 1.2 Motivation
Security students, instructors, and small-organization IT teams face three practical operational barriers:
1. **Context-Blind Alerting:** Conventional monitors display standalone IP rows without showing whether that IP lies one hop or three hops away from critical assets.
2. **Unexplained Machine Learning Outputs:** Black-box anomaly scores leave analysts guessing *why* traffic looked abnormal.
3. **Unsafe Remediation Testing:** Testing quarantine impact or breach blast radius against live hosts risks service outages or policy violations.

NetGuardian resolves all three barriers within a safe, defensively bounded, light-themed browser operations console.

## 1.3 Scope
- Supports **Simulation Mode** (default deterministic traffic synthesis and 12-step guided demo) and authorized **Live Monitoring Mode** (passive Layer 3/4 metadata capture with zero payload retention).
- Enforces **Role-Based Access Control (`ADMIN`, `ANALYST`)**, salted **PBKDF2-HMAC-SHA256** authentication, **CSRF** double-submit tokens, and **append-only SQLite audit logs**.
- Excludes real exploit payloads, credential attacks, packet injection, and automated physical switch reconfiguration.
