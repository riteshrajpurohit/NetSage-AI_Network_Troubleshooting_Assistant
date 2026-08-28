# Worked Example 3: Guest Wireless Isolation Failure (Layer 2 / Security)

### Case Input:
- **CASE ID**: CASE035
- **ISSUE TYPE**: Wireless / Security
- **SYMPTOM**: Guest Wi-Fi can reach internal server (192.168.10.50).
- **TOPOLOGY NOTES**: Guest WLAN users connect via AP1. Accounting server is at 192.168.10.50 (VLAN 10).
- **SHOW OUTPUT**:
```text
AP1# show running-config | section dot11
dot11 ssid Guest_WiFi
   vlan 10
   authentication open
   guest-mode

AP1# show vlan brief
VLAN Name                             Status    Ports
---- -------------------------------- --------- -------------------------------
10   CORPORATE_INTERNAL               active    Fa0/1, Dot11Radio0
90   GUEST_ISOLATED                   active    Fa0/2

Switch1# show access-lists
(No ACLs configured for guest isolation)
```

---

### Expected AI JSON Response:
```json
{
  "root_cause": "Guest isolation failure: SSID 'Guest_WiFi' is misconfigured to bridge directly into corporate internal VLAN 10 rather than isolated VLAN 90, and no isolation ACL exists.",
  "confidence": "High",
  "osi_layer": "Layer 2 (Data Link)",
  "evidence": [
    "show running-config shows 'dot11 ssid Guest_WiFi' contains statement 'vlan 10'.",
    "show vlan brief confirms VLAN 10 is 'CORPORATE_INTERNAL' mapped to Dot11Radio0.",
    "show access-lists confirms no ACLs exist to block guest access to 192.168.10.50."
  ],
  "next_command": "show running-config | section dot11",
  "fix_steps": [
    "Reconfigure AP1 SSID mapping: configure terminal -> dot11 ssid Guest_WiFi -> vlan 90",
    "Create and apply guest isolation ACL on the gateway router/switch to deny RFC1918 internal subnets",
    "Verify client on Guest_WiFi receives an IP in VLAN 90 subnet and cannot ping 192.168.10.50"
  ],
  "severity": "Critical"
}
```
