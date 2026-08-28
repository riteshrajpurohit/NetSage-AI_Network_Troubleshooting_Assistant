"""
NetSage AI - Deterministic Rule Checker Engine
Completely deterministic Python module for inspecting Cisco network configurations and outputs.
Operates independently of AI models without hallucination.
"""

import ipaddress
import re
from typing import Any, Dict, List, Optional


def check_duplicate_ip(show_output: str, topology_note: str = "", symptom: str = "") -> tuple[bool, List[str]]:
    """Check for duplicate IP address conflicts."""
    details = []
    has_duplicate = False

    combined = f"{show_output}\n{topology_note}\n{symptom}".lower()

    # Check for Cisco duplicate IP syslog messages
    if "dupaddr" in combined or "duplicate address" in combined or "ip conflict" in combined:
        match = re.search(r"duplicate address\s+([0-9\.]+)", show_output, re.IGNORECASE)
        if match:
            details.append(f"Cisco syslog alert: Duplicate IP address conflict detected for {match.group(1)}.")
        else:
            details.append("IP conflict or duplicate address alert observed in system logs.")
        has_duplicate = True

    # Check for identical IPs on multiple interfaces in show ip int brief
    ip_matches = re.findall(r"([A-Za-z0-9\/\.\-]+)\s+([0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3})\s+YES", show_output)
    if ip_matches:
        seen_ips = {}
        for intf, ip in ip_matches:
            if ip in seen_ips and seen_ips[ip] != intf:
                details.append(f"Interface IP conflict: {ip} is configured on both {seen_ips[ip]} and {intf}.")
                has_duplicate = True
            seen_ips[ip] = intf

    return has_duplicate, details


def check_wrong_subnet_mask(show_output: str, topology_note: str = "", symptom: str = "") -> tuple[bool, List[str]]:
    """Check for incorrect subnet masks or mask mismatches between host and gateway."""
    details = []
    has_wrong_mask = False
    combined = f"{show_output}\n{topology_note}\n{symptom}"

    # Check ACL wildcard mask errors (e.g. 0.0.255.255 used where 0.0.0.255 intended)
    if re.search(r"deny\s+ip\s+192\.168\.\d+\.0\s+0\.0\.255\.255\s+192\.168\.", show_output, re.IGNORECASE):
        details.append("ACL wildcard mask logic error: 0.0.255.255 matches entire 192.168.0.0/16 superset, denying traffic to local gateway.")
        has_wrong_mask = True

    # Extract host IP, mask, and default gateway from ipconfig output if present
    host_ip_match = re.search(r"IPv4 Address[^\:]*:\s*([0-9\.]+)", show_output, re.IGNORECASE)
    mask_match = re.search(r"Subnet Mask[^\:]*:\s*([0-9\.]+)", show_output, re.IGNORECASE)
    gw_match = re.search(r"Default Gateway[^\:]*:\s*([0-9\.]+)", show_output, re.IGNORECASE)

    if host_ip_match and mask_match and gw_match:
        try:
            host_ip = ipaddress.IPv4Address(host_ip_match.group(1).strip())
            mask = mask_match.group(1).strip()
            gw_ip = ipaddress.IPv4Address(gw_match.group(1).strip())

            network = ipaddress.IPv4Network(f"{host_ip}/{mask}", strict=False)
            if gw_ip not in network:
                details.append(f"Subnet mask mismatch: Default Gateway {gw_ip} does not reside in host subnet {network} (Mask: {mask}).")
                has_wrong_mask = True
        except ValueError:
            pass

    return has_wrong_mask, details


