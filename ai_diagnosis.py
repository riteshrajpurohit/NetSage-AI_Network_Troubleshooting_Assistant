"""
NetSage AI - AI Diagnosis Engine
Interfaces with OpenAI-compatible LLM APIs for structured network diagnosis.
Includes high-fidelity Demo / Fallback Mode when no API key is present.
"""

import json
import os
import re
from typing import Any, Dict, List, Optional, Tuple
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass


# Built-in high fidelity fallback responses for all 35 lab cases
FALLBACK_DIAGNOSES: Dict[str, Dict[str, Any]] = {
    "CASE001": {
        "root_cause": "Switchport FastEthernet0/1 is incorrectly assigned to VLAN 10 (SALES) instead of VLAN 30 (ENGINEERING), isolating PC1 into the wrong broadcast domain.",
        "confidence": "High",
        "osi_layer": "Layer 2 (Data Link)",
        "evidence": [
            "show vlan brief displays Fa0/1 actively bound under VLAN 10 (SALES).",
            "show interfaces FastEthernet0/1 switchport confirms 'Access Mode VLAN: 10 (SALES)' rather than VLAN 30."
        ],
        "next_command": "show mac address-table interface FastEthernet0/1",
        "fix_steps": [
            "configure terminal",
            "interface FastEthernet0/1",
            "switchport mode access",
            "switchport access vlan 30",
            "end",
            "show vlan brief"
        ],
        "severity": "High"
    },
    "CASE002": {
        "root_cause": "VLAN 20 is not created in the switch VLAN database on Switch2, causing port Fa0/5 to enter an inactive state.",
        "confidence": "High",
        "osi_layer": "Layer 2 (Data Link)",
        "evidence": [
            "show vlan brief lacks any entry for VLAN 20.",
            "show interfaces FastEthernet0/5 switchport explicitly reports 'Access Mode VLAN: 20 (inactive)'."
        ],
        "next_command": "show vlan summary",
        "fix_steps": [
            "configure terminal",
            "vlan 20",
            "name MARKETING",
            "end",
            "show vlan brief"
        ],
        "severity": "High"
    },
    "CASE003": {
        "root_cause": "Native VLAN mismatch across the 802.1Q trunk link between Switch1 (Native VLAN 1) and Switch2 (Native VLAN 99).",
        "confidence": "High",
        "osi_layer": "Layer 2 (Data Link)",
        "evidence": [
            "show interfaces trunk on Switch1 reports 'Native vlan 1' on Fa0/24.",
            "show interfaces trunk on Switch2 reports 'Native vlan 99' on Fa0/24.",
            "%CDP-4-NATIVE_VLAN_MISMATCH syslog alert directly logs mismatch on FastEthernet0/24 (1) vs (99)."
        ],
        "next_command": "show interfaces trunk",
        "fix_steps": [
            "configure terminal",
            "interface FastEthernet0/24",
            "switchport trunk native vlan 99",
            "end",
            "show interfaces trunk"
        ],
        "severity": "Medium"
    },
    "CASE004": {
        "root_cause": "VLAN 30 is pruned from the allowed VLAN list on trunk interface FastEthernet0/24, preventing VLAN 30 frames from traversing to the router.",
        "confidence": "High",
        "osi_layer": "Layer 2 (Data Link)",
        "evidence": [
            "show interfaces trunk lists 'Vlans allowed on trunk: 10,20'.",
            "show running-config interface Fa0/24 shows explicit command 'switchport trunk allowed vlan 10,20' omitting 30."
        ],
        "next_command": "show running-config interface FastEthernet0/24",
        "fix_steps": [
            "configure terminal",
            "interface FastEthernet0/24",
            "switchport trunk allowed vlan add 30",
            "end",
            "show interfaces trunk"
        ],
        "severity": "High"
    },
    "CASE005": {
        "root_cause": "Inter-VLAN routing failure at Layer 3: Router subinterface GigabitEthernet0/0.30 serving VLAN 30 is administratively shutdown.",
        "confidence": "Medium",
        "osi_layer": "Layer 3 (Network)",
        "evidence": [
            "show ip interface brief shows GigabitEthernet0/0.30 status 'down' and protocol 'down'.",
            "show running-config interface GigabitEthernet0/0.30 contains 'shutdown'.",
            "show ip route is missing connected route 192.168.30.0/24."
        ],
        "next_command": "show ip route && show access-lists && show interfaces trunk",
        "fix_steps": [
            "configure terminal",
            "interface GigabitEthernet0/0.30",
            "no shutdown",
            "end",
            "show ip route"
        ],
        "severity": "High"
    },
    "CASE006": {
        "root_cause": "Host PC1 is configured with incorrect default gateway IP 192.168.1.254 instead of Router1 interface IP 192.168.1.1.",
        "confidence": "High",
        "osi_layer": "Layer 3 (Network)",
        "evidence": [
            "PC1 ipconfig shows 'Default Gateway: 192.168.1.254'.",
            "Router1 show ip interface brief shows GigabitEthernet0/0 is configured with '192.168.1.1'."
        ],
        "next_command": "show arp",
        "fix_steps": [
            "On PC1 network adapter settings, change Default Gateway to 192.168.1.1.",
            "Verify connectivity by executing: ping 192.168.1.1 and ping 203.0.113.2"
        ],
        "severity": "High"
    },
    "CASE007": {
        "root_cause": "Host PC1 has its default gateway configured in a different IP subnet (192.168.20.1) than its own interface IP (192.168.10.50/24).",
        "confidence": "High",
        "osi_layer": "Layer 3 (Network)",
        "evidence": [
            "PC1 ipconfig displays IPv4 192.168.10.50, Mask 255.255.255.0, Default Gateway 192.168.20.1.",
            "Router1 GigabitEthernet0/0.10 holds the correct local gateway IP 192.168.10.1."
        ],
        "next_command": "show ip interface brief",
        "fix_steps": [
            "Update PC1 IPv4 configuration to set Default Gateway to 192.168.10.1.",
            "Run ipconfig /all to verify settings and test ping to 192.168.10.1."
        ],
        "severity": "High"
    },
    "CASE008": {
        "root_cause": "Router default gateway interface GigabitEthernet0/0 is administratively shut down.",
        "confidence": "High",
        "osi_layer": "Layer 1 (Physical)",
        "evidence": [
            "show ip interface brief reports GigabitEthernet0/0 as 'administratively down'.",
            "show running-config interface GigabitEthernet0/0 contains the 'shutdown' directive."
        ],
        "next_command": "show interfaces GigabitEthernet0/0",
        "fix_steps": [
            "configure terminal",
            "interface GigabitEthernet0/0",
            "no shutdown",
            "end",
            "show ip interface brief"
        ],
        "severity": "Critical"
    },
    "CASE009": {
        "root_cause": "Router interface GigabitEthernet0/1 facing the Engineering subnet has no IP address assigned.",
        "confidence": "High",
        "osi_layer": "Layer 3 (Network)",
        "evidence": [
            "show ip interface brief lists GigabitEthernet0/1 IP-Address as 'unassigned'.",
            "show running-config shows 'no ip address' under interface GigabitEthernet0/1."
        ],
        "next_command": "show running-config interface GigabitEthernet0/1",
        "fix_steps": [
            "configure terminal",
            "interface GigabitEthernet0/1",
            "ip address 172.16.10.1 255.255.255.0",
            "no shutdown",
            "end"
        ],
        "severity": "High"
    },
    "CASE010": {
        "root_cause": "DHCP address pool SALES_POOL is 100% exhausted with 0 free IP addresses remaining for new lease requests.",
        "confidence": "High",
        "osi_layer": "Layer 7 (Application)",
        "evidence": [
            "show ip dhcp pool SALES_POOL shows 'Utilization mark: 100', 'Free addresses: 0'.",
            "show ip dhcp binding shows all 6 usable pool leases allocated."
        ],
        "next_command": "show ip dhcp pool SALES_POOL",
        "fix_steps": [
            "configure terminal",
            "ip dhcp pool SALES_POOL",
            "Expand pool network or adjust excluded-address range to free up host addresses.",
            "clear ip dhcp binding * (if stale leases exist)"
        ],
        "severity": "High"
    },
    "CASE011": {
        "root_cause": "Missing 'ip dhcp excluded-address' configuration on the router caused DHCP server to allocate static printer IP 192.168.1.10 to a DHCP client.",
        "confidence": "High",
        "osi_layer": "Layer 3 (Network)",
        "evidence": [
            "show running-config lacks any 'ip dhcp excluded-address' statement.",
            "show ip dhcp binding shows lease issued for 192.168.1.10 which is statically configured on printer."
        ],
        "next_command": "show ip dhcp conflict",
        "fix_steps": [
            "configure terminal",
            "ip dhcp excluded-address 192.168.1.1 192.168.1.15",
            "clear ip dhcp binding 192.168.1.10",
            "end"
        ],
        "severity": "High"
    },
    "CASE012": {
        "root_cause": "Router subinterface GigabitEthernet0/0.20 is missing 'ip helper-address 192.168.10.100' to forward broadcast DHCP requests across subnets.",
        "confidence": "High",
        "osi_layer": "Layer 7 (Application)",
        "evidence": [
            "show ip interface GigabitEthernet0/0.20 confirms 'Helper address is not set'.",
            "show running-config interface GigabitEthernet0/0.20 has no ip helper-address configured."
        ],
        "next_command": "show ip interface GigabitEthernet0/0.20",
        "fix_steps": [
            "configure terminal",
            "interface GigabitEthernet0/0.20",
            "ip helper-address 192.168.10.100",
            "end"
        ],
        "severity": "High"
    },
    "CASE013": {
        "root_cause": "DHCP service is globally disabled on Router1 via 'no service dhcp' command.",
        "confidence": "High",
        "osi_layer": "Layer 7 (Application)",
        "evidence": [
            "show running-config includes explicit command 'no service dhcp'.",
            "show ip dhcp binding reports 'Total DHCP bindings: 0'."
        ],
        "next_command": "show service",
        "fix_steps": [
            "configure terminal",
            "service dhcp",
            "end",
            "show ip dhcp binding"
        ],
        "severity": "Critical"
    },
    "CASE014": {
        "root_cause": "DHCP pool option 'default-router' is configured with 192.168.10.254 instead of the actual router gateway IP 192.168.10.1.",
        "confidence": "High",
        "osi_layer": "Layer 7 (Application)",
        "evidence": [
            "show running-config section dhcp has 'default-router 192.168.10.254'.",
            "show ip interface brief shows GigabitEthernet0/0 is 192.168.10.1."
        ],
        "next_command": "show ip dhcp pool VLAN10_POOL",
        "fix_steps": [
            "configure terminal",
            "ip dhcp pool VLAN10_POOL",
            "default-router 192.168.10.1",
            "end",
            "Renew DHCP leases on clients: ipconfig /renew"
        ],
        "severity": "High"
    },
    "CASE015": {
        "root_cause": "Client PC is manually configured with an unreachable DNS server IP address (192.168.1.250) instead of the actual DNS server (192.168.1.53).",
        "confidence": "High",
        "osi_layer": "Layer 7 (Application)",
        "evidence": [
            "PC1 ipconfig shows 'DNS Server: 192.168.1.250'.",
            "PC1 ping to 192.168.1.250 results in 'Request timed out'."
        ],
        "next_command": "show ip route",
        "fix_steps": [
            "Modify PC1 IPv4 DNS configuration: set Primary DNS server to 192.168.1.53.",
            "Test DNS resolution with nslookup www.cisco.com."
        ],
        "severity": "Medium"
    },
    "CASE016": {
        "root_cause": "Internal DNS server zone corp.local is missing the host address (A) resource record for intranet.corp.local.",
        "confidence": "High",
        "osi_layer": "Layer 7 (Application)",
        "evidence": [
            "DNS-Server show dns-records shows no A record for intranet.corp.local.",
            "nslookup intranet.corp.local returns 'Non-existent domain' from 192.168.10.5."
        ],
        "next_command": "show running-config",
        "fix_steps": [
            "Access DNS server administration console.",
            "Add Host A record: Name='intranet', IP='192.168.10.20', TTL=86400.",
            "Run nslookup intranet.corp.local on client to verify resolution."
        ],
        "severity": "Medium"
    },
    "CASE017": {
        "root_cause": "Extended ACL 101 on WAN interface Gi0/1 explicitly denies outbound DNS traffic on UDP port 53.",
        "confidence": "High",
        "osi_layer": "Layer 4 (Transport)",
        "evidence": [
            "show access-lists 101 line 30 shows 'deny udp 192.168.1.0 0.0.0.255 any eq domain (matches: 142)'.",
            "show running-config interface Gi0/1 has 'ip access-group 101 out'."
        ],
        "next_command": "show access-lists 101",
        "fix_steps": [
            "configure terminal",
            "ip access-list extended 101",
            "no 30",
            "30 permit udp 192.168.1.0 0.0.0.255 any eq domain",
            "end"
        ],
        "severity": "High"
    },
    "CASE018": {
        "root_cause": "DNS domain name resolution is globally disabled on the Cisco router via 'no ip domain-lookup'.",
        "confidence": "High",
        "osi_layer": "Layer 7 (Application)",
        "evidence": [
            "show running-config includes 'no ip domain-lookup'.",
            "Router ping www.cisco.com throws '% Unrecognized host or address, or protocol not running.'."
        ],
        "next_command": "show hosts",
        "fix_steps": [
            "configure terminal",
            "ip domain-lookup",
            "end",
            "ping www.cisco.com"
        ],
        "severity": "Low"
    },
    "CASE019": {
        "root_cause": "Router R1 is missing a route for destination network 10.1.2.0/24 in its routing table.",
        "confidence": "High",
        "osi_layer": "Layer 3 (Network)",
        "evidence": [
            "show ip route has no entry for 10.1.2.0/24.",
            "Gateway of last resort is not set on R1.",
            "Ping to 10.1.2.1 yields 'Success rate is 0 percent (0/5)'."
        ],
        "next_command": "show ip route static",
        "fix_steps": [
            "configure terminal",
            "ip route 10.1.2.0 255.255.255.0 192.168.12.2",
            "end",
            "show ip route"
        ],
        "severity": "High"
    },
    "CASE020": {
        "root_cause": "Static route on R1 points to an invalid/non-existent next-hop IP 192.168.12.3 instead of peer IP 192.168.12.2.",
        "confidence": "High",
        "osi_layer": "Layer 3 (Network)",
        "evidence": [
            "show ip route static shows 'S 172.16.50.0/24 [1/0] via 192.168.12.3'.",
            "show arp confirms peer router active IP on the link is 192.168.12.2."
        ],
        "next_command": "show arp",
        "fix_steps": [
            "configure terminal",
            "no ip route 172.16.50.0 255.255.255.0 192.168.12.3",
            "ip route 172.16.50.0 255.255.255.0 192.168.12.2",
            "end",
            "show ip route"
        ],
        "severity": "High"
    },
    "CASE021": {
        "root_cause": "OSPF neighbor adjacency failure due to Area ID mismatch on connecting link 10.0.0.0/30 (R1 is Area 0, R2 is Area 1).",
        "confidence": "High",
        "osi_layer": "Layer 3 (Network)",
        "evidence": [
            "R1 show running-config has 'network 10.0.0.0 0.0.0.3 area 0'.",
            "R2 show running-config has 'network 10.0.0.0 0.0.0.3 area 1'.",
            "show ip ospf neighbor on R1 reports no neighbors."
        ],
        "next_command": "show ip ospf interface GigabitEthernet0/0",
        "fix_steps": [
            "On R2: configure terminal",
            "router ospf 1",
            "no network 10.0.0.0 0.0.0.3 area 1",
            "network 10.0.0.0 0.0.0.3 area 0",
            "end",
            "show ip ospf neighbor"
        ],
        "severity": "High"
    },
    "CASE022": {
        "root_cause": "Interface GigabitEthernet0/1 is configured as an OSPF passive-interface on R1, suppressing OSPF Hello packets towards Dist-SW1.",
        "confidence": "High",
        "osi_layer": "Layer 3 (Network)",
        "evidence": [
            "show running-config includes 'passive-interface GigabitEthernet0/1'.",
            "show ip ospf interface Gi0/1 shows 'No OSPF hellos sent/received (passive interface)'."
        ],
        "next_command": "show ip ospf neighbor",
        "fix_steps": [
            "configure terminal",
            "router ospf 1",
            "no passive-interface GigabitEthernet0/1",
            "end",
            "show ip ospf neighbor"
        ],
        "severity": "High"
    },
    "CASE023": {
        "root_cause": "Duplicate IP address 10.0.0.1 is configured on both R1 and R2 GigabitEthernet0/1 interfaces on the same point-to-point link.",
        "confidence": "High",
        "osi_layer": "Layer 3 (Network)",
        "evidence": [
            "R1 and R2 show ip interface brief both list GigabitEthernet0/1 with IP 10.0.0.1.",
            "R1 syslog reports '%IP-4-DUPADDR: Duplicate address 10.0.0.1 on GigabitEthernet0/1'."
        ],
        "next_command": "show ip interface brief",
        "fix_steps": [
            "On R2: configure terminal",
            "interface GigabitEthernet0/1",
            "ip address 10.0.0.2 255.255.255.252",
            "end",
            "ping 10.0.0.1"
        ],
        "severity": "Critical"
    },
    "CASE024": {
        "root_cause": "Standard ACL 10 line 10 explicitly denies subnet 192.168.20.0/24 from exiting GigabitEthernet0/0.10 to File Server.",
        "confidence": "High",
        "osi_layer": "Layer 3 (Network)",
        "evidence": [
            "show access-lists 10 shows '10 deny 192.168.20.0, wildcard bits 0.0.0.255 (match 82)'.",
            "show running-config interface Gi0/0.10 has 'ip access-group 10 out'."
        ],
        "next_command": "show access-lists 10",
        "fix_steps": [
            "configure terminal",
            "ip access-list standard 10",
            "no 10",
            "10 permit 192.168.20.0 0.0.0.255",
            "end"
        ],
        "severity": "High"
    },
    "CASE025": {
        "root_cause": "Extended ACL 102 permits HTTP (port 80) but lacks a permit rule for HTTPS (TCP port 443), causing secure web traffic to hit implicit deny.",
        "confidence": "High",
        "osi_layer": "Layer 4 (Transport)",
        "evidence": [
            "show access-lists 102 includes 'permit tcp ... eq www' but no entry for 'eq 443'.",
            "Implicit deny ip any any is active at the end of ACL 102."
        ],
        "next_command": "show access-lists 102",
        "fix_steps": [
            "configure terminal",
            "ip access-list extended 102",
            "15 permit tcp 192.168.30.0 0.0.0.255 any eq 443",
            "end"
        ],
        "severity": "Medium"
    },
    "CASE026": {
        "root_cause": "ACL 110 rule 10 uses wildcard mask 0.0.255.255 matching 192.168.0.0/16, which inadvertently blocks guest hosts in 192.168.50.0/24 from accessing their own gateway.",
        "confidence": "High",
        "osi_layer": "Layer 4 (Transport)",
        "evidence": [
            "show access-lists 110 shows '10 deny ip 192.168.50.0 0.0.0.255 192.168.0.0 0.0.255.255'.",
            "Applied inbound on Gi0/0.50 via 'ip access-group 110 in'."
        ],
        "next_command": "show access-lists 110",
        "fix_steps": [
            "configure terminal",
            "ip access-list extended 110",
            "no 10",
            "10 permit ip 192.168.50.0 0.0.0.255 host 192.168.50.1",
            "15 deny ip 192.168.50.0 0.0.0.255 192.168.0.0 0.0.255.255",
            "end"
        ],
        "severity": "High"
    },
    "CASE027": {
        "root_cause": "ACL 105 contains an overly permissive 'permit ip 192.168.40.0 0.0.0.255 any' rule on line 10 that precedes the deny rule on line 20.",
        "confidence": "High",
        "osi_layer": "Layer 4 (Transport)",
        "evidence": [
            "show access-lists 105 lists '10 permit ... any (match 312)' above '20 deny ... 192.168.99.0 0.0.0.255'."
        ],
        "next_command": "show access-lists 105",
        "fix_steps": [
            "configure terminal",
            "ip access-list extended 105",
            "no 10",
            "no 20",
            "10 deny ip 192.168.40.0 0.0.0.255 192.168.99.0 0.0.0.255",
            "20 permit ip 192.168.40.0 0.0.0.255 any",
            "end"
        ],
        "severity": "High"
    },
    "CASE028": {
        "root_cause": "Extended ACL 103 explicitly denies inbound ICMP echo-reply packets on line 40, blocking ping replies while allowing TCP web traffic.",
        "confidence": "High",
        "osi_layer": "Layer 4 (Transport)",
        "evidence": [
            "show access-lists 103 line 40 shows 'deny icmp any any echo-reply (match 55)'.",
            "show running-config shows 'ip access-group 103 in' on Gi0/1."
        ],
        "next_command": "show access-lists 103",
        "fix_steps": [
            "configure terminal",
            "ip access-list extended 103",
            "no 40",
            "40 permit icmp any any echo-reply",
            "end"
        ],
        "severity": "Medium"
    },
    "CASE029": {
        "root_cause": "Edge router WAN interface GigabitEthernet0/1 is missing the 'ip nat outside' configuration statement.",
        "confidence": "High",
        "osi_layer": "Layer 3 (Network)",
        "evidence": [
            "show running-config interface Gi0/1 lacks 'ip nat outside'.",
            "show ip nat translations displays '(No translations active)'."
        ],
        "next_command": "show ip nat statistics",
        "fix_steps": [
            "configure terminal",
            "interface GigabitEthernet0/1",
            "ip nat outside",
            "end",
            "show ip nat translations"
        ],
        "severity": "High"
    },
    "CASE030": {
        "root_cause": "Standard ACL 1 referenced by NAT overload only permits Engineering subnet 192.168.10.0/24 and omits Sales subnet 192.168.30.0/24.",
        "confidence": "High",
        "osi_layer": "Layer 3 (Network)",
        "evidence": [
            "show access-lists 1 shows only '10 permit 192.168.10.0, wildcard bits 0.0.0.255'.",
            "show ip nat statistics lists 348 translation misses from unpermitted inside interfaces."
        ],
        "next_command": "show access-lists 1",
        "fix_steps": [
            "configure terminal",
            "access-list 1 permit 192.168.30.0 0.0.0.255",
            "end",
            "show access-lists 1"
        ],
        "severity": "High"
    },
    "CASE031": {
        "root_cause": "Static NAT port-forwarding entry points to incorrect internal IP address 192.168.1.88 instead of web server IP 192.168.1.80.",
        "confidence": "High",
        "osi_layer": "Layer 3 (Network)",
        "evidence": [
            "show running-config has 'ip nat inside source static tcp 192.168.1.88 80 203.0.113.5 80'.",
            "show arp confirms legitimate web server MAC belongs to 192.168.1.80."
        ],
        "next_command": "show ip nat translations",
        "fix_steps": [
            "configure terminal",
            "no ip nat inside source static tcp 192.168.1.88 80 203.0.113.5 80",
            "ip nat inside source static tcp 192.168.1.80 80 203.0.113.5 80",
            "end",
            "show ip nat translations"
        ],
        "severity": "High"
    },
    "CASE032": {
        "root_cause": "NAT configuration is performing 1-to-1 dynamic NAT because the 'overload' keyword is missing from the 'ip nat inside source list 1' command.",
        "confidence": "High",
        "osi_layer": "Layer 3 (Network)",
        "evidence": [
            "show running-config shows 'ip nat inside source list 1 interface GigabitEthernet0/1' with no overload.",
            "show ip nat translations shows single 1-to-1 translation binding entire public IP 203.0.113.2."
        ],
        "next_command": "show ip nat statistics",
        "fix_steps": [
            "configure terminal",
            "no ip nat inside source list 1 interface GigabitEthernet0/1",
            "ip nat inside source list 1 interface GigabitEthernet0/1 overload",
            "end",
            "clear ip nat translation *"
        ],
        "severity": "High"
    },
    "CASE033": {
        "root_cause": "SSID name mismatch between Access Point configuration ('Corp_Wireless') and client laptop configuration ('Corp-Wireless').",
        "confidence": "High",
        "osi_layer": "Layer 2 (Data Link)",
        "evidence": [
            "AP1 show running-config shows 'dot11 ssid Corp_Wireless'.",
            "Laptop1 wireless status shows 'SSID Configured: Corp-Wireless' with status 'Not Associated'."
        ],
        "next_command": "show dot11 associations",
        "fix_steps": [
            "Update Laptop1 wireless profile SSID to match exact AP broadcast name 'Corp_Wireless'.",
            "Re-scan and connect to verify association status."
        ],
        "severity": "Medium"
    },
    "CASE034": {
        "root_cause": "WPA2 Pre-Shared Key (PSK) authentication passphrase mismatch causing four-way handshake failure.",
        "confidence": "High",
        "osi_layer": "Layer 2 (Data Link)",
        "evidence": [
            "AP1 syslog records '%DOT11-6-DISASSOC: Deauthenticating Station ... Reason: 4 (Inactivity/Key handshake failed)'.",
            "AP1 running-config shows 'wpa-psk ascii 7 CiscoSecret2026'."
        ],
        "next_command": "show dot11 associations",
        "fix_steps": [
            "Re-enter correct WPA2-PSK passphrase on the wireless client device.",
            "Verify successful client association in show dot11 associations."
        ],
        "severity": "Medium"
    },
    "CASE035": {
        "root_cause": "Guest isolation security failure: SSID 'Guest_WiFi' is mapped directly to internal corporate VLAN 10 rather than isolated VLAN 90, and lacks isolation ACLs.",
        "confidence": "High",
        "osi_layer": "Layer 2 (Data Link)",
        "evidence": [
            "AP1 show running-config shows 'dot11 ssid Guest_WiFi' configured with 'vlan 10'.",
            "AP1 show vlan brief indicates VLAN 10 is 'CORPORATE_INTERNAL'.",
            "Switch1 show access-lists confirms no ACLs exist to isolate guest traffic."
        ],
        "next_command": "show running-config | section dot11",
        "fix_steps": [
            "configure terminal",
            "dot11 ssid Guest_WiFi",
            "vlan 90",
            "exit",
            "Apply guest isolation ACL on the gateway switch to deny RFC1918 internal subnets.",
            "end"
        ],
        "severity": "Critical"
    }
}


