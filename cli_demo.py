"""
NetSage AI - Interactive Direct Console Demo (No Web Browser Required)
Runs the entire 15-step troubleshooting, deterministic rule check, AI diagnosis,
human review workflow, and agreement analytics directly in your Python console.
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from data_loader import load_cases, get_case_by_id, load_responsible_ai_log
from rule_checker import run_rule_checker
from ai_diagnosis import run_ai_diagnosis
from review_manager import save_human_review, calculate_agreement_metrics, load_reviews


def clear_banner():
    print("\n" + "=" * 75)
    print("      🌐 NETSAGE AI — CONSOLE TROUBLESHOOTING DEMONSTRATION")
    print("=" * 75)


def run_interactive_demo():
    clear_banner()
    cases_df = load_cases()
    if cases_df.empty:
        print("[ERROR] Could not load data/cases.csv. Make sure the file exists.")
        return

    print(f"\n[INFO] Loaded {len(cases_df)} Cisco Packet Tracer cases across 8 fault categories.")
    print("Categories: VLAN, Default gateway, DHCP, DNS, Routing, ACL, NAT, Wireless\n")

    # Display first few sample cases
    print("Select a case to troubleshoot:")
    sample_cases = ["CASE001", "CASE005", "CASE006", "CASE010", "CASE015", "CASE019", "CASE024", "CASE029", "CASE035"]
    for cid in sample_cases:
        c = get_case_by_id(cid, cases_df)
        if c:
            print(f"  [{c['case_id']}] ({c['issue_type']}) - {c['symptom'][:55]}...")

    print("\nOr type any Case ID between CASE001 and CASE035 (default is CASE005):")
    user_choice = input("Enter Case ID [CASE005]: ").strip().upper()
    if not user_choice:
        user_choice = "CASE005"

    case = get_case_by_id(user_choice, cases_df)
    if not case:
        print(f"[WARN] Case '{user_choice}' not found. Defaulting to CASE005.")
        case = get_case_by_id("CASE005", cases_df)

    # 1. Show Symptom & Topology
    print("\n" + "-" * 75)
    print(f"📌 CASE DETAILS: {case['case_id']} | Category: {case['issue_type']} | Severity: {case['severity']}")
    print("-" * 75)
    print(f"• Symptom:        {case['symptom']}")
    print(f"• Topology Notes: {case['topology_note']}")
    print(f"• Target Layer:   {case['osi_layer']}")
    print(f"• Concept:        {case['concept']}")

    # 2. Show Cisco CLI Output
    print("\n💻 CISCO SHOW COMMAND OUTPUT:")
    print("~" * 60)
    print(case['show_output'])
    print("~" * 60)

    # 3. Deterministic Rule Checker
    input("\n[Press Enter to run Deterministic Rule Checker]...")
    print("\n⚙️ RUNNING DETERMINISTIC RULE CHECKER (100% Python, Zero Hallucination)...")
    rule_res = run_rule_checker(case)
    print(f"• Overall Assessment: {rule_res['overall_status']}")
    print(f"• Duplicate IP:       {rule_res['duplicate_ip']}")
    print(f"• Wrong Subnet Mask:  {rule_res['wrong_mask']}")
    print(f"• Gateway Mismatch:   {rule_res['gateway_mismatch']}")
    print(f"• Interface Down:     {rule_res['interface_down']}")
    print(f"• Missing VLAN:       {rule_res['missing_vlan']}")
    print(f"• Missing Route:      {rule_res['missing_route']}")
    if rule_res['details']:
        print("• Rule Details:")
        for det in rule_res['details']:
            print(f"    - {det}")

    # 4. AI Diagnosis
    input("\n[Press Enter to run Evidence-Backed AI Diagnosis]...")
    print("\n🧠 RUNNING EVIDENCE-BACKED AI DIAGNOSIS ENGINE...")
    ai_diag = run_ai_diagnosis(
        case_id=case['case_id'],
        symptom=case['symptom'],
        topology_note=case['topology_note'],
        show_output=case['show_output'],
        issue_type=case['issue_type'],
        force_fallback=True  # High-fidelity offline demo mode
    )

    print(f"\n🎯 ROOT CAUSE:     {ai_diag['root_cause']}")
    print(f"📊 CONFIDENCE:     {ai_diag['confidence']}")
    print(f"🌐 OSI LAYER:      {ai_diag['osi_layer']}")
    print(f"⚠️ SEVERITY:       {ai_diag['severity']}")
    print(f"🔎 CITED EVIDENCE:")
    for ev in ai_diag.get('evidence', []):
        print(f"    • {ev}")
    print(f"⌨️ NEXT COMMAND:   {ai_diag['next_command']}")
    print(f"🔧 ADVISORY FIX STEPS:")
    for idx, step in enumerate(ai_diag.get('fix_steps', []), 1):
        print(f"    {idx}. {step}")

    # 5. Human-in-the-Loop Review
    print("\n" + "=" * 75)
    print("✍️ HUMAN-IN-THE-LOOP REVIEW WORKFLOW")
    print("=" * 75)
    print("The AI cannot apply fixes automatically. Please review the diagnosis:")
    print("  1) Accept (Confirm AI diagnosis is accurate)")
    print("  2) Edit   (Correct the AI diagnosis)")
    print("  3) Reject (Reject the AI diagnosis)")
    
    choice = input("\nEnter your decision (1=Accept, 2=Edit, 3=Reject) [1]: ").strip()
    decision_map = {"1": "Accepted", "2": "Edited", "3": "Rejected", "": "Accepted"}
    human_decision = decision_map.get(choice, "Accepted")

    final_root_cause = ai_diag['root_cause']
    if human_decision == "Edited":
        final_root_cause = input("Enter corrected root cause: ").strip() or ai_diag['root_cause']

    comment = input("Enter engineering comment [e.g., Verified against show commands]: ").strip()
    if not comment:
        comment = f"Reviewed and marked as {human_decision} by network engineer."

    # Save review
    save_human_review(
        case_id=case['case_id'],
        ai_root_cause=ai_diag['root_cause'],
        human_decision=human_decision,
        final_root_cause=final_root_cause,
        review_comment=comment
    )
    print(f"\n[SUCCESS] Review saved! Recorded decision: '{human_decision}' for {case['case_id']}.")

    # 6. Analytics & Responsible AI summary
    reviews_df = load_reviews()
    metrics = calculate_agreement_metrics(reviews_df)

    print("\n" + "=" * 75)
    print("📊 CURRENT NETWORK DIAGNOSTIC ANALYTICS")
    print("=" * 75)
    print(f"• Total Human Reviews:    {metrics['total_reviewed']}")
    print(f"• Accepted Count:         {metrics['accepted_count']}")
    print(f"• Edited Count:           {metrics['edited_count']}")
    print(f"• Rejected Count:         {metrics['rejected_count']}")
    print(f"• AI vs Human Agreement:  {metrics['agreement_rate_str']}")

    audit_df = load_responsible_ai_log()
    print(f"\n📜 Responsible AI Audit Log Records: {len(audit_df)} documented human corrections.")
    print("=" * 75)
    print("\nDemonstration complete! You can also run 'run_app.bat' or 'python run.py' for the visual dashboard.\n")


if __name__ == "__main__":
    run_interactive_demo()