def check_gateway_mismatch(show_output: str, topology_note: str = "", symptom: str = "") -> tuple[bool, List[str]]:
    """Check if host default gateway does not match the actual router interface IP."""
    details = []
    has_gw_mismatch = False

    # Extract configured host default gateway
    host_gw_match = re.search(r"Default Gateway[^\:]*:\s*([0-9\.]+)", show_output, re.IGNORECASE)
    # Extract DHCP pool default-router
    dhcp_gw_match = re.search(r"default-router\s+([0-9\.]+)", show_output, re.IGNORECASE)

    # Extract router interface IPs from show ip int brief
    router_ips = re.findall(r"(?:GigabitEthernet|FastEthernet|Ethernet|Serial|Vlan)[0-9\/\.]*\s+([0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3})", show_output, re.IGNORECASE)

    configured_gw = None
    if host_gw_match:
        configured_gw = host_gw_match.group(1).strip()
    elif dhcp_gw_match:
        configured_gw = dhcp_gw_match.group(1).strip()

    if configured_gw and router_ips:
        # Check if configured gateway exists on the router
        if configured_gw not in router_ips:
            # Check if router has an interface in the same subnet prefix (e.g. 192.168.1.x)
            gw_prefix = ".".join(configured_gw.split(".")[:3])
            matching_subnets = [ip for ip in router_ips if ip.startswith(gw_prefix)]
            if matching_subnets:
                details.append(f"Gateway IP mismatch: Host/DHCP configured with {configured_gw}, but router active interface IP is {matching_subnets[0]}.")
                has_gw_mismatch = True
            else:
                details.append(f"Gateway unreachable: Configured gateway {configured_gw} does not match any local router interface ({', '.join(router_ips)}).")
                has_gw_mismatch = True

    # Check unassigned gateway interface
    if re.search(r"GigabitEthernet0\/[0-9]\s+unassigned", show_output, re.IGNORECASE) and "cannot ping default gateway" in f"{symptom} {topology_note}".lower():
        details.append("Router gateway interface has no IP address assigned (unassigned).")
        has_gw_mismatch = True

    return has_gw_mismatch, details


def check_interface_down(show_output: str, topology_note: str = "", symptom: str = "") -> tuple[bool, List[str]]:
    """Check for interfaces that are administratively down or down/down."""
    details = []
    has_interface_down = False

    # Check for administratively down
    admin_down_matches = re.findall(r"([A-Za-z0-9\/\.\-]+)\s+(?:[0-9\.]+|unassigned)\s+YES\s+[a-zA-Z]+\s+administratively down\s+down", show_output, re.IGNORECASE)
    for intf in admin_down_matches:
        details.append(f"Interface {intf} is administratively down (shutdown).")
        has_interface_down = True

    # Check for line protocol down
    down_matches = re.findall(r"([A-Za-z0-9\/\.\-]+)\s+(?:[0-9\.]+|unassigned)\s+YES\s+[a-zA-Z]+\s+down\s+down", show_output, re.IGNORECASE)
    for intf in down_matches:
        details.append(f"Interface {intf} line protocol is down.")
        has_interface_down = True

    # Check running-config explicit shutdown on subinterfaces or interfaces
    if "shutdown" in show_output.lower():
        subint_match = re.search(r"interface\s+([A-Za-z0-9\/\.\-]+)\n(?:\s+[^\n]+\n)*\s+shutdown", show_output, re.IGNORECASE)
        if subint_match and subint_match.group(1) not in admin_down_matches:
            details.append(f"Interface {subint_match.group(1)} has explicit 'shutdown' command in configuration.")
            has_interface_down = True

    return has_interface_down, details


def check_missing_vlan(show_output: str, topology_note: str = "", symptom: str = "") -> tuple[bool, List[str]]:
    """Check for missing VLAN definitions in VLAN database or switchport VLAN mismatches."""
    details = []
    has_missing_vlan = False

    # Check for inactive access mode VLAN
    inactive_match = re.search(r"Access Mode VLAN:\s*([0-9]+)\s*\(inactive\)", show_output, re.IGNORECASE)
    if inactive_match:
        vlan_id = inactive_match.group(1)
        details.append(f"VLAN {vlan_id} is marked '(inactive)' because it is missing from the VLAN database (show vlan brief).")
        has_missing_vlan = True

    # Check for switchport access VLAN mismatch against topology
    access_vlan_match = re.search(r"Access Mode VLAN:\s*([0-9]+)", show_output, re.IGNORECASE)
    topo_vlan_match = re.search(r"VLAN\s*([0-9]+)", f"{topology_note} {symptom}", re.IGNORECASE)
    if access_vlan_match and topo_vlan_match:
        configured_vlan = access_vlan_match.group(1)
        expected_vlan = topo_vlan_match.group(1)
        if configured_vlan != expected_vlan and f"vlan {configured_vlan}" not in topology_note.lower():
            details.append(f"Switchport configured for VLAN {configured_vlan}, but target host requires VLAN {expected_vlan}.")
            has_missing_vlan = True

    # Check for trunk allowed VLAN pruning
    allowed_match = re.search(r"Vlans allowed on trunk\n\s*[A-Za-z0-9\/\.\-]+\s+([0-9\,\-]+)", show_output, re.IGNORECASE)
    if allowed_match and topo_vlan_match:
        allowed_list = allowed_match.group(1).split(",")
        expected_vlan = topo_vlan_match.group(1)
        if expected_vlan not in allowed_list:
            details.append(f"VLAN {expected_vlan} is excluded/pruned from trunk allowed VLAN list ({allowed_match.group(1)}).")
            has_missing_vlan = True

    # Check for native VLAN mismatch
    if "NATIVE_VLAN_MISMATCH" in show_output or ("Native vlan" in show_output and "1" in show_output and "99" in show_output):
        details.append("Trunk link native VLAN mismatch detected between switches.")
        has_missing_vlan = True

    return has_missing_vlan, details