REQUIRED_FIELDS = ["root_cause", "confidence", "osi_layer", "evidence", "next_command", "fix_steps", "severity"]


def validate_ai_response(response_dict: Any) -> Tuple[bool, str, Dict[str, Any]]:
    """
    Validate that the AI response contains all required fields and correct types.
    """
    if not isinstance(response_dict, dict):
        return False, "Response is not a valid JSON object.", {}

    missing = [f for f in REQUIRED_FIELDS if f not in response_dict]
    if missing:
        return False, f"Missing required JSON fields: {', '.join(missing)}", {}

    # Ensure evidence is a list of strings
    if isinstance(response_dict["evidence"], str):
        response_dict["evidence"] = [response_dict["evidence"]]
    elif not isinstance(response_dict["evidence"], list):
        response_dict["evidence"] = [str(response_dict["evidence"])]

    # Ensure fix_steps is a list of strings
    if isinstance(response_dict["fix_steps"], str):
        response_dict["fix_steps"] = [response_dict["fix_steps"]]
    elif not isinstance(response_dict["fix_steps"], list):
        response_dict["fix_steps"] = [str(response_dict["fix_steps"])]

    # Normalize severity and confidence
    conf = str(response_dict.get("confidence", "Medium")).strip().capitalize()
    if conf not in ["High", "Medium", "Low"]:
        conf = "Medium"
    response_dict["confidence"] = conf

    sev = str(response_dict.get("severity", "Medium")).strip().capitalize()
    if sev not in ["Low", "Medium", "High", "Critical"]:
        sev = "Medium"
    response_dict["severity"] = sev

    return True, "Valid structured diagnosis", response_dict


