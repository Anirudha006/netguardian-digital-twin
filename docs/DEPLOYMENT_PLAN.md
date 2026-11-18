# NetGuardian Real-Network Deployment Plan (Authorized Lab & Campus Rollout)

> **Authorization & Ethics Mandate:** Live packet monitoring MUST ONLY be deployed on networks you own or hold explicit written administrative authorization to monitor. Capture is strictly **passive and metadata-only** (Layer 3/4 headers: IPs, ports, protocols, packet counts, byte volume); zero packet payloads, user credentials, or browsing contents are decoded or retained.

---

## 1. Physical Out-of-Band Tap Topology (SPAN / Port Mirroring)

To monitor real campus or lab traffic with **zero inline latency** and **zero single point of failure**, NetGuardian connects passively to a managed switch's Switched Port Analyzer (SPAN / Port Mirror) port via a dedicated monitoring NIC:

```text
  [ Internet / ISP WAN ]
            │
            ▼
  [ Edge Router / Firewall ]  (192.168.1.1)
            │
            ▼  Trunk / Uplink (Port 1)
  ┌──────────────────────────────────────────────────────────┐
  │       Managed L2/L3 Switch (SPAN Source VLAN 10)         │
  │  Ports 2..12: Lab PCs, Laptops, Printers, App Server, DB │
  │  Port 24 (SPAN / Mirror Destination — TX/RX Mirrored)    │
  └──────────┬─────────────────────────────┬─────────────────┘
             │ Access Ports                │ One-Way Passive Mirror (No TX)
             ▼                             ▼
  [ Authorized Lab Devices ]    ┌─────────────────────────────┐
  - Lab Workstations            │   NetGuardian Monitor Host  │
  - Faculty Laptops             │  (Workstation OR Raspberry  │
  - App Server (192.168.1.20)   │   Pi 4/5 4GB+ w/ USB NIC)   │
  - Crown-Jewel DB (.1.21)      │  NIC 1 (eth0): Mgmt UI/SSH  │
                                │  NIC 2 (eth1): Promisc Tap  │
                                └──────────────┬──────────────┘
                                               │ FastAPI + SQLite + AI Engine
                                               ▼
                                  [ Authorized SOC Console ]
                                    (Operator Browser UI)
```

---

## 2. Hardware & Host Requirements

### Standard Dedicated Monitoring Host (Windows / Linux)
- **CPU / RAM:** 4+ cores, 8 GB RAM (sufficient for 50,000 retained flows + scikit-learn Isolation Forest scoring + NetworkX twin).
- **Network Interfaces (Dual-NIC Recommended):**
  - `NIC 1 (Management)`: Assigned static admin IP on management VLAN for serving FastAPI (`127.0.0.1:8000` behind TLS reverse proxy) and the console.
  - `NIC 2 (Capture / SPAN)`: Connected to Switch Port 24 (SPAN destination) in promiscuous mode with **no IP address assigned** so the collector host itself is invisible to LAN hosts.
- **OS Capture Drivers:**
  - **Windows:** Npcap installed in WinPcap API-compatible mode + `scapy` + Administrator privileges.
  - **Linux:** Kernel `AF_PACKET` + `setcap cap_net_raw,cap_net_admin=eip $(readlink -f $(which python3))` (avoids running FastAPI permanently as root).

### Optional Edge Sensor: Raspberry Pi 4 / Pi 5 Sensor Option
For portable classroom demonstrations or branch closet racks:
- **Hardware:** Raspberry Pi 4 Model B (4 GB / 8 GB) or Raspberry Pi 5 + Gigabit USB-3.0 Ethernet Adapter (`eth1` for SPAN tap, onboard `eth0` for management).
- **OS:** Raspberry Pi OS Lite (64-bit) with Python 3.11+ and `scapy` + `setcap`.
- **Operation Mode:** Pi runs `LivePacketCollector` in metadata-only mode (`LIVE` mode toggle) or forwards compact summarized L3/L4 flow metadata over TLS to the central NetGuardian backend.

---

## 3. Rollout Checklist & Safeguards

1. **Written Consent & Scope Boundary:** Signed authorization specifying VLAN IDs, switch port numbers, retention period (`MAX_TRAFFIC_RECORDS=50000`), and incident escalation contact.
2. **Verify Zero-Payload Compliance:** Run `python scripts/live_selftest.py` (requires Npcap/root/capabilities) for a 10-second verification run confirming flow/device counts increment while zero payload bytes touch disk.
3. **Production Hardening:** Set `ENVIRONMENT=production`, high-entropy `SECRET_KEY` (>= 32 chars), non-default Admin/Analyst passwords, and place Nginx/Caddy HTTPS termination in front of port `8000` so `ng_session` cookies transmit with `Secure`, `HttpOnly`, and `SameSite=Strict`.
4. **Source Tagging (`OBSERVED` vs `SIMULATED`):** All mirrored flows automatically carry `data_source="OBSERVED"` so Analytics and Security Reports never mix synthetic test pulses into real lab counts without explicit labeling.
5. **Advisory Governance:** Keep automated physical switch blocking disabled in Phase 1; operators validate alerts manually and trigger simulated containment in the Digital Twin before issuing physical ACL updates on the switch.
