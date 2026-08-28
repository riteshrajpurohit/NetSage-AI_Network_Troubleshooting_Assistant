# Worked Example 2: Inter-VLAN Routing Failure (Layer 3)

### Case Input:
- **CASE ID**: CASE005
- **ISSUE TYPE**: VLAN / Routing
- **SYMPTOM**: PC gets IP but cannot reach server in VLAN 30; gateway ping works.
- **TOPOLOGY NOTES**: PC1 in VLAN 10 (192.168.10.10) can ping default gateway 192.168.10.1 but cannot reach Server in VLAN 30 (192.168.30.50). Router-on-a-stick topology on Router1 Gi0/0.
- **SHOW OUTPUT**:
```text
Router1# show ip interface brief
Interface              IP-Address      OK? Method Status                Protocol
GigabitEthernet0/0     unassigned      YES unset  up                    up
GigabitEthernet0/0.10  192.168.10.1    YES manual up                    up
GigabitEthernet0/0.30  192.168.30.1    YES manual down                  down

Router1# show ip route
Codes: C - connected, S - static, R - RIP
Gateway of last resort is not set
C    192.168.10.0/24 is directly connected, GigabitEthernet0/0.10

Router1# show running-config interface GigabitEthernet0/0.30
interface GigabitEthernet0/0.30
 encapsulation dot1Q 30
 ip address 192.168.30.1 255.255.255.0
 shutdown
```

---

### Expected AI JSON Response:
```json
{
  "root_cause": "Inter-VLAN routing failure at Layer 3: Router subinterface GigabitEthernet0/0.30 serving VLAN 30 is in shutdown state, dropping traffic between VLAN 10 and VLAN 30.",
  "confidence": "Medium",
  "osi_layer": "Layer 3 (Network)",
  "evidence": [
    "show ip interface brief shows GigabitEthernet0/0.30 status as 'down' and protocol 'down'.",
    "show running-config interface GigabitEthernet0/0.30 displays an explicit 'shutdown' command.",
    "show ip route is missing a connected route for 192.168.30.0/24."
  ],
  "next_command": "show ip route && show access-lists && show interfaces trunk",
  "fix_steps": [
    "Log into Router1: configure terminal",
    "Access the VLAN 30 subinterface: interface GigabitEthernet0/0.30",
    "Bring interface up: no shutdown",
    "Verify routing table: end && show ip route",
    "Test end-to-end ping from PC1 (192.168.10.10) to Server (192.168.30.50)"
  ],
  "severity": "High"
}
```