def generate_fallback_diagnosis(case_id: str, symptom: str = "", topology_note: str = "", show_output: str = "") -> Dict[str, Any]:
    """
    Generate deterministic, evidence-backed fallback diagnosis when API key is not present.
    """
    clean_id = case_id.strip().upper()
    if clean_id in FALLBACK_DIAGNOSES:
        res = dict(FALLBACK_DIAGNOSES[clean_id])
        res["diagnosis_source"] = "Demo/Fallback Mode (Predefined High-Fidelity Lab Knowledge Base)"
        return res

    # Dynamic heuristic fallback for custom inputs
    combined = f"{symptom}\n{topology_note}\n{show_output}".lower()
    evidence_lines = []
    for line in show_output.splitlines():
        line_s = line.strip()
        if line_s and not line_s.startswith("!") and len(line_s) > 10:
            if any(k in line_s.lower() for k in ["down", "deny", "mismatch", "vlan", "route", "gateway", "unassigned", "error", "fail"]):
                evidence_lines.append(f"Observed CLI state: '{line_s}'")
        if len(evidence_lines) >= 3:
            break

    if not evidence_lines:
        evidence_lines = ["Analyzed provided show commands and symptom patterns."]

    root_cause = "Potential network configuration mismatch or reachability issue identified in the provided CLI outputs."
    osi_layer = "Layer 3 (Network)"
    if "vlan" in combined or "trunk" in combined or "switchport" in combined:
        root_cause = "Layer 2 VLAN or trunking misconfiguration identified in the switch parameters."
        osi_layer = "Layer 2 (Data Link)"
    elif "acl" in combined or "access-list" in combined or "deny" in combined:
        root_cause = "Access Control List (ACL) rule dropping legitimate network traffic."
        osi_layer = "Layer 4 (Transport)"
    elif "dhcp" in combined or "dns" in combined:
        root_cause = "Application layer service (DHCP/DNS) misconfiguration or pool depletion."
        osi_layer = "Layer 7 (Application)"

    return {
        "root_cause": root_cause,
        "confidence": "Medium",
        "osi_layer": osi_layer,
        "evidence": evidence_lines,
        "next_command": "show ip route && show ip interface brief",
        "fix_steps": [
            "Review specific interface configuration via show running-config",
            "Verify end-to-end IP reachability and routing table consistency",
            "Obtain human engineer sign-off before applying any configuration changes"
        ],
        "severity": "Medium",
        "diagnosis_source": "Demo/Fallback Mode (Dynamic Heuristic Engine)"
    }