def check_missing_route(show_output: str, topology_note: str = "", symptom: str = "") -> tuple[bool, List[str]]:
    """Check for missing static or dynamic routes to destination subnets."""
    details = []
    has_missing_route = False

    # Check if show ip route is present and lacks route to destination
    if "show ip route" in show_output.lower() or "gateway of last resort" in show_output.lower():
        # Check if static route has invalid next-hop
        static_route_match = re.search(r"S\s+([0-9\.\/]+)\s+\[[0-9\/]+\]\s+via\s+([0-9\.]+)", show_output)
        if static_route_match:
            dest_net = static_route_match.group(1)
            next_hop = static_route_match.group(2)
            # If ARP or interfaces show next hop is non-existent
            if "show arp" in show_output.lower() and next_hop not in show_output:
                details.append(f"Static route for {dest_net} points to invalid/unreachable next-hop IP {next_hop}.")
                has_missing_route = True

        # Check for destination subnet not in routing table
        dest_match = re.search(r"(?:cannot ping|cannot reach|cannot communicate with)[^\d]*([0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3})", f"{symptom} {topology_note}", re.IGNORECASE)
        if dest_match:
            dest_ip = dest_match.group(1)
            dest_prefix = ".".join(dest_ip.split(".")[:3])
            if dest_prefix not in show_output and "0.0.0.0/0" not in show_output:
                details.append(f"Routing table does not contain a route for destination network ({dest_prefix}.0/24) or default route.")
                has_missing_route = True

        if "Gateway of last resort is not set" in show_output and ("Success rate is 0 percent" in show_output or "timeout" in show_output.lower()):
            if not has_missing_route:
                details.append("No default gateway/gateway of last resort set on router, and ping to remote destination failed.")
                has_missing_route = True

    return has_missing_route, details


def run_rule_checker(case_dict: Dict[str, Any]) -> Dict[str, Any]:
    """
    Run all deterministic rule checks against a network case dictionary.
    Returns structured results.
    """
    show_output = str(case_dict.get("show_output", ""))
    topology_note = str(case_dict.get("topology_note", ""))
    symptom = str(case_dict.get("symptom", ""))

    dup_ip, dup_details = check_duplicate_ip(show_output, topology_note, symptom)
    wrong_mask, mask_details = check_wrong_subnet_mask(show_output, topology_note, symptom)
    gw_mismatch, gw_details = check_gateway_mismatch(show_output, topology_note, symptom)
    intf_down, intf_details = check_interface_down(show_output, topology_note, symptom)
    missing_vlan, vlan_details = check_missing_vlan(show_output, topology_note, symptom)
    missing_route, route_details = check_missing_route(show_output, topology_note, symptom)

    all_details = dup_details + mask_details + gw_details + intf_details + vlan_details + route_details

    # Compute overall status summary
    status_items = []
    if dup_ip:
        status_items.append("Duplicate IP Conflict")
    if wrong_mask:
        status_items.append("Subnet Mask / Wildcard Mismatch")
    if gw_mismatch:
        status_items.append("Potential Gateway Mismatch")
    if intf_down:
        status_items.append("Interface Down / Shutdown")
    if missing_vlan:
        status_items.append("VLAN / Switchport Configuration Issue")
    if missing_route:
        status_items.append("Missing or Invalid Route")

    if status_items:
        overall_status = " | ".join(status_items)
    else:
        overall_status = "No basic deterministic L1-L3 configuration rule violations detected (Check higher-layer protocols or ACL/NAT/DHCP rules)."

    return {
        "duplicate_ip": dup_ip,
        "wrong_mask": wrong_mask,
        "gateway_mismatch": gw_mismatch,
        "interface_down": intf_down,
        "missing_vlan": missing_vlan,
        "missing_route": missing_route,
        "overall_status": overall_status,
        "details": all_details,
    }
