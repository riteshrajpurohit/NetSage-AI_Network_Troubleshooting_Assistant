"""
Script to build data/cases.csv cleanly using python csv module
"""
import csv
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)
CASES_FILE = DATA_DIR / "cases.csv"

cases = [
    # 1. VLAN Cases
    {
        "case_id": "CASE001",
        "issue_type": "VLAN",
        "symptom": "PC in VLAN 30 cannot communicate with other devices in the same VLAN.",
        "topology_note": "PC1 (IP: 192.168.30.15/24) is connected to Switch1 port FastEthernet0/1 and should belong to VLAN 30.",
        "show_output": "Switch1# show vlan brief\n"
                       "VLAN Name                             Status    Ports\n"
                       "---- -------------------------------- --------- -------------------------------\n"
                       "1    default                          active    Fa0/2, Fa0/3, Fa0/4, Fa0/5\n"
                       "10   SALES                            active    Fa0/1, Fa0/6, Fa0/7\n"
                       "20   MARKETING                        active    Fa0/8, Fa0/9\n"
                       "30   ENGINEERING                      active    Fa0/10, Fa0/11\n\n"
                       "Switch1# show interfaces FastEthernet0/1 switchport\n"
                       "Name: Fa0/1\n"
                       "Switchport: Enabled\n"
                       "Administrative Mode: static access\n"
                       "Operational Mode: static access\n"
                       "Administrative Trunking Encapsulation: dot1q\n"
                       "Access Mode VLAN: 10 (SALES)",
        "expected_fault": "Switchport Fa0/1 is incorrectly assigned to VLAN 10 instead of VLAN 30.",
        "osi_layer": "Layer 2",
        "concept": "VLAN configuration",
        "severity": "High"
    },
    {
        "case_id": "CASE002",
        "issue_type": "VLAN",
        "symptom": "PC in VLAN 20 cannot ping its default gateway or other hosts.",
        "topology_note": "PC2 (192.168.20.5/24) is connected to Switch2 port Fa0/5 configured for VLAN 20.",
        "show_output": "Switch2# show vlan brief\n"
                       "VLAN Name                             Status    Ports\n"
                       "---- -------------------------------- --------- -------------------------------\n"
                       "1    default                          active    Fa0/1, Fa0/2, Fa0/3, Fa0/4\n"
                       "10   MANAGEMENT                       active    Fa0/6, Fa0/7\n"
                       "30   SERVERS                          active    Fa0/8, Fa0/9\n\n"
                       "Switch2# show interfaces FastEthernet0/5 switchport\n"
                       "Name: Fa0/5\n"
                       "Switchport: Enabled\n"
                       "Administrative Mode: static access\n"
                       "Access Mode VLAN: 20 (inactive)",
        "expected_fault": "VLAN 20 is not defined in the VLAN database on Switch2 (VLAN missing)",
        "osi_layer": "Layer 2",
        "concept": "VLAN database",
        "severity": "High"
    },
    {
        "case_id": "CASE003",
        "issue_type": "VLAN",
        "symptom": "Intermittent packet loss and VLAN leak warning messages between Switch1 and Switch2.",
        "topology_note": "Switch1 Fa0/24 connects to Switch2 Fa0/24 via 802.1Q trunk link.",
        "show_output": "Switch1# show interfaces trunk\n"
                       "Port        Mode             Encapsulation  Status        Native vlan\n"
                       "Fa0/24      on               802.1q         trunking      1\n\n"
                       "Switch1# show cdp neighbors detail\n"
                       "-------------------------\n"
                       "Device ID: Switch2\n"
                       "Interface: FastEthernet0/24,  Port ID (outgoing port): FastEthernet0/24\n"
                       "%CDP-4-NATIVE_VLAN_MISMATCH: Native VLAN mismatch detected on FastEthernet0/24 (1), with Switch2 FastEthernet0/24 (99).\n\n"
                       "Switch2# show interfaces trunk\n"
                       "Port        Mode             Encapsulation  Status        Native vlan\n"
                       "Fa0/24      on               802.1q         trunking      99",
        "expected_fault": "Native VLAN mismatch on trunk link between Switch1 (Native 1) and Switch2 (Native 99).",
        "osi_layer": "Layer 2",
        "concept": "Trunk native VLAN",
        "severity": "Medium"
    },
    {
        "case_id": "CASE004",
        "issue_type": "VLAN",
        "symptom": "PC in VLAN 30 cannot reach router gateway across trunk link.",
        "topology_note": "Switch1 Fa0/24 trunk connects to Router1 Gi0/0.",
        "show_output": "Switch1# show interfaces trunk\n"
                       "Port        Mode             Encapsulation  Status        Native vlan\n"
                       "Fa0/24      on               802.1q         trunking      1\n"
                       "Port        Vlans allowed on trunk\n"
                       "Fa0/24      10,20\n\n"
                       "Switch1# show running-config interface FastEthernet0/24\n"
                       "interface FastEthernet0/24\n"
                       " switchport mode trunk\n"
                       " switchport trunk allowed vlan 10,20",
        "expected_fault": "VLAN 30 is pruned/excluded from the allowed VLAN list on trunk port Fa0/24.",
        "osi_layer": "Layer 2",
        "concept": "Trunk allowed VLANs",
        "severity": "High"
    },
    {
        "case_id": "CASE005",
        "issue_type": "VLAN",
        "symptom": "PC gets IP but cannot reach server in VLAN 30; gateway ping works.",
        "topology_note": "PC1 in VLAN 10 (192.168.10.10) can ping default gateway 192.168.10.1 but cannot reach Server in VLAN 30 (192.168.30.50). Router-on-a-stick topology on Router1 Gi0/0.",
        "show_output": "Router1# show ip interface brief\n"
                       "Interface              IP-Address      OK? Method Status                Protocol\n"
                       "GigabitEthernet0/0     unassigned      YES unset  up                    up\n"
                       "GigabitEthernet0/0.10  192.168.10.1    YES manual up                    up\n"
                       "GigabitEthernet0/0.30  192.168.30.1    YES manual down                  down\n\n"
                       "Router1# show ip route\n"
                       "Codes: C - connected, S - static, R - RIP\n"
                       "Gateway of last resort is not set\n"
                       "C    192.168.10.0/24 is directly connected, GigabitEthernet0/0.10\n\n"
                       "Router1# show running-config interface GigabitEthernet0/0.30\n"
                       "interface GigabitEthernet0/0.30\n"
                       " encapsulation dot1Q 30\n"
                       " ip address 192.168.30.1 255.255.255.0\n"
                       " shutdown",
        "expected_fault": "Router subinterface Gi0/0.30 for VLAN 30 is in shutdown status causing inter-VLAN routing failure.",
        "osi_layer": "Layer 3",
        "concept": "Inter-VLAN routing",
        "severity": "High"
    },

    # 2. Default Gateway Cases
    {
        "case_id": "CASE006",
        "issue_type": "Default gateway",
        "symptom": "PC cannot reach internet or remote subnets; local LAN ping works.",
        "topology_note": "PC1 (IP: 192.168.1.50/24) is connected to Switch1 and gateway router Router1 Gi0/0.",
        "show_output": "PC1> ipconfig\n"
                       "FastEthernet0 Connection:\n"
                       "   IPv4 Address. . . . . . . . . . . : 192.168.1.50\n"
                       "   Subnet Mask . . . . . . . . . . . : 255.255.255.0\n"
                       "   Default Gateway . . . . . . . . . : 192.168.1.254\n\n"
                       "Router1# show ip interface brief\n"
                       "Interface              IP-Address      OK? Method Status                Protocol\n"
                       "GigabitEthernet0/0     192.168.1.1     YES manual up                    up\n"
                       "GigabitEthernet0/1     203.0.113.2     YES manual up                    up",
        "expected_fault": "Default gateway on PC1 is set to 192.168.1.254 instead of Router1 interface IP 192.168.1.1.",
        "osi_layer": "Layer 3",
        "concept": "Default gateway configuration",
        "severity": "High"
    },
    {
        "case_id": "CASE007",
        "issue_type": "Default gateway",
        "symptom": "PC1 cannot access server in branch office; gateway is unreachable.",
        "topology_note": "PC1 IP is 192.168.10.50/24. Core router is 192.168.10.1/24.",
        "show_output": "PC1> ipconfig\n"
                       "FastEthernet0 Connection:\n"
                       "   IPv4 Address. . . . . . . . . . . : 192.168.10.50\n"
                       "   Subnet Mask . . . . . . . . . . . : 255.255.255.0\n"
                       "   Default Gateway . . . . . . . . . : 192.168.20.1\n\n"
                       "Router1# show ip interface brief\n"
                       "Interface              IP-Address      OK? Method Status                Protocol\n"
                       "GigabitEthernet0/0.10  192.168.10.1    YES manual up                    up\n"
                       "GigabitEthernet0/0.20  192.168.20.1    YES manual up                    up",
        "expected_fault": "Default gateway 192.168.20.1 is configured in a different subnet than PC1 (192.168.10.50/24).",
        "osi_layer": "Layer 3",
        "concept": "Default gateway subnet mismatch",
        "severity": "High"
    },
    {
        "case_id": "CASE008",
        "issue_type": "Default gateway",
        "symptom": "All PCs in Sales VLAN 10 lose default gateway connectivity.",
        "topology_note": "Sales PCs connect to Switch1 which connects to Router1 Gi0/0.",
        "show_output": "Router1# show ip interface brief\n"
                       "Interface              IP-Address      OK? Method Status                Protocol\n"
                       "GigabitEthernet0/0     192.168.10.1    YES manual administratively down down\n"
                       "GigabitEthernet0/1     10.0.0.1        YES manual up                    up\n\n"
                       "Router1# show running-config interface GigabitEthernet0/0\n"
                       "interface GigabitEthernet0/0\n"
                       " ip address 192.168.10.1 255.255.255.0\n"
                       " shutdown",
        "expected_fault": "Router default gateway interface GigabitEthernet0/0 is administratively down.",
        "osi_layer": "Layer 1",
        "concept": "Interface shutdown",
        "severity": "Critical"
    },
    {
        "case_id": "CASE009",
        "issue_type": "Default gateway",
        "symptom": "PC in Engineering subnet cannot ping default gateway.",
        "topology_note": "Engineering subnet 172.16.10.0/24 connects to Router1 Gi0/1.",
        "show_output": "Router1# show ip interface brief\n"
                       "Interface              IP-Address      OK? Method Status                Protocol\n"
                       "GigabitEthernet0/0     192.168.1.1     YES manual up                    up\n"
                       "GigabitEthernet0/1     unassigned      YES manual up                    up\n\n"
                       "Router1# show running-config interface GigabitEthernet0/1\n"
                       "interface GigabitEthernet0/1\n"
                       " no ip address\n"
                       " duplex auto\n"
                       " speed auto",
        "expected_fault": "Router interface Gi0/1 has no IP address assigned to act as the default gateway.",
        "osi_layer": "Layer 3",
        "concept": "Missing gateway IP address",
        "severity": "High"
    },

    # 3. DHCP Cases
    {
        "case_id": "CASE010",
        "issue_type": "DHCP",
        "symptom": "New workstation receives APIPA address (169.254.x.x) and cannot access network.",
        "topology_note": "Client PC connected to Switch1 in VLAN 10 requesting DHCP lease from Router1.",
        "show_output": "Router1# show ip dhcp pool SALES_POOL\n"
                       "Pool SALES_POOL :\n"
                       " Utilization mark (high/low)    : 100 / 0\n"
                       " Subnet size (total/usable)     : 10 / 6\n"
                       " Leased addresses               : 6\n"
                       " Pending addresses              : 0\n"
                       " Excluded addresses             : 4\n"
                       " Free addresses                 : 0\n\n"
                       "Router1# show ip dhcp binding\n"
                       "IP address       Client-ID/Hardware address     Lease expiration        Type\n"
                       "192.168.10.5     0100.5079.6668.01              Aug 17 2026 12:00 PM    Automatic\n"
                       "192.168.10.6     0100.5079.6668.02              Aug 17 2026 12:00 PM    Automatic\n"
                       "192.168.10.7     0100.5079.6668.03              Aug 17 2026 12:00 PM    Automatic\n"
                       "192.168.10.8     0100.5079.6668.04              Aug 17 2026 12:00 PM    Automatic\n"
                       "192.168.10.9     0100.5079.6668.05              Aug 17 2026 12:00 PM    Automatic\n"
                       "192.168.10.10    0100.5079.6668.06              Aug 17 2026 12:00 PM    Automatic",
        "expected_fault": "DHCP pool SALES_POOL is exhausted with 0 free IP addresses remaining.",
        "osi_layer": "Layer 7",
        "concept": "DHCP pool exhaustion",
        "severity": "High"
    },
    {
        "case_id": "CASE011",
        "issue_type": "DHCP",
        "symptom": "IP conflict alert on static network printer (192.168.1.10).",
        "topology_note": "Network printer configured with static IP 192.168.1.10. Router1 runs DHCP pool LAN_POOL.",
        "show_output": "Router1# show running-config | section dhcp\n"
                       "ip dhcp pool LAN_POOL\n"
                       " network 192.168.1.0 255.255.255.0\n"
                       " default-router 192.168.1.1\n"
                       " dns-server 192.168.1.53\n\n"
                       "Router1# show ip dhcp binding\n"
                       "IP address       Client-ID/Hardware address     Lease expiration        Type\n"
                       "192.168.1.10     0100.045a.12ab.34              Aug 17 2026 10:00 AM    Automatic",
        "expected_fault": "Router DHCP pool lacks ip dhcp excluded-address 192.168.1.1 192.168.1.15 causing duplicate IP assignment.",
        "osi_layer": "Layer 3",
        "concept": "DHCP excluded address",
        "severity": "High"
    },
    {
        "case_id": "CASE012",
        "issue_type": "DHCP",
        "symptom": "Workstations on VLAN 20 fail to get IP address from centralized DHCP server.",
        "topology_note": "VLAN 20 hosts connect through Router1 Gi0/0.20 to central DHCP server at 192.168.10.100.",
        "show_output": "Router1# show running-config interface GigabitEthernet0/0.20\n"
                       "interface GigabitEthernet0/0.20\n"
                       " encapsulation dot1Q 20\n"
                       " ip address 192.168.20.1 255.255.255.0\n\n"
                       "Router1# show ip interface GigabitEthernet0/0.20\n"
                       "GigabitEthernet0/0.20 is up, line protocol is up\n"
                       "  Internet address is 192.168.20.1/24\n"
                       "  Broadcast address is 255.255.255.255\n"
                       "  Address determined by setup command\n"
                       "  Helper address is not set",
        "expected_fault": "Router subinterface Gi0/0.20 is missing ip helper-address 192.168.10.100 for DHCP relay.",
        "osi_layer": "Layer 7",
        "concept": "DHCP relay helper address",
        "severity": "High"
    },
    {
        "case_id": "CASE013",
        "issue_type": "DHCP",
        "symptom": "No PC on the entire campus LAN obtains an IP address.",
        "topology_note": "Router1 acts as DHCP server for subnets 192.168.1.0/24 and 192.168.2.0/24.",
        "show_output": "Router1# show running-config | include dhcp\n"
                       "no service dhcp\n"
                       "ip dhcp pool POOL1\n"
                       " network 192.168.1.0 255.255.255.0\n"
                       " default-router 192.168.1.1\n\n"
                       "Router1# show ip dhcp binding\n"
                       "Total DHCP bindings: 0",
        "expected_fault": "DHCP service is globally disabled on the router with no service dhcp.",
        "osi_layer": "Layer 7",
        "concept": "DHCP service status",
        "severity": "Critical"
    },
    {
        "case_id": "CASE014",
        "issue_type": "DHCP",
        "symptom": "Workstations obtain IP and DNS, but cannot route out of the local subnet.",
        "topology_note": "DHCP clients on 192.168.10.0/24 subnet. Router1 gateway IP is 192.168.10.1.",
        "show_output": "Router1# show running-config | section dhcp\n"
                       "ip dhcp pool VLAN10_POOL\n"
                       " network 192.168.10.0 255.255.255.0\n"
                       " default-router 192.168.10.254\n"
                       " dns-server 8.8.8.8\n\n"
                       "Router1# show ip interface brief\n"
                       "Interface              IP-Address      OK? Method Status                Protocol\n"
                       "GigabitEthernet0/0     192.168.10.1    YES manual up                    up",
        "expected_fault": "DHCP pool configuration specifies incorrect default-router 192.168.10.254 instead of 192.168.10.1.",
        "osi_layer": "Layer 7",
        "concept": "DHCP default router option",
        "severity": "High"
    },

    # 4. DNS Cases
    {
        "case_id": "CASE015",
        "issue_type": "DNS",
        "symptom": "PC can ping external web server by IP (8.8.8.8) but cannot resolve www.cisco.com.",
        "topology_note": "PC1 is configured with manual IP settings. Local DNS server is 192.168.1.53.",
        "show_output": "PC1> ipconfig\n"
                       "FastEthernet0 Connection:\n"
                       "   IPv4 Address. . . . . . . . . . . : 192.168.1.50\n"
                       "   Subnet Mask . . . . . . . . . . . : 255.255.255.0\n"
                       "   Default Gateway . . . . . . . . . : 192.168.1.1\n"
                       "   DNS Server. . . . . . . . . . . . : 192.168.1.250\n\n"
                       "PC1> ping 192.168.1.250\n"
                       "Pinging 192.168.1.250 with 32 bytes of data:\n"
                       "Request timed out.\n"
                       "Request timed out.",
        "expected_fault": "Client PC has wrong non-existent DNS server IP 192.168.1.250 configured instead of 192.168.1.53.",
        "osi_layer": "Layer 7",
        "concept": "DNS server IP configuration",
        "severity": "Medium"
    },
    {
        "case_id": "CASE016",
        "issue_type": "DNS",
        "symptom": "Workstations cannot access internal portal by hostname (http://intranet.corp.local).",
        "topology_note": "Internal DNS Server at 192.168.10.5 hosts corp.local zone. Web server is 192.168.10.20.",
        "show_output": "DNS-Server# show dns-records\n"
                       "Zone: corp.local\n"
                       "Name                 Type   TTL    Data\n"
                       "router.corp.local    A      86400  192.168.10.1\n"
                       "mail.corp.local      A      86400  192.168.10.15\n"
                       "files.corp.local     A      86400  192.168.10.18\n\n"
                       "PC1> nslookup intranet.corp.local\n"
                       "Server: 192.168.10.5\n"
                       "*** DNS-Server can't find intranet.corp.local: Non-existent domain",
        "expected_fault": "DNS Server corp.local zone is missing the A record for intranet.corp.local.",
        "osi_layer": "Layer 7",
        "concept": "DNS zone resource record",
        "severity": "Medium"
    },
    {
        "case_id": "CASE017",
        "issue_type": "DNS",
        "symptom": "Branch office users cannot resolve external domain names.",
        "topology_note": "Branch router R1 connects to ISP gateway 203.0.113.1.",
        "show_output": "R1# show access-lists 101\n"
                       "Extended IP access list 101\n"
                       "    10 permit tcp 192.168.1.0 0.0.0.255 any eq www\n"
                       "    20 permit tcp 192.168.1.0 0.0.0.255 any eq 443\n"
                       "    30 deny udp 192.168.1.0 0.0.0.255 any eq domain (matches: 142)\n"
                       "    40 permit ip any any\n\n"
                       "R1# show running-config interface GigabitEthernet0/1\n"
                       "interface GigabitEthernet0/1\n"
                       " description WAN to ISP\n"
                       " ip address 203.0.113.2 255.255.255.252\n"
                       " ip access-group 101 out",
        "expected_fault": "Extended ACL 101 line 30 explicitly denies DNS UDP port 53 traffic outbound to ISP.",
        "osi_layer": "Layer 4",
        "concept": "ACL blocking DNS",
        "severity": "High"
    },
    {
        "case_id": "CASE018",
        "issue_type": "DNS",
        "symptom": "Cisco router fails to resolve domain names when executing ping or traceroute commands.",
        "topology_note": "Router1 connected to internet with DNS server 8.8.8.8 configured.",
        "show_output": "Router1# ping www.cisco.com\n"
                       "Translating \"www.cisco.com\"...domain server (8.8.8.8)\n"
                       "% Unrecognized host or address, or protocol not running.\n\n"
                       "Router1# show running-config | include domain\n"
                       "no ip domain-lookup\n"
                       "ip name-server 8.8.8.8",
        "expected_fault": "DNS domain lookup is disabled on the router via no ip domain-lookup.",
        "osi_layer": "Layer 7",
        "concept": "Router DNS domain lookup",
        "severity": "Low"
    },

    # 5. Routing Cases
    {
        "case_id": "CASE019",
        "issue_type": "Routing",
        "symptom": "PC in Subnet A (10.1.1.0/24) cannot ping Server in Subnet B (10.1.2.0/24).",
        "topology_note": "R1 connects to Subnet A, R2 connects to Subnet B. Inter-router link is 192.168.12.0/30.",
        "show_output": "R1# show ip route\n"
                       "Codes: C - connected, S - static, R - RIP, O - OSPF\n"
                       "Gateway of last resort is not set\n\n"
                       "     10.0.0.0/24 is subnetted, 1 subnets\n"
                       "C       10.1.1.0 is directly connected, GigabitEthernet0/0\n"
                       "     192.168.12.0/30 is subnetted, 1 subnets\n"
                       "C       192.168.12.0 is directly connected, GigabitEthernet0/1\n\n"
                       "R1# ping 10.1.2.1\n"
                       "Type escape sequence to abort.\n"
                       "Sending 5, 100-byte ICMP Echos to 10.1.2.1, timeout is 2 seconds:\n"
                       ".....\n"
                       "Success rate is 0 percent (0/5)",
        "expected_fault": "Router R1 is missing a route to destination subnet 10.1.2.0/24 in its routing table.",
        "osi_layer": "Layer 3",
        "concept": "Missing static or dynamic route",
        "severity": "High"
    },
    {
        "case_id": "CASE020",
        "issue_type": "Routing",
        "symptom": "Branch router cannot reach headquarters server 172.16.50.10.",
        "topology_note": "Branch R1 links to HQ R2 over 192.168.12.0/30 (R1 is .1, R2 is .2).",
        "show_output": "R1# show ip route static\n"
                       "S    172.16.50.0/24 [1/0] via 192.168.12.3\n\n"
                       "R1# show ip interface brief\n"
                       "Interface              IP-Address      OK? Method Status                Protocol\n"
                       "GigabitEthernet0/0     10.10.1.1       YES manual up                    up\n"
                       "GigabitEthernet0/1     192.168.12.1    YES manual up                    up\n\n"
                       "R1# show arp\n"
                       "Protocol  Address          Age (min)  Hardware Addr   Type   Interface\n"
                       "Internet  192.168.12.2            0   0001.9654.3201  ARPA   GigabitEthernet0/1",
        "expected_fault": "Static route on R1 points to incorrect next-hop IP 192.168.12.3 instead of 192.168.12.2.",
        "osi_layer": "Layer 3",
        "concept": "Incorrect next-hop static route",
        "severity": "High"
    },
    {
        "case_id": "CASE021",
        "issue_type": "Routing",
        "symptom": "OSPF neighbor adjacency stuck in INIT/DOWN state between R1 and R2.",
        "topology_note": "R1 and R2 connected over 10.0.0.0/30 link on GigabitEthernet0/0.",
        "show_output": "R1# show ip ospf neighbor\n"
                       "Neighbor ID     Pri   State           Dead Time   Address         Interface\n"
                       "(none)\n\n"
                       "R1# show running-config | section router ospf\n"
                       "router ospf 1\n"
                       " network 10.0.0.0 0.0.0.3 area 0\n"
                       " network 192.168.1.0 0.0.0.255 area 0\n\n"
                       "R2# show running-config | section router ospf\n"
                       "router ospf 1\n"
                       " network 10.0.0.0 0.0.0.3 area 1\n"
                       " network 192.168.2.0 0.0.0.255 area 1\n\n"
                       "R1# show ip ospf interface GigabitEthernet0/0\n"
                       "GigabitEthernet0/0 is up, line protocol is up\n"
                       "  Internet Address 10.0.0.1/30, Area 0",
        "expected_fault": "OSPF Area ID mismatch on connecting link 10.0.0.0/30 (R1 in Area 0, R2 in Area 1).",
        "osi_layer": "Layer 3",
        "concept": "OSPF Area mismatch",
        "severity": "High"
    },
    {
        "case_id": "CASE022",
        "issue_type": "Routing",
        "symptom": "OSPF neighbor adjacency does not form between Core Router and Distribution Switch.",
        "topology_note": "Core Router R1 Gi0/1 connects to Dist-SW1.",
        "show_output": "R1# show ip ospf neighbor\n\n"
                       "R1# show running-config | section router ospf\n"
                       "router ospf 1\n"
                       " router-id 1.1.1.1\n"
                       " passive-interface GigabitEthernet0/1\n"
                       " network 10.1.1.0 0.0.0.3 area 0\n"
                       " network 172.16.0.0 0.0.255.255 area 0\n\n"
                       "R1# show ip ospf interface GigabitEthernet0/1\n"
                       "GigabitEthernet0/1 is up, line protocol is up\n"
                       "  Internet Address 10.1.1.1/30, Area 0\n"
                       "  No OSPF hellos sent/received (passive interface)",
        "expected_fault": "Interface GigabitEthernet0/1 is configured as passive-interface suppressing OSPF hello packets.",
        "osi_layer": "Layer 3",
        "concept": "OSPF passive interface",
        "severity": "High"
    },
    {
        "case_id": "CASE023",
        "issue_type": "Routing",
        "symptom": "Duplicate IP address on point-to-point link causes route flapping and packet drops.",
        "topology_note": "R1 and R2 connected over point-to-point link on Gi0/1.",
        "show_output": "R1# show ip interface brief\n"
                       "Interface              IP-Address      OK? Method Status                Protocol\n"
                       "GigabitEthernet0/1     10.0.0.1        YES manual up                    up\n\n"
                       "R2# show ip interface brief\n"
                       "Interface              IP-Address      OK? Method Status                Protocol\n"
                       "GigabitEthernet0/1     10.0.0.1        YES manual up                    up\n\n"
                       "R1# show log\n"
                       "%IP-4-DUPADDR: Duplicate address 10.0.0.1 on GigabitEthernet0/1, sourced by 0001.6321.11aa",
        "expected_fault": "Duplicate IP address 10.0.0.1 configured on both R1 and R2 interfaces on the same link.",
        "osi_layer": "Layer 3",
        "concept": "Duplicate IP address",
        "severity": "Critical"
    },

    # 6. ACL Cases
    {
        "case_id": "CASE024",
        "issue_type": "ACL",
        "symptom": "Marketing PC (192.168.20.15) cannot access File Server (192.168.10.5).",
        "topology_note": "Marketing PC in VLAN 20, File Server in VLAN 10. Router1 provides inter-VLAN routing.",
        "show_output": "Router1# show access-lists 10\n"
                       "Standard IP access list 10\n"
                       "    10 deny   192.168.20.0, wildcard bits 0.0.0.255 (match 82)\n"
                       "    20 permit any (match 14)\n\n"
                       "Router1# show running-config interface GigabitEthernet0/0.10\n"
                       "interface GigabitEthernet0/0.10\n"
                       " encapsulation dot1Q 10\n"
                       " ip address 192.168.10.1 255.255.255.0\n"
                       " ip access-group 10 out",
        "expected_fault": "Standard ACL 10 line 10 explicitly denies subnet 192.168.20.0/24 from reaching VLAN 10.",
        "osi_layer": "Layer 3",
        "concept": "Standard ACL traffic denial",
        "severity": "High"
    },
    {
        "case_id": "CASE025",
        "issue_type": "ACL",
        "symptom": "Finance staff cannot browse external HTTPS secure websites (port 443).",
        "topology_note": "Finance PC (192.168.30.50) can browse HTTP port 80 websites but HTTPS fails.",
        "show_output": "Router1# show access-lists 102\n"
                       "Extended IP access list 102\n"
                       "    10 permit tcp 192.168.30.0 0.0.0.255 any eq www\n"
                       "    20 permit udp 192.168.30.0 0.0.0.255 any eq domain\n"
                       "    30 permit icmp 192.168.30.0 0.0.0.255 any\n"
                       "    (implicit deny ip any any)\n\n"
                       "Router1# show running-config interface GigabitEthernet0/1\n"
                       "interface GigabitEthernet0/1\n"
                       " ip access-group 102 out",
        "expected_fault": "Extended ACL 102 lacks a permit rule for HTTPS (TCP port 443), falling into implicit deny.",
        "osi_layer": "Layer 4",
        "concept": "ACL missing HTTPS permit rule",
        "severity": "Medium"
    },
    {
        "case_id": "CASE026",
        "issue_type": "ACL",
        "symptom": "Guest VLAN 50 cannot access internet or any external service.",
        "topology_note": "Guest users in VLAN 50 (192.168.50.0/24). Router1 Gi0/0.50 is the gateway.",
        "show_output": "Router1# show access-lists 110\n"
                       "Extended IP access list 110\n"
                       "    10 deny ip 192.168.50.0 0.0.0.255 192.168.0.0 0.0.255.255\n"
                       "    20 permit ip 192.168.50.0 0.0.0.255 any\n\n"
                       "Router1# show running-config interface GigabitEthernet0/0.50\n"
                       "interface GigabitEthernet0/0.50\n"
                       " encapsulation dot1Q 50\n"
                       " ip address 192.168.50.1 255.255.255.0\n"
                       " ip access-group 110 in",
        "expected_fault": "ACL 110 rule 10 wildcard mask 0.0.255.255 matches and denies 192.168.50.0/24 traffic to itself/gateway.",
        "osi_layer": "Layer 4",
        "concept": "ACL wildcard mask logic error",
        "severity": "High"
    },
    {
        "case_id": "CASE027",
        "issue_type": "ACL",
        "symptom": "Contractors in VLAN 40 are able to access restricted HR Server (192.168.99.10).",
        "topology_note": "Contractor VLAN 40 (192.168.40.0/24) should be blocked from HR VLAN 99.",
        "show_output": "Router1# show access-lists 105\n"
                       "Extended IP access list 105\n"
                       "    10 permit ip 192.168.40.0 0.0.0.255 any (match 312)\n"
                       "    20 deny ip 192.168.40.0 0.0.0.255 192.168.99.0 0.0.0.255\n\n"
                       "Router1# show running-config interface GigabitEthernet0/0.40\n"
                       "interface GigabitEthernet0/0.40\n"
                       " ip access-group 105 in",
        "expected_fault": "ACL 105 contains an overly broad permit rule on line 10 before the deny rule on line 20.",
        "osi_layer": "Layer 4",
        "concept": "ACL rule order misconfiguration",
        "severity": "High"
    },
    {
        "case_id": "CASE028",
        "issue_type": "ACL",
        "symptom": "Users report ping fails to external hosts, but HTTP web browsing works normally.",
        "topology_note": "LAN PC 192.168.1.10 testing connectivity to internet 8.8.8.8.",
        "show_output": "Router1# show access-lists 103\n"
                       "Extended IP access list 103\n"
                       "    10 permit tcp any any established\n"
                       "    20 permit tcp 192.168.1.0 0.0.0.255 any eq www\n"
                       "    30 permit tcp 192.168.1.0 0.0.0.255 any eq 443\n"
                       "    40 deny icmp any any echo-reply (match 55)\n"
                       "    50 permit udp any any eq domain\n\n"
                       "Router1# show running-config interface GigabitEthernet0/1\n"
                       "interface GigabitEthernet0/1\n"
                       " ip access-group 103 in",
        "expected_fault": "Extended ACL 103 explicitly denies inbound ICMP echo-reply packets blocking ping responses.",
        "osi_layer": "Layer 4",
        "concept": "ACL blocking ICMP reply",
        "severity": "Medium"
    },

    # 7. NAT Cases
    {
        "case_id": "CASE029",
        "issue_type": "NAT",
        "symptom": "Internal workstations (192.168.1.0/24) cannot browse the public internet.",
        "topology_note": "Edge router R1 connects LAN on Gi0/0 and ISP on Gi0/1.",
        "show_output": "R1# show running-config interface GigabitEthernet0/0\n"
                       "interface GigabitEthernet0/0\n"
                       " ip address 192.168.1.1 255.255.255.0\n"
                       " ip nat inside\n\n"
                       "R1# show running-config interface GigabitEthernet0/1\n"
                       "interface GigabitEthernet0/1\n"
                       " ip address 203.0.113.2 255.255.255.252\n\n"
                       "R1# show running-config | include ip nat\n"
                       "ip nat inside source list 1 interface GigabitEthernet0/1 overload\n\n"
                       "R1# show ip nat translations\n"
                       "(No translations active)",
        "expected_fault": "Edge router WAN interface GigabitEthernet0/1 is missing the ip nat outside command.",
        "osi_layer": "Layer 3",
        "concept": "Missing NAT outside interface",
        "severity": "High"
    },
    {
        "case_id": "CASE030",
        "issue_type": "NAT",
        "symptom": "Sales subnet (192.168.30.0/24) cannot connect to internet while Engineering can.",
        "topology_note": "Engineering is 192.168.10.0/24; Sales is 192.168.30.0/24.",
        "show_output": "R1# show access-lists 1\n"
                       "Standard IP access list 1\n"
                       "    10 permit 192.168.10.0, wildcard bits 0.0.0.255 (match 1042)\n"
                       "    (implicit deny any)\n\n"
                       "R1# show running-config | include ip nat\n"
                       "ip nat inside source list 1 interface GigabitEthernet0/1 overload\n\n"
                       "R1# show ip nat statistics\n"
                       "Total active translations: 14 (0 static, 14 dynamic; 14 extended)\n"
                       "Outside interfaces: GigabitEthernet0/1\n"
                       "Inside interfaces: GigabitEthernet0/0.10, GigabitEthernet0/0.30\n"
                       "Hits: 1042  Misses: 348",
        "expected_fault": "Standard ACL 1 referenced by NAT overload does not permit Sales subnet 192.168.30.0/24.",
        "osi_layer": "Layer 3",
        "concept": "NAT ACL source subnet mismatch",
        "severity": "High"
    },
    {
        "case_id": "CASE031",
        "issue_type": "NAT",
        "symptom": "External clients cannot reach internal web server (192.168.1.80) via public IP.",
        "topology_note": "Internal web server IP is 192.168.1.80. Public IP is 203.0.113.5.",
        "show_output": "R1# show running-config | include ip nat inside source static\n"
                       "ip nat inside source static tcp 192.168.1.88 80 203.0.113.5 80\n\n"
                       "R1# show ip nat translations\n"
                       "Pro Inside global      Inside local       Outside local      Outside global\n"
                       "tcp 203.0.113.5:80     192.168.1.88:80    ---                ---\n\n"
                       "R1# show arp\n"
                       "Protocol  Address          Age (min)  Hardware Addr   Type   Interface\n"
                       "Internet  192.168.1.80            5   0050.0f12.3456  ARPA   GigabitEthernet0/0",
        "expected_fault": "Static NAT port-forwarding entry points to incorrect internal IP 192.168.1.88 instead of 192.168.1.80.",
        "osi_layer": "Layer 3",
        "concept": "Static NAT internal IP typo",
        "severity": "High"
    },
    {
        "case_id": "CASE032",
        "issue_type": "NAT",
        "symptom": "Only the first user can access external internet; all subsequent users fail.",
        "topology_note": "Office LAN 192.168.1.0/24 with single public IP on Gi0/1.",
        "show_output": "R1# show running-config | include ip nat\n"
                       "ip nat inside source list 1 interface GigabitEthernet0/1\n\n"
                       "R1# show ip nat translations\n"
                       "Pro Inside global      Inside local       Outside local      Outside global\n"
                       "--- 203.0.113.2        192.168.1.25       ---                ---\n\n"
                       "R1# show access-lists 1\n"
                       "Standard IP access list 1\n"
                       "    10 permit 192.168.1.0, wildcard bits 0.0.0.255",
        "expected_fault": "NAT configuration uses dynamic 1-to-1 NAT instead of PAT because overload keyword is missing.",
        "osi_layer": "Layer 3",
        "concept": "NAT missing overload (PAT)",
        "severity": "High"
    },

    # 8. Wireless Cases
    {
        "case_id": "CASE033",
        "issue_type": "Wireless",
        "symptom": "Laptops in Conference Room cannot detect or connect to office Wi-Fi.",
        "topology_note": "Access Point AP1 broadcasts corporate WLAN. Client laptops search for SSID.",
        "show_output": "AP1# show dot11 associations\n"
                       "Total stations: 0\n\n"
                       "AP1# show running-config | section dot11\n"
                       "dot11 ssid Corp_Wireless\n"
                       "   vlan 10\n"
                       "   authentication open\n"
                       "   guest-mode\n\n"
                       "Laptop1# show wireless status\n"
                       "SSID Configured: Corp-Wireless\n"
                       "Association Status: Not Associated (SSID not found)",
        "expected_fault": "SSID name mismatch between AP (Corp_Wireless) and client configuration (Corp-Wireless).",
        "osi_layer": "Layer 2",
        "concept": "Wireless SSID mismatch",
        "severity": "Medium"
    },
    {
        "case_id": "CASE034",
        "issue_type": "Wireless",
        "symptom": "Smartphone clients fail WPA2 association on AP1.",
        "topology_note": "AP1 running WPA2-PSK on SSID OfficeNet.",
        "show_output": "AP1# show log\n"
                       "%DOT11-4-TKIP_MIC_FAILURE: TKIP MIC failure detected on FastEthernet0\n"
                       "%DOT11-6-DISASSOC: Interface Dot11Radio0, Deauthenticating Station 0024.d712.99bc Reason: 4 (Inactivity/Key handshake failed)\n\n"
                       "AP1# show running-config | section dot11\n"
                       "dot11 ssid OfficeNet\n"
                       "   vlan 20\n"
                       "   authentication open\n"
                       "   authentication key-management wpa2\n"
                       "   wpa-psk ascii 7 CiscoSecret2026",
        "expected_fault": "WPA2 Pre-Shared Key (PSK) passphrase mismatch between AP and wireless client.",
        "osi_layer": "Layer 2",
        "concept": "Wireless authentication failure",
        "severity": "Medium"
    },
    {
        "case_id": "CASE035",
        "issue_type": "Wireless",
        "symptom": "Guest Wi-Fi can reach internal server (192.168.10.50).",
        "topology_note": "Guest WLAN users connect via AP1. Accounting server is at 192.168.10.50 (VLAN 10).",
        "show_output": "AP1# show running-config | section dot11\n"
                       "dot11 ssid Guest_WiFi\n"
                       "   vlan 10\n"
                       "   authentication open\n"
                       "   guest-mode\n\n"
                       "AP1# show vlan brief\n"
                       "VLAN Name                             Status    Ports\n"
                       "---- -------------------------------- --------- -------------------------------\n"
                       "10   CORPORATE_INTERNAL               active    Fa0/1, Dot11Radio0\n"
                       "90   GUEST_ISOLATED                   active    Fa0/2\n\n"
                       "Switch1# show access-lists\n"
                       "(No ACLs configured for guest isolation)",
        "expected_fault": "Guest WLAN is mapped to internal corporate VLAN 10 instead of isolated VLAN 90 without ACL isolation.",
        "osi_layer": "Layer 2",
        "concept": "Wireless guest isolation failure",
        "severity": "Critical"
    }
]

fieldnames = [
    "case_id", "issue_type", "symptom", "topology_note",
    "show_output", "expected_fault", "osi_layer", "concept", "severity"
]

with open(CASES_FILE, mode="w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=fieldnames, quoting=csv.QUOTE_ALL)
    writer.writeheader()
    for row in cases:
        writer.writerow(row)

print(f"Successfully wrote {len(cases)} cases to {CASES_FILE}")
