# 🌐 NetSage AI — AI-Assisted Network Troubleshooting with Human Review

[![Python](https://img.shields.io/badge/Python-3.9%2B-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.30%2B-FF4B4B.svg)](https://streamlit.io/)
[![Cisco Packet Tracer](https://img.shields.io/badge/Cisco-Packet%20Tracer%20Lab-1BA0D7.svg)](https://www.netacad.com/)
[![Responsible AI](https://img.shields.io/badge/Responsible%20AI-Human--in--the--Loop-green.svg)]()

> **NetSage AI** is an intelligent, student-friendly troubleshooting assistant for **Cisco Packet Tracer** and enterprise lab environments. It integrates **deterministic Python rule checks** with **evidence-grounded AI root-cause analysis** and an **auditable Human-in-the-Loop review system**.

---

## ⚠️ Important Responsible AI Statement
**The AI MUST NEVER automatically apply network configuration changes.** In enterprise and educational network environments, unvalidated configuration changes can create broadcast loops, routing blackholes, or security breaches. NetSage AI acts strictly as an **advisory tool**: a certified human engineer or student must review, accept, edit, or reject the AI diagnosis before any remediation step is manually performed.

---

## 📑 Table of Contents
1. [Project Overview](#1-project-overview)
2. [Key Features](#2-key-features)
3. [Technology Stack](#3-technology-stack)
4. [Folder Structure](#4-folder-structure)
5. [Installation Guide](#5-installation-guide)
6. [Environment & API Key Setup](#6-environment--api-key-setup)
7. [How to Run](#7-how-to-run)
8. [How the AI Diagnosis Works](#8-how-the-ai-diagnosis-works)
9. [How the Deterministic Rule Checker Works](#9-how-the-deterministic-rule-checker-works)
10. [Human Review Workflow](#10-human-review-workflow)
11. [Responsible AI Approach](#11-responsible-ai-approach)
12. [Dashboard & Analytics](#12-dashboard--analytics)
13. [Example Troubleshooting Cases](#13-example-troubleshooting-cases)
14. [Running Automated Tests](#14-running-automated-tests)
15. [Limitations](#15-limitations)
16. [Future Improvements](#16-future-improvements)

---

## 1. Project Overview
When debugging Cisco network topologies (e.g., switches, routers, firewalls, and access points), students and network administrators encounter complex multi-device symptoms. 

**NetSage AI** provides a guided, structured workflow:
1. Ingests network symptoms, topology notes, and raw Cisco CLI command outputs (`show ip interface brief`, `show vlan brief`, `show ip route`, `show running-config`, `show access-lists`, etc.).
2. Executes a **zero-hallucination deterministic rule engine** to check standard L1-L3 misconfigurations.
3. Invokes an **evidence-bound AI model** (or built-in high-fidelity Fallback Mode) to output structured JSON identifying root causes, OSI layer, confidence, CLI evidence, next commands, and fix steps.
4. Requires a **human reviewer** to **Accept**, **Edit**, or **Reject** the diagnosis.
5. Tracks metrics such as the **AI Agreement Rate** on an interactive dashboard and logs all human corrections for auditability.

---

## 2. Key Features
- **35 Realistic Cisco Lab Cases**: Spanning 8 core networking fault domains:
  - 🏷️ **VLAN**: Wrong access port assignment, missing VLAN database entries, trunk native VLAN mismatches, trunk allowed VLAN pruning.
  - 🚪 **Default Gateway**: Host gateway IP typos, gateway on wrong subnet, administratively shut down gateway interface, unassigned IP.
  - 🔄 **DHCP**: Address pool exhaustion, missing `ip dhcp excluded-address`, missing `ip helper-address` (relay), disabled DHCP service (`no service dhcp`), wrong default-router option.
  - 🌍 **DNS**: Incorrect client DNS server IP, missing internal DNS A records, ACL blocking UDP port 53, disabled router `ip domain-lookup`.
  - 🛣️ **Routing**: Missing static/connected routes, incorrect next-hop static routes, OSPF Area ID mismatch, OSPF passive interface blocking hellos, duplicate IP on link.
  - 🛡️ **ACL**: Standard ACL blocking subnet, extended ACL omitting HTTPS (port 443), ACL wildcard mask error, rule ordering error (permit before deny), ACL blocking ICMP echo reply.
  - 🔀 **NAT**: Missing `ip nat outside` interface, NAT ACL omitting subnet, static NAT port-forwarding IP typo, missing `overload` keyword (PAT).
  - 📶 **Wireless**: SSID name mismatch, WPA2-PSK passphrase mismatch, Guest Wi-Fi isolation failure (VLAN leak).
- **Dual Diagnostic Engines**:
  - **Deterministic Rule Engine**: Instant Python pattern matching for L1-L3 errors.
  - **Evidence-Backed AI Engine**: Structured JSON output citing verbatim CLI lines.
- **Demo / Fallback Mode**: Fully operational **without requiring an OpenAI API key or internet connection**.
- **Human-in-the-Loop (HITL) Review**: Accept, Edit, or Reject AI recommendations.
- **Responsible AI Audit Trail**: Live logging of human corrections with timestamps and justifications.
- **Analytics Dashboard**: Real-time visual metrics, agreement gauges, and charts.

---

## 3. Technology Stack
- **Python 3.9+**: Core application programming language.
- **Streamlit**: Fast, reactive, beginner-friendly web dashboard UI.
- **Pandas**: Structured CSV data handling for cases and audit logs.
- **Matplotlib**: Clean, accessible analytical charts and metrics visualizers.
- **OpenAI Python SDK**: Optional live LLM API integration.
- **python-dotenv**: Environment variable management.

---

## 4. Folder Structure
```
netsage-ai/
│
├── app.py                      # Main Streamlit web application & UI
├── rule_checker.py             # Deterministic Python configuration rule engine
├── ai_diagnosis.py             # AI diagnosis engine (OpenAI + Fallback Knowledge Base)
├── data_loader.py              # Data loading, validation, and caching helpers
├── review_manager.py           # Human review storage & agreement rate calculator
├── dashboard.py                # Matplotlib visualization and chart components
├── test_netsage.py             # Automated unit tests for all components
├── requirements.txt            # Python dependencies
├── README.md                   # Complete documentation and user manual
├── .env.example                # Example environment variables file
│
├── data/
│   └── cases.csv               # 35 Cisco Packet Tracer troubleshooting cases
│
├── prompts/
│   ├── diagnose_prompt.md      # AI system prompt and JSON schema definition
│   ├── worked_example_1.md     # Worked example 1 (Wrong VLAN assignment)
│   ├── worked_example_2.md     # Worked example 2 (Inter-VLAN routing failure)
│   └── worked_example_3.md     # Worked example 3 (Wireless guest isolation)
│
├── logs/
│   ├── responsible_ai_log.csv  # Audit log of human-corrected AI diagnoses (5+ initial)
│   └── review_records.csv      # Persistent storage of all human review decisions
│
├── outputs/
│   └── sample_rule_checker_output.txt  # Sample test output from deterministic engine
│
└── screenshots/
    └── README.txt              # Guidelines for taking evaluation screenshots
```

---

## 5. Installation Guide

### Prerequisites
- Python 3.9, 3.10, 3.11, or 3.12 installed on your system.
- Git installed (optional).

### Step 1: Open Terminal / PowerShell
Navigate to the project folder:
```bash
cd netsage-ai
```

### Step 2: Create a Virtual Environment (Recommended)
```bash
# Windows:
python -m venv venv
venv\Scripts\activate

# macOS / Linux:
python3 -m venv venv
source venv/bin/activate
```

### Step 3: Install Dependencies
```bash
pip install -r requirements.txt
```

---

## 6. Environment & API Key Setup
NetSage AI **works out-of-the-box in Demo/Fallback Mode** without any API key.

If you wish to use live OpenAI LLM calls:
1. Copy `.env.example` to `.env`:
   ```bash
   cp .env.example .env
   ```
2. Open `.env` in any text editor and insert your OpenAI API key:
   ```ini
   OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxxxxxxxxx
   OPENAI_MODEL=gpt-4o-mini
   OPENAI_BASE_URL=https://api.openai.com/v1
   ```
3. Alternatively, you can paste your API key directly into the **Sidebar** in the web app!

---

## 7. How to Run
Start the Streamlit application:
```bash
streamlit run app.py
```
Your default browser will automatically open:
```text
Local URL: http://localhost:8501
```

---

## 8. How the AI Diagnosis Works
1. When a user requests a diagnosis, NetSage AI sends the symptom, topology notes, and Cisco CLI show output to the AI model using `prompts/diagnose_prompt.md`.
2. The AI is restricted to **JSON Mode** and must return:
   ```json
   {
     "root_cause": "Exact root cause description",
     "confidence": "High | Medium | Low",
     "osi_layer": "Layer 1 to Layer 7",
     "evidence": ["Direct show command line 1", "Direct show command line 2"],
     "next_command": "Recommended Cisco CLI verification command",
     "fix_steps": ["Step 1", "Step 2"],
     "severity": "Low | Medium | High | Critical"
   }
   ```
3. The response is validated by `ai_diagnosis.py` to ensure all fields and types match.
4. If no API key is provided, the built-in **Fallback Engine** supplies high-fidelity diagnostic data from its preloaded 35-case knowledge base.

---

## 9. How the Deterministic Rule Checker Works
`rule_checker.py` contains 100% deterministic Python functions that execute independently of LLMs:
1. **Duplicate IP Detection**: Scans for `%IP-4-DUPADDR`, duplicate address syslog entries, and matching IP assignments across different interfaces.
2. **Incorrect Subnet Mask**: Uses Python's `ipaddress` library to check if the host IP and Default Gateway reside within the same subnet under the declared subnet mask, or if wildcard masks in ACLs are improperly wide (e.g., `0.0.255.255`).
3. **Gateway Mismatch**: Verifies that the host `Default Gateway` or DHCP `default-router` matches the actual configured IP on the router interface.
4. **Interface Shutdown**: Checks for `administratively down`, `status: down`, or explicit `shutdown` commands in `show running-config`.
5. **Missing VLAN**: Checks for `(inactive)` access VLANs, missing VLAN entries in `show vlan brief`, or pruned VLANs in `show interfaces trunk`.
6. **Missing Routes**: Inspects `show ip route` for missing target subnets, unconfigured default gateways (`Gateway of last resort is not set`), or ping timeouts (`Success rate is 0 percent`).

---

## 10. Human Review Workflow
For every case diagnosed, the human engineer has complete authority:
- **Accepted**: The human confirms the AI diagnosis and evidence are accurate.
- **Edited**: The human modifies the root cause (e.g. AI misdiagnosed a DNS issue when the root cause was a gateway subnet mismatch). The correction is automatically appended to `logs/responsible_ai_log.csv`.
- **Rejected**: The human rejects the AI diagnosis entirely (e.g., AI hallucinated a physical fault when the issue was an ACL).

---

## 11. Responsible AI Approach
NetSage AI adheres to four core Responsible AI principles:
1. **Advisory Only**: Prohibits automatic script execution or CLI modification.
2. **Evidence-Bound Reasoning**: Diagnoses must be justified by visible lines in the show command output.
3. **Transparent Fallback**: The app never pretends an API was called when running in demo/offline mode.
4. **Audit Trail**: Every edit and rejection is logged with a human rationale to `logs/responsible_ai_log.csv`.

---

## 12. Dashboard & Analytics
The **📊 Dashboard & Analytics** view calculates:
$$\text{AI Agreement Rate} = \left( \frac{\text{Total Accepted Diagnoses}}{\text{Total Reviewed Diagnoses}} \right) \times 100$$
*(Note: Unreviewed cases are never counted toward agreement.)*

Visual charts include:
- **Issue Types Distribution** (Bar chart across all 8 fault categories)
- **Case Severity Breakdown** (Pie chart of Critical, High, Medium, Low)
- **AI Agreement Rate Gauge** (Donut chart showing human-AI consensus)
- **Human Review Decisions** (Bar chart of Accepted vs. Edited vs. Rejected)

---

## 13. Example Troubleshooting Cases

### Example 1: Inter-VLAN Routing Failure (CASE005)
- **Symptom**: PC gets IP but cannot reach server in VLAN 30; gateway ping works.
- **CLI Evidence**: `Router1# show ip interface brief` shows `GigabitEthernet0/0.30` status is `down/down`. `show running-config` shows `shutdown` under subinterface `Gi0/0.30`.
- **AI Diagnosis**: Subinterface `Gi0/0.30` is shutdown, breaking Layer 3 inter-VLAN routing to VLAN 30.
- **Next Command**: `show ip route && show access-lists && show interfaces trunk`
- **Fix Steps**: `configure terminal` $\rightarrow$ `interface GigabitEthernet0/0.30` $\rightarrow$ `no shutdown`.

### Example 2: Wireless Guest Isolation Failure (CASE035)
- **Symptom**: Guest Wi-Fi can reach internal accounting server (192.168.10.50).
- **CLI Evidence**: `AP1# show running-config` shows `dot11 ssid Guest_WiFi` assigned to `vlan 10` (CORPORATE_INTERNAL). `Switch1# show access-lists` shows no ACLs configured for guest isolation.
- **AI Diagnosis**: Guest WLAN is mapped directly to corporate VLAN 10 instead of isolated VLAN 90, creating a critical security breach.
- **Next Command**: `show running-config | section dot11`
- **Fix Steps**: Re-map SSID `Guest_WiFi` to `vlan 90` and apply RFC1918 blocking ACLs.

---

## 14. Running Automated Tests
Run the included test suite using Python's `unittest`:
```bash
python -m unittest test_netsage.py -v
```
All tests verify:
- ✅ Dataset integrity ($\ge 30$ cases, 8 categories, all required fields)
- ✅ Deterministic rule checks (duplicate IP, wrong mask, gateway mismatch, down interfaces, missing VLAN, missing routes)
- ✅ AI JSON output validation and fallback mode
- ✅ Human review recording, audit trail logging, and agreement rate calculations

---

## 15. Limitations
- NetSage AI is an advisory tool for Packet Tracer and lab topologies; it does not replace hands-on packet capture analysis (Wireshark) for complex proprietary protocols.
- Deterministic rules rely on standard Cisco IOS output formats; non-standard or truncated outputs may require the AI engine or human inspection.

---

## 16. Future Improvements
- Multi-device topology graph visualization with interactive node highlighting.
- Integration with Netmiko / Scrapli for optional read-only show-command fetching in live testbeds.
- Expansion to IPv6, BGP, and MPLS troubleshooting scenarios.