def run_ai_diagnosis(
    case_id: str,
    symptom: str,
    topology_note: str,
    show_output: str,
    issue_type: str = "",
    api_key: Optional[str] = None,
    model_name: str = "gpt-4o-mini",
    force_fallback: bool = False
) -> Dict[str, Any]:
    """
    Perform AI diagnosis using live OpenAI-compatible API or Fallback Mode.
    Always returns valid structured dictionary.
    """
    effective_api_key = api_key or os.getenv("OPENAI_API_KEY", "").strip()

    # If fallback is forced or API key is missing, return fallback response
    if force_fallback or not effective_api_key or effective_api_key == "your_openai_api_key_here":
        return generate_fallback_diagnosis(case_id, symptom, topology_note, show_output)

    try:
        from openai import OpenAI

        client = OpenAI(
            api_key=effective_api_key,
            base_url=os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
        )

        system_prompt = (
            "You are NetSage AI, an expert AI Network Diagnostics Assistant specialized in Cisco Packet Tracer.\n"
            "Analyze the network symptom, topology, and show-command output.\n"
            "RULES:\n"
            "1. Output valid JSON ONLY.\n"
            "2. Never claim changes have been applied.\n"
            "3. Reference exact evidence from the provided show commands.\n"
            "4. Required JSON keys: root_cause (str), confidence ('High'|'Medium'|'Low'), "
            "osi_layer (str), evidence (list of str), next_command (str), fix_steps (list of str), severity ('Low'|'Medium'|'High'|'Critical')."
        )

        user_content = (
            f"CASE ID: {case_id}\n"
            f"ISSUE TYPE: {issue_type}\n"
            f"SYMPTOM: {symptom}\n"
            f"TOPOLOGY NOTES: {topology_note}\n"
            f"SHOW COMMAND OUTPUT:\n{show_output}"
        )

        response = client.chat.completions.create(
            model=model_name or os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_content}
            ],
            response_format={"type": "json_object"},
            temperature=0.1
        )

        raw_text = response.choices[0].message.content or "{}"
        parsed_json = json.loads(raw_text)
        is_valid, msg, validated_dict = validate_ai_response(parsed_json)

        if is_valid:
            validated_dict["diagnosis_source"] = f"Live OpenAI Model ({model_name})"
            return validated_dict
        else:
            fallback = generate_fallback_diagnosis(case_id, symptom, topology_note, show_output)
            fallback["diagnosis_source"] = f"Fallback Mode (Live AI response invalid: {msg})"
            return fallback

    except Exception as e:
        fallback = generate_fallback_diagnosis(case_id, symptom, topology_note, show_output)
        fallback["diagnosis_source"] = f"Demo/Fallback Mode (API Error: {str(e)[:60]}...)"
        return fallback
