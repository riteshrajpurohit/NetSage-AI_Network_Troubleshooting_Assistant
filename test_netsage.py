"""
NetSage AI - Automated Unit Test Suite
Tests deterministic rule checks, AI response validation, case loading, human review manager, and metrics.
"""

import os
import unittest
from pathlib import Path
import pandas as pd

from ai_diagnosis import (
    FALLBACK_DIAGNOSES,
    generate_fallback_diagnosis,
    run_ai_diagnosis,
    validate_ai_response,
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
from rule_checker import (
    check_duplicate_ip,
    check_gateway_mismatch,
    check_interface_down,
    check_missing_route,
    check_missing_vlan,
    check_wrong_subnet_mask,
    run_rule_checker,
)


class TestNetSageAI(unittest.TestCase):
    """Test suite for NetSage AI core components."""

    def setUp(self):
        self.cases_df = load_cases()

    # 1. Dataset Integrity Tests
    def test_case_dataset_size_and_columns(self):
        """Verify that at least 30 cases exist and all mandatory columns are present."""
        self.assertFalse(self.cases_df.empty, "Case dataset must not be empty.")
        self.assertGreaterEqual(len(self.cases_df), 30, f"Expected >= 30 cases, found {len(self.cases_df)}")

        required_cols = [
            "case_id", "issue_type", "symptom", "topology_note",
            "show_output", "expected_fault", "osi_layer", "concept", "severity"
        ]
        for col in required_cols:
            self.assertIn(col, self.cases_df.columns, f"Missing column: {col}")

    def test_case_coverage_of_all_fault_types(self):
        """Verify all 8 mandatory fault categories exist in the dataset."""
        expected_types = ["VLAN", "Default gateway", "DHCP", "DNS", "Routing", "ACL", "NAT", "Wireless"]
        unique_types = self.cases_df["issue_type"].unique().tolist()
        for exp in expected_types:
            self.assertIn(exp, unique_types, f"Missing required fault category: {exp}")

    # 2. Rule Checker Tests
    def test_duplicate_ip_detection(self):
        """Test detection of duplicate IP addresses."""
        show_output = "%IP-4-DUPADDR: Duplicate address 10.0.0.1 on GigabitEthernet0/1"
        triggered, details = check_duplicate_ip(show_output)
        self.assertTrue(triggered)
        self.assertTrue(any("10.0.0.1" in d for d in details))

    def test_wrong_subnet_mask_detection(self):
        """Test detection of subnet mask / wildcard mask errors."""
        show_output = (
            "PC1> ipconfig\n"
            "IPv4 Address. . . . : 192.168.10.50\n"
            "Subnet Mask . . . . : 255.255.255.0\n"
            "Default Gateway . . : 192.168.20.1\n"
        )
        triggered, details = check_wrong_subnet_mask(show_output)
        self.assertTrue(triggered)
        self.assertTrue(any("mismatch" in d.lower() for d in details))

    def test_gateway_mismatch_detection(self):
        """Test detection of host default gateway mismatch against router interface."""
        show_output = (
            "PC1> ipconfig\n"
            "Default Gateway. . . : 192.168.1.254\n"
            "Router1# show ip interface brief\n"
            "GigabitEthernet0/0     192.168.1.1     YES manual up up\n"
        )
        triggered, details = check_gateway_mismatch(show_output)
        self.assertTrue(triggered)

    def test_interface_down_detection(self):
        """Test detection of administratively down interfaces."""
        show_output = (
            "Router1# show ip interface brief\n"
            "GigabitEthernet0/0     192.168.10.1    YES manual administratively down down\n"
        )
        triggered, details = check_interface_down(show_output)
        self.assertTrue(triggered)
        self.assertTrue(any("GigabitEthernet0/0" in d for d in details))

    def test_missing_vlan_detection(self):
        """Test detection of inactive / missing VLANs."""
        show_output = (
            "Switch2# show interfaces FastEthernet0/5 switchport\n"
            "Access Mode VLAN: 20 (inactive)\n"
        )
        triggered, details = check_missing_vlan(show_output)
        self.assertTrue(triggered)

    def test_missing_route_detection(self):
        """Test detection of missing routes in routing table."""
        show_output = (
            "R1# show ip route\n"
            "Gateway of last resort is not set\n"
            "C 10.1.1.0 is directly connected\n"
            "Success rate is 0 percent (0/5)\n"
        )
        symptom = "PC in Subnet A cannot reach 10.1.2.5"
        triggered, details = check_missing_route(show_output, symptom=symptom)
        self.assertTrue(triggered)

    # 3. AI Diagnosis & Validation Tests
    def test_ai_json_validation_valid(self):
        """Test validation of well-formed AI response."""
        valid_response = {
            "root_cause": "Switchport assigned to wrong VLAN.",
            "confidence": "High",
            "osi_layer": "Layer 2",
            "evidence": ["Fa0/1 in VLAN 10"],
            "next_command": "show vlan brief",
            "fix_steps": ["switchport access vlan 30"],
            "severity": "High"
        }
        is_valid, msg, validated = validate_ai_response(valid_response)
        self.assertTrue(is_valid)
        self.assertEqual(validated["confidence"], "High")

    def test_ai_json_validation_missing_field(self):
        """Test validation catches missing required fields."""
        invalid_response = {
            "root_cause": "Faulty route",
            "confidence": "Medium"
            # Missing osi_layer, evidence, etc.
        }
        is_valid, msg, validated = validate_ai_response(invalid_response)
        self.assertFalse(is_valid)
        self.assertIn("Missing required JSON fields", msg)

    def test_ai_fallback_diagnosis_mode(self):
        """Test that AI fallback produces evidence-backed results for preloaded cases."""
        diagnosis = run_ai_diagnosis(
            case_id="CASE001",
            symptom="PC cannot ping same VLAN host",
            topology_note="PC1 connected to Fa0/1",
            show_output="Access Mode VLAN: 10 (SALES)",
            force_fallback=True
        )
        self.assertIn("root_cause", diagnosis)
        self.assertIn("evidence", diagnosis)
        self.assertGreaterEqual(len(diagnosis["evidence"]), 1)
        self.assertEqual(diagnosis["confidence"], "High")

    # 4. Human Review & Metrics Tests
    def test_human_review_saving_and_metrics(self):
        """Test saving a review and computing agreement rate accurately."""
        save_human_review(
            case_id="TEST_CASE_999",
            ai_root_cause="AI identified wrong gateway.",
            human_decision="Accepted",
            final_root_cause="AI identified wrong gateway.",
            review_comment="Confirmed via show run"
        )

        review = get_case_review("TEST_CASE_999")
        self.assertIsNotNone(review)
        self.assertEqual(review["human_decision"], "Accepted")

        # Test metrics calculation
        test_df = pd.DataFrame([
            {"case_id": "C1", "human_decision": "Accepted"},
            {"case_id": "C2", "human_decision": "Accepted"},
            {"case_id": "C3", "human_decision": "Edited"},
            {"case_id": "C4", "human_decision": "Rejected"},
        ])
        metrics = calculate_agreement_metrics(test_df)
        self.assertEqual(metrics["total_reviewed"], 4)
        self.assertEqual(metrics["accepted_count"], 2)
        self.assertEqual(metrics["edited_count"], 1)
        self.assertEqual(metrics["rejected_count"], 1)
        self.assertEqual(metrics["agreement_rate"], 50.0)

    def test_responsible_ai_log_loading(self):
        """Test that the responsible AI log loads at least 5 corrections."""
        log_df = load_responsible_ai_log()
        self.assertFalse(log_df.empty, "Responsible AI log should contain initial records.")
        self.assertGreaterEqual(len(log_df), 5, f"Expected >= 5 responsible AI log records, found {len(log_df)}")


if __name__ == "__main__":
    unittest.main()
