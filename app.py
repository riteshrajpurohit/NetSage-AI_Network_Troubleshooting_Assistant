"""
NetSage AI — AI-Assisted Network Troubleshooting with Human Review
Main Streamlit Application
"""

import os
from datetime import datetime
import pandas as pd
import streamlit as st

from ai_diagnosis import run_ai_diagnosis
from dashboard import (
    plot_agreement_gauge,
    plot_human_decisions,
    plot_issue_types,
    plot_severity_distribution,
)
from data_loader import (
    get_case_by_id,
    get_unique_issue_types,
    get_unique_severities,
    load_cases,
    load_responsible_ai_log,
)
from review_manager import (
    calculate_agreement_metrics,
    get_case_review,
    load_reviews,
    save_human_review,
)
from rule_checker import run_rule_checker

# Configure Streamlit page
st.set_page_state = None
st.set_page_config(
    page_title="NetSage AI — Network Troubleshooting Assistant",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for polished, student-friendly UI
st.markdown("""
<style>
    .main-header {
        font-size: 2.1rem;
        font-weight: 700;
        color: #0F172A;
        margin-bottom: 0.2rem;
    }
    .sub-header {
        font-size: 1.05rem;
        color: #475569;
        margin-bottom: 1.2rem;
    }
    .warning-banner {
        background-color: #FEF3C7;
        border-left: 5px solid #F59E0B;
        padding: 0.9rem 1.2rem;
        border-radius: 6px;
        color: #92400E;
        font-weight: 600;
        margin-bottom: 1.4rem;
        font-size: 0.95rem;
    }
    .card {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 8px;
        padding: 1.2rem;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
        margin-bottom: 1rem;
    }
    .badge {
        display: inline-block;
        padding: 0.25rem 0.6rem;
        border-radius: 4px;
        font-size: 0.82rem;
        font-weight: 600;
        margin-right: 0.4rem;
    }
    .badge-critical { background-color: #FEE2E2; color: #991B1B; border: 1px solid #FCA5A5; }
    .badge-high { background-color: #FFEDD5; color: #9A3412; border: 1px solid #FDBA74; }
    .badge-medium { background-color: #FEF3C7; color: #92400E; border: 1px solid #FCD34D; }
    .badge-low { background-color: #DCFCE7; color: #166534; border: 1px solid #86EFAC; }
    .badge-info { background-color: #E0E7FF; color: #3730A3; border: 1px solid #A5B4FC; }
    .stCodeBlock {
        font-family: 'Consolas', 'Courier New', monospace !important;
        font-size: 0.9rem !important;
    }
</style>
""", unsafe_allow_html=True)


def init_session_state():
    """Initialize Streamlit session state variables."""
    if "cases_df" not in st.session_state:
        st.session_state.cases_df = load_cases()
    if "reviews_df" not in st.session_state:
        st.session_state.reviews_df = load_reviews()
    if "current_ai_diagnosis" not in st.session_state:
        st.session_state.current_ai_diagnosis = None
    if "current_rule_results" not in st.session_state:
        st.session_state.current_rule_results = None
    if "active_case_id" not in st.session_state:
        st.session_state.active_case_id = "CASE001"


init_session_state()

# ----------------- SIDEBAR -----------------
with st.sidebar:
    st.image("https://img.icons8.com/fluency/96/network-switch.png", width=64)
    st.markdown("## **NetSage AI**")
    st.caption("AI-Assisted Troubleshooting with Human Review")
    st.divider()

    navigation = st.radio(
        "Navigation",
        [
            "🏠 Home / Overview",
            "🔍 Troubleshooting Lab",
            "🛠️ Custom Case Sandbox",
            "📊 Dashboard & Analytics",
            "⚖️ Responsible AI & Governance",
            "📚 Project Guide & Viva Prep"
        ]
    )

    st.divider()
    st.markdown("### ⚙️ AI Engine Settings")
    api_key_input = st.text_input(
        "OpenAI API Key (Optional)",
        type="password",
        value=os.getenv("OPENAI_API_KEY", ""),
        help="Leave blank to run seamlessly in Demo/Fallback Mode."
    )
    model_choice = st.selectbox(
        "Model",
        ["gpt-4o-mini", "gpt-4o", "gpt-3.5-turbo"],
        index=0
    )
    force_demo_mode = st.checkbox(
        "Force Demo / Fallback Mode",
        value=(not api_key_input or api_key_input == "your_openai_api_key_here"),
        help="Ensures zero API cost and instant reliable demonstration responses."
    )

    st.divider()
    if st.button("🔄 Refresh Data / Reload Cases"):
        st.session_state.cases_df = load_cases()
        st.session_state.reviews_df = load_reviews()
        st.success("Data reloaded successfully!")


# ----------------- VIEW: HOME / OVERVIEW -----------------
if navigation == "🏠 Home / Overview":
    st.markdown("<div class='main-header'>🌐 NetSage AI — Network Troubleshooting Assistant</div>", unsafe_allow_html=True)
    st.markdown("<div class='sub-header'>A Human-in-the-Loop diagnostic system combining deterministic rule validation with evidence-backed AI diagnosis for Cisco networks.</div>", unsafe_allow_html=True)

    # Mandatory Human-in-the-loop warning banner
    st.markdown("""
    <div class='warning-banner'>
        ⚠️ <strong>HUMAN OVERSIGHT MANDATORY:</strong> NetSage AI provides diagnostic recommendations only.
        The AI is strictly prohibited from executing automatic configuration changes on network hardware.
        A certified human engineer must review and approve all findings.
    </div>
    """, unsafe_allow_html=True)

    # Key Metrics Cards
    cases_df = st.session_state.cases_df
    reviews_df = load_reviews()
    metrics = calculate_agreement_metrics(reviews_df)

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric(label="Total Lab Cases", value=len(cases_df), delta="35 Lab Scenarios")
    with col2:
        st.metric(label="Fault Categories", value=len(get_unique_issue_types(cases_df)), delta="L1 to L7 Scope")
    with col3:
        st.metric(label="Human Reviews Completed", value=metrics["total_reviewed"], delta=f"{metrics['accepted_count']} Accepted")
    with col4:
        st.metric(label="AI vs Human Agreement", value=metrics["agreement_rate_str"], delta=f"{metrics['edited_count']} Edited / {metrics['rejected_count']} Rejected")

    st.divider()

    st.markdown("### 🚀 How NetSage AI Works")
    col_a, col_b, col_c, col_d = st.columns(4)

    with col_a:
        st.markdown("#### 1. Input Collection")
        st.info("Accepts Packet Tracer symptoms, topology notes, and raw Cisco CLI `show` outputs.")
    with col_b:
        st.markdown("#### 2. Rule Checker")
        st.info("Deterministic Python engine detects duplicate IPs, subnet mismatches, down ports, and missing routes.")
    with col_c:
        st.markdown("#### 3. AI Diagnosis")
        st.info("Generates structured JSON citing verbatim CLI evidence, OSI layer, and actionable next commands.")
    with col_d:
        st.markdown("#### 4. Human Review")
        st.info("Engineer **Accepts**, **Edits**, or **Rejects** the diagnosis. All corrections are logged.")

    st.markdown("---")
    st.markdown("### 📋 Quick Start Guide")
    st.markdown("""
    1. Navigate to **🔍 Troubleshooting Lab** in the sidebar.
    2. Choose any of the 35 preloaded Cisco lab cases across VLAN, Gateway, DHCP, DNS, Routing, ACL, NAT, and Wireless.
    3. Click **⚙️ Run Rule Checker** to see deterministic verification.
    4. Click **🧠 Run AI Diagnosis** to receive evidence-backed root cause analysis.
    5. Review the diagnosis and submit your human decision (**Accepted / Edited / Rejected**).
    6. Check **📊 Dashboard & Analytics** to observe live updated agreement charts.
    """)


# ----------------- VIEW: TROUBLESHOOTING LAB -----------------
elif navigation == "🔍 Troubleshooting Lab":
    st.markdown("<div class='main-header'>🔍 Troubleshooting Lab</div>", unsafe_allow_html=True)
    st.markdown("<div class='sub-header'>Select a preloaded Cisco Packet Tracer case to inspect CLI evidence and perform guided diagnosis.</div>", unsafe_allow_html=True)

    # Mandatory warning banner
    st.markdown("""
    <div class='warning-banner'>
        ⚠️ <strong>ADVISORY ONLY:</strong> AI output is a recommendation. Always verify against show commands before taking action.
    </div>
    """, unsafe_allow_html=True)

    cases_df = st.session_state.cases_df
    if cases_df.empty:
        st.error("No cases loaded. Please check data/cases.csv.")
        st.stop()

    # Filter controls
    f_col1, f_col2, f_col3 = st.columns([1.5, 1.5, 3])
    with f_col1:
        cat_filter = st.selectbox("Filter by Category", ["All Categories"] + get_unique_issue_types(cases_df))
    with f_col2:
        sev_filter = st.selectbox("Filter by Severity", ["All Severities"] + get_unique_severities(cases_df))

    filtered_df = cases_df.copy()
    if cat_filter != "All Categories":
        filtered_df = filtered_df[filtered_df["issue_type"] == cat_filter]
    if sev_filter != "All Severities":
        filtered_df = filtered_df[filtered_df["severity"] == sev_filter]

    if filtered_df.empty:
        st.warning("No cases match the selected filter criteria.")
        st.stop()

    case_options = [f"{row['case_id']} — {row['issue_type']}: {row['symptom'][:60]}..." for _, row in filtered_df.iterrows()]
    case_ids = filtered_df["case_id"].tolist()

    with f_col3:
        selected_option = st.selectbox("Select Case", case_options, index=0)
        selected_case_id = case_ids[case_options.index(selected_option)]

    case_data = get_case_by_id(selected_case_id, cases_df)
    if not case_data:
        st.error("Selected case could not be found.")
        st.stop()

    # Display Case Metadata Badges
    sev = case_data.get("severity", "Medium")
    sev_badge_class = f"badge-{sev.lower()}"
    st.markdown(f"""
    <div>
        <span class='badge {sev_badge_class}'>Severity: {sev}</span>
        <span class='badge badge-info'>Category: {case_data.get('issue_type')}</span>
        <span class='badge badge-info'>Target OSI: {case_data.get('osi_layer')}</span>
        <span class='badge badge-info'>Concept: {case_data.get('concept')}</span>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    # Topology and Symptom display
    col_sym, col_top = st.columns(2)
    with col_sym:
        st.markdown("#### 📌 Symptom")
        st.info(case_data.get("symptom", "No symptom specified."))
    with col_top:
        st.markdown("#### 🗺️ Topology Notes")
        st.info(case_data.get("topology_note", "No topology note specified."))

    # Show command output viewer
    st.markdown("#### 💻 Cisco CLI Show-Command Output")
    with st.expander("📄 Click to expand/collapse raw Cisco CLI capture", expanded=True):
        st.code(case_data.get("show_output", ""), language="text")

    st.divider()

    # Diagnostic Action Buttons
    btn_col1, btn_col2, btn_col3 = st.columns([2, 2, 2])
    with btn_col1:
        run_rules = st.button("⚙️ Run Deterministic Rule Checker", use_container_width=True, type="secondary")
    with btn_col2:
        run_ai = st.button("🧠 Run AI Diagnosis", use_container_width=True, type="primary")
    with btn_col3:
        run_both = st.button("🚀 Run Complete Diagnostic Suite", use_container_width=True)

    if run_rules or run_both:
        with st.spinner("Analyzing CLI outputs with deterministic Python rules..."):
            st.session_state.current_rule_results = run_rule_checker(case_data)

    if run_ai or run_both:
        with st.spinner("Querying AI Diagnosis Engine with structured schema..."):
            st.session_state.current_ai_diagnosis = run_ai_diagnosis(
                case_id=case_data.get("case_id", ""),
                symptom=case_data.get("symptom", ""),
                topology_note=case_data.get("topology_note", ""),
                show_output=case_data.get("show_output", ""),
                issue_type=case_data.get("issue_type", ""),
                api_key=api_key_input,
                model_name=model_choice,
                force_fallback=force_demo_mode
            )

    # ----------------- DISPLAY RULE CHECKER RESULTS -----------------
    if st.session_state.current_rule_results:
        st.markdown("### ⚙️ Deterministic Rule Checker Findings")
        res = st.session_state.current_rule_results

        # Status indicator pills
        r_cols = st.columns(6)
        checks = [
            ("Duplicate IP", res.get("duplicate_ip", False)),
            ("Wrong Mask", res.get("wrong_mask", False)),
            ("Gateway Mismatch", res.get("gateway_mismatch", False)),
            ("Interface Down", res.get("interface_down", False)),
            ("Missing VLAN", res.get("missing_vlan", False)),
            ("Missing Route", res.get("missing_route", False)),
        ]
        for idx, (name, triggered) in enumerate(checks):
            with r_cols[idx]:
                if triggered:
                    st.error(f"❌ {name}")
                else:
                    st.success(f"✔️ {name} OK")

        st.markdown(f"**Overall Rule Assessment:** `{res.get('overall_status')}`")
        if res.get("details"):
            st.markdown("**Rule Verification Details:**")
            for det in res.get("details", []):
                st.markdown(f"- {det}")
        st.divider()

    # ----------------- DISPLAY AI DIAGNOSIS RESULTS -----------------
    if st.session_state.current_ai_diagnosis:
        st.markdown("### 🧠 AI Diagnosis Output")
        ai_diag = st.session_state.current_ai_diagnosis

        source_label = ai_diag.get("diagnosis_source", "AI Engine")
        st.caption(f"Source: **{source_label}**")

        diag_c1, diag_c2, diag_c3 = st.columns([3, 1, 1])
        with diag_c1:
            st.markdown("#### 🎯 Identified Root Cause")
            st.warning(ai_diag.get("root_cause", "No root cause identified."))
        with diag_c2:
            st.markdown("#### 📊 Confidence")
            conf = ai_diag.get("confidence", "Medium")
            conf_color = "green" if conf == "High" else "orange" if conf == "Medium" else "red"
            st.markdown(f"<h3 style='color: {conf_color}; margin-top: 0;'>{conf}</h3>", unsafe_allow_html=True)
        with diag_c3:
            st.markdown("#### 🌐 OSI Layer")
            st.info(ai_diag.get("osi_layer", "Layer 3"))

        # Evidence Section
        st.markdown("#### 🔎 Cited CLI Evidence")
        evidence_list = ai_diag.get("evidence", [])
        if evidence_list:
            for ev in evidence_list:
                st.markdown(f"• `{ev}`")
        else:
            st.write("No specific evidence cited.")

        # Next Command & Fix Steps
        cmd_c1, cmd_c2 = st.columns([1.5, 2])
        with cmd_c1:
            st.markdown("#### ⌨️ Suggested Next Command")
            st.code(ai_diag.get("next_command", "show running-config"), language="text")
        with cmd_c2:
            st.markdown("#### 🔧 Evidence-Backed Fix Steps (Advisory)")
            fix_steps = ai_diag.get("fix_steps", [])
            for s_idx, step in enumerate(fix_steps, start=1):
                st.markdown(f"**{s_idx}.** `{step}`")

        st.divider()

        # ----------------- HUMAN REVIEW INTERACTION -----------------
        st.markdown("### ✍️ Human-in-the-Loop Review")
        st.markdown("Review the AI diagnosis below. You may **Accept** the AI result, **Edit** the root cause if inaccurate, or **Reject** it entirely.")

        # Check existing review
        existing_review = get_case_review(case_data.get("case_id", ""))
        default_decision = "Accepted"
        default_final_cause = ai_diag.get("root_cause", "")
        default_comment = ""

        if existing_review:
            st.info(f"ℹ️ This case was previously reviewed as **{existing_review.get('human_decision')}** on `{existing_review.get('timestamp')}`.")
            default_decision = existing_review.get("human_decision", "Accepted")
            default_final_cause = existing_review.get("final_root_cause", default_final_cause)
            default_comment = existing_review.get("review_comment", "")

        decision_choice = st.radio(
            "Human Decision",
            ["Accepted", "Edited", "Rejected"],
            index=["Accepted", "Edited", "Rejected"].index(default_decision) if default_decision in ["Accepted", "Edited", "Rejected"] else 0,
            horizontal=True
        )

        final_cause_input = st.text_area(
            "Final Validated Root Cause",
            value=default_final_cause,
            help="If you selected 'Edited', provide the corrected diagnosis here."
        )

        review_comment_input = st.text_input(
            "Engineering Review Comment / Justification",
            value=default_comment,
            placeholder="e.g., Verified against show ip route; AI failed to catch missing default gateway."
        )

        if st.button("💾 Save Human Review", type="primary"):
            success = save_human_review(
                case_id=case_data.get("case_id", ""),
                ai_root_cause=ai_diag.get("root_cause", ""),
                human_decision=decision_choice,
                final_root_cause=final_cause_input,
                review_comment=review_comment_input
            )
            if success:
                st.session_state.reviews_df = load_reviews()
                st.success(f"✅ Review successfully recorded for **{case_data.get('case_id')}** as **{decision_choice}**!")
                st.balloons()


# ----------------- VIEW: CUSTOM CASE SANDBOX -----------------
elif navigation == "🛠️ Custom Case Sandbox":
    st.markdown("<div class='main-header'>🛠️ Custom Case Sandbox</div>", unsafe_allow_html=True)
    st.markdown("<div class='sub-header'>Paste your own Packet Tracer topology notes and show-command outputs for instant diagnosis.</div>", unsafe_allow_html=True)

    st.markdown("""
    <div class='warning-banner'>
        ⚠️ <strong>HUMAN OVERSIGHT:</strong> Test custom network scenarios safely. Changes must be manually validated before applying to lab equipment.
    </div>
    """, unsafe_allow_html=True)

    with st.form("custom_case_form"):
        c_id = st.text_input("Custom Case ID / Name", value="CUSTOM_LAB_01")
        c_type = st.selectbox("Issue Category", ["VLAN", "Default gateway", "DHCP", "DNS", "Routing", "ACL", "NAT", "Wireless", "General"])
        c_symptom = st.text_area("Network Symptom", placeholder="e.g. PC cannot obtain IP address from router DHCP pool.")
        c_topology = st.text_area("Topology Notes", placeholder="e.g. PC1 connected to Switch1 Fa0/1, Gateway is Router1 Gi0/0.")
        c_output = st.text_area("Cisco Show-Command Output", height=200, placeholder="Paste output of 'show ip int brief', 'show running-config', etc.")

        submitted = st.form_submit_button("🚀 Diagnose Custom Network Problem", type="primary")

    if submitted:
        if not c_symptom.strip() or not c_output.strip():
            st.error("Please provide at least a Symptom and Cisco Show-Command output.")
        else:
            custom_dict = {
                "case_id": c_id,
                "issue_type": c_type,
                "symptom": c_symptom,
                "topology_note": c_topology,
                "show_output": c_output,
                "severity": "Medium"
            }

            st.markdown("### ⚙️ Deterministic Rule Checker Analysis")
            rule_res = run_rule_checker(custom_dict)
            st.json(rule_res)

            st.markdown("### 🧠 AI Diagnosis Result")
            ai_res = run_ai_diagnosis(
                case_id=c_id,
                symptom=c_symptom,
                topology_note=c_topology,
                show_output=c_output,
                issue_type=c_type,
                api_key=api_key_input,
                model_name=model_choice,
                force_fallback=force_demo_mode
            )

            st.warning(f"**Identified Root Cause:** {ai_res.get('root_cause')}")
            st.info(f"**Confidence:** {ai_res.get('confidence')} | **OSI Layer:** {ai_res.get('osi_layer')}")
            st.markdown("**Evidence:**")
            for e in ai_res.get("evidence", []):
                st.markdown(f"- `{e}`")
            st.markdown(f"**Next Suggested Command:** `{ai_res.get('next_command')}`")


# ----------------- VIEW: DASHBOARD & ANALYTICS -----------------
elif navigation == "📊 Dashboard & Analytics":
    st.markdown("<div class='main-header'>📊 Network Analytics & Oversight Dashboard</div>", unsafe_allow_html=True)
    st.markdown("<div class='sub-header'>Real-time visualization of network case distributions and AI vs Human agreement metrics.</div>", unsafe_allow_html=True)

    cases_df = st.session_state.cases_df
    reviews_df = load_reviews()
    metrics = calculate_agreement_metrics(reviews_df)

    # Top KPI Metrics Row
    kpi1, kpi2, kpi3, kpi4, kpi5 = st.columns(5)
    with kpi1:
        st.metric("Total Cases", len(cases_df))
    with kpi2:
        st.metric("Reviewed Cases", metrics["total_reviewed"])
    with kpi3:
        st.metric("AI Agreement Rate", metrics["agreement_rate_str"])
    with kpi4:
        st.metric("Accepted", metrics["accepted_count"])
    with kpi5:
        st.metric("Edited / Rejected", f"{metrics['edited_count']} / {metrics['rejected_count']}")

    st.divider()

    # Visual Charts
    col_ch1, col_ch2 = st.columns(2)
    with col_ch1:
        st.markdown("#### 📌 Issue Types Distribution")
        fig1 = plot_issue_types(cases_df)
        st.pyplot(fig1)

    with col_ch2:
        st.markdown("#### ⚠️ Case Severity Breakdown")
        fig2 = plot_severity_distribution(cases_df)
        st.pyplot(fig2)

    col_ch3, col_ch4 = st.columns(2)
    with col_ch3:
        st.markdown("#### 🎯 AI vs Human Agreement Gauge")
        fig3 = plot_agreement_gauge(metrics["agreement_rate"])
        st.pyplot(fig3)

    with col_ch4:
        st.markdown("#### 🧑‍⚖️ Human Review Decision Distribution")
        fig4 = plot_human_decisions(metrics)
        st.pyplot(fig4)

    st.divider()
    st.markdown("### 📋 Completed Human Reviews Table")
    if not reviews_df.empty:
        st.dataframe(reviews_df, use_container_width=True)
        csv_data = reviews_df.to_csv(index=False).encode("utf-8")
        st.download_button("📥 Export Review Log as CSV", data=csv_data, file_name="netsage_review_records.csv", mime="text/csv")
    else:
        st.info("No reviews completed yet. Visit the Troubleshooting Lab to review diagnoses.")


# ----------------- VIEW: RESPONSIBLE AI & GOVERNANCE -----------------
elif navigation == "⚖️ Responsible AI & Governance":
    st.markdown("<div class='main-header'>⚖️ Responsible AI & Governance</div>", unsafe_allow_html=True)
    st.markdown("<div class='sub-header'>Auditable log of AI diagnoses corrected by human reviewers, ensuring transparency and accountability.</div>", unsafe_allow_html=True)

    st.markdown("""
    <div class='warning-banner'>
        🛡️ <strong>RESPONSIBLE AI PILLARS:</strong>
        1. Human-in-the-Loop Final Authority &bull;
        2. Evidence-Bound Reasoning (No Hallucination) &bull;
        3. Explainable Deterministic Rule Baseline &bull;
        4. Complete Audit Trail of AI Corrections
    </div>
    """, unsafe_allow_html=True)

    st.markdown("### 📜 Human Correction Audit Trail (`logs/responsible_ai_log.csv`)")
    audit_df = load_responsible_ai_log()

    if not audit_df.empty:
        st.dataframe(audit_df, use_container_width=True)
        csv_audit = audit_df.to_csv(index=False).encode("utf-8")
        st.download_button("📥 Export Responsible AI Log as CSV", data=csv_audit, file_name="responsible_ai_log.csv", mime="text/csv")
    else:
        st.warning("No audit logs found.")

    st.divider()
    st.markdown("### 🔍 Why Human Review Matters in Network Engineering")
    st.markdown("""
    - **Preventing Outages**: Large language models may misinterpret subtle configuration nuances (e.g. wildcard mask inversions or OSPF area IDs). A human engineer provides the necessary safety barrier.
    - **Compliance & Safety**: Autonomous configuration changes could violate security boundaries (e.g., exposing an internal subnet via Guest Wi-Fi).
    - **Continuous Learning**: Recording human corrections provides clear feedback for prompt tuning and rule refinement.
    """)


# ----------------- VIEW: PROJECT GUIDE & VIVA PREP -----------------
elif navigation == "📚 Project Guide & Viva Prep":
    st.markdown("<div class='main-header'>📚 Project Guide & Viva Prep</div>", unsafe_allow_html=True)
    st.markdown("<div class='sub-header'>Comprehensive guide for presenting NetSage AI to evaluators, including a 5-10 minute demo script and viva answers.</div>", unsafe_allow_html=True)

    tab1, tab2, tab3 = st.tabs(["🎯 5-10 Min Demo Walkthrough", "❓ Top Viva Questions & Answers", "🏗️ System Architecture"])

    with tab1:
        st.markdown("""
        ### ⏱️ Recommended 5-10 Minute Demonstration Script
        
        1. **Introduction (1 min)**:
           - Open **🏠 Home / Overview**. Show the mandatory **Human Oversight Warning Banner**.
           - Explain the objective: NetSage AI is an AI-assisted network troubleshooting helper for Cisco Packet Tracer that **never automatically executes changes**.
        
        2. **Case Selection & CLI Inspection (2 min)**:
           - Go to **🔍 Troubleshooting Lab**.
           - Select **CASE005** (VLAN / Inter-VLAN Routing) or **CASE001** (Wrong VLAN Assignment).
           - Expand the Cisco show-command output to show real CLI output (`show ip int brief`, `show vlan brief`).
        
        3. **Deterministic Rule Verification (1.5 min)**:
           - Click **⚙️ Run Deterministic Rule Checker**.
           - Point out that this is 100% deterministic Python (no AI), checking duplicate IPs, subnet masks, down interfaces, and missing routes.
        
        4. **Evidence-Backed AI Diagnosis (2 min)**:
           - Click **🧠 Run AI Diagnosis**.
           - Highlight that the AI returned **Structured JSON** citing **exact show-command evidence lines**.
           - Show the confidence score, OSI layer, next command, and advisory fix steps.
        
        5. **Human-in-the-Loop Review (1.5 min)**:
           - Explain that the human reviewer has full authority.
           - Choose **Accepted** or **Edited**, enter an engineering comment, and click **💾 Save Human Review**.
        
        6. **Dashboard & Responsible AI Audit (2 min)**:
           - Open **📊 Dashboard & Analytics** to see the live calculated **AI Agreement Rate** `(Accepted / Total Reviewed) * 100`.
           - Open **⚖️ Responsible AI & Governance** to show the **5 documented human corrections** in `logs/responsible_ai_log.csv`.
        """)

    with tab2:
        st.markdown("""
        ### ❓ Frequently Asked Viva Questions & Crisp Answers
        
        **Q1: Why does NetSage AI prohibit the AI from automatically applying fixes?**  
        *Answer:* In production and lab networking, applying unverified configuration commands can cause broadcast storms, routing loops, or complete outages. NetSage AI implements a strict Human-in-the-Loop model where AI is strictly advisory.
        
        **Q2: What is the purpose of having both a deterministic Rule Checker and an AI Diagnosis?**  
        *Answer:* The rule checker provides 100% predictable, zero-hallucination baseline checks for common syntax/status errors (like shutdown interfaces or duplicate IPs). The AI handles broader semantic reasoning across multi-device logs and complex protocol interactions.
        
        **Q3: How is the AI Agreement Rate calculated?**  
        *Answer:* `AI Agreement Rate = (Accepted Diagnoses / Total Reviewed Diagnoses) * 100`. Unreviewed cases are never counted toward agreement.
        
        **Q4: How does NetSage AI ensure the AI does not hallucinate evidence?**  
        *Answer:* The system prompt enforces strict evidence-bound grounding, requiring verbatim quotes from the supplied show commands. If evidence is lacking, confidence is lowered and a `next_command` is suggested.
        
        **Q5: Can this application run without an internet connection or paid OpenAI API key?**  
        *Answer:* Yes! NetSage AI features a built-in Demo/Fallback Mode with high-fidelity preloaded diagnoses for all 35 cases, clearly labeled to ensure transparent demonstration.
        """)

    with tab3:
        st.markdown("""
        ### 🏗️ Technical Architecture
        
        ```
        +-------------------------------------------------------------+
        |                 Streamlit Frontend (app.py)                 |
        +-------------------------------------------------------------+
               |                       |                      |
               v                       v                      v
        +--------------+      +------------------+    +----------------+
        | Rule Checker |      |   AI Diagnosis   |    | Review Manager |
        | (Deterministic)     | (OpenAI/Fallback)|    | (Human Review) |
        +--------------+      +------------------+    +----------------+
               |                       |                      |
               +-----------+-----------+                      |
                           |                                  v
                           v                        +-------------------+
                   +---------------+                | Logs & Audit Trail|
                   | 35+ Case Data |                |  (Responsible AI) |
                   |  (cases.csv)  |                +-------------------+
                   +---------------+
        ```
        """)
