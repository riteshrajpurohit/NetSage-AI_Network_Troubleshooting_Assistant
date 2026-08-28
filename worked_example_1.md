# Worked Example 1: Wrong VLAN Assignment (Layer 2)

### Case Input:
- **CASE ID**: CASE001
- **ISSUE TYPE**: VLAN
- **SYMPTOM**: PC in VLAN 30 cannot communicate with other devices in the same VLAN.
- **TOPOLOGY NOTES**: PC1 (IP: 192.168.30.15/24) is connected to Switch1 port FastEthernet0/1 and should belong to VLAN 30.
- **SHOW OUTPUT**:
```text
Switch1# show vlan brief
VLAN Name                             Status    Ports
---- -------------------------------- --------- -------------------------------
1    default                          active    Fa0/2, Fa0/3, Fa0/4, Fa0/5
10   SALES                            active    Fa0/1, Fa0/6, Fa0/7
20   MARKETING                        active    Fa0/8, Fa0/9
30   ENGINEERING                      active    Fa0/10, Fa0/11

Switch1# show interfaces FastEthernet0/1 switchport
Name: Fa0/1
Switchport: Enabled
Administrative Mode: static access
Operational Mode: static access
Administrative Trunking Encapsulation: dot1q
Access Mode VLAN: 10 (SALES)
```

---

### Expected AI JSON Response:
```json
{
  "root_cause": "Switchport FastEthernet0/1 is incorrectly assigned to VLAN 10 (SALES) instead of VLAN 30 (ENGINEERING), isolating PC1 into the wrong broadcast domain.",
  "confidence": "High",
  "osi_layer": "Layer 2 (Data Link)",
  "evidence": [
    "show vlan brief displays Fa0/1 actively bound under VLAN 10 (SALES).",
    "show interfaces FastEthernet0/1 switchport confirms 'Access Mode VLAN: 10 (SALES)' rather than VLAN 30."
  ],
  "next_command": "show mac address-table interface FastEthernet0/1",
  "fix_steps": [
    "Enter configuration mode on Switch1: configure terminal",
    "Select interface: interface FastEthernet0/1",
    "Reassign to VLAN 30: switchport access vlan 30",
    "Save and verify: end && show vlan brief"
  ],
  "severity": "High"
}
```
