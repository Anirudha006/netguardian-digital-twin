# Chapter 10: Real-Network Deployment Plan

## 10.1 Passive SPAN / Mirror Tap Architecture
For real-world academic laboratory or organizational pilot deployments, NetGuardian connects strictly **out-of-band** to a managed L2/L3 switch mirror (SPAN) port so traffic inspection introduces zero forwarding delay and zero inline failure points:

![Authorized SPAN Port-Mirror Deployment](../diagrams/11_deployment.svg)

Traffic passes sequentially along: **Internet / WAN** $\rightarrow$ **Edge Router (`192.168.1.1`)** $\rightarrow$ **Managed Switch (Port 24 SPAN Mirror)** $\rightarrow$ **Monitoring Host (Dual-NIC Workstation or Raspberry Pi 4/5)** alongside **Authorized Lab Devices** (`Lab-PCs`, `App-Server .1.20`, `Crown-Jewel DB .1.21`).

## 10.2 Privacy, Authorization & Collection Controls
1. **Explicit Written Authorization:** Live collection is restricted solely to subnets owned by or explicitly authorized to the operator, reinforced by an acknowledgement prompt in `SettingsPage.jsx` before enabling `LIVE` mode.
2. **Metadata-Only Capture:** The collector (`live_collector.py`) extracts L3/L4 headers only (`source_ip`, `destination_ip`, `destination_port`, `protocol`, byte/packet length); zero HTTP/TLS/application payloads touch RAM histograms or SQLite storage.
3. **Host OS Privileges:**
   - **Windows:** Npcap installed with WinPcap API compatibility + `scapy` under Administrator elevation (`python scripts/live_selftest.py`).
   - **Linux:** Raw socket capabilities scoped directly (`sudo setcap cap_net_raw,cap_net_admin=eip $(readlink -f $(which python3))`) or lightweight Raspberry Pi edge sensor forwarding metadata over TLS.
4. **Provenance Separation:** Every live packet stores `data_source="OBSERVED"`, preventing synthetic test runs from contaminating observed dashboards or PDF security reports.

*(Full field deployment specification preserved in [`../DEPLOYMENT_PLAN.md`](../DEPLOYMENT_PLAN.md)).*
