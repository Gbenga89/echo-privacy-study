# Hardware and software

Documented for reproducibility. Adjust to match your lab.

## Typical hardware

| Component | Role |
|-----------|------|
| Raspberry Pi (Wi-Fi capable, e.g. Pi 3/4/5) | Access point, capture host, analysis host |
| Ethernet uplink | Internet for the Echo via NAT |
| Amazon Echo | Device under test |

Exact Pi model and Echo generation used in the original thesis should be recorded in your lab notes if you cite quantitative results.

## Software

- Raspberry Pi OS / Debian-based Linux with `sudo`
- `hostapd`, `dnsmasq`, `iptables-persistent`
- `tshark` / `tcpdump`
- `yq` (YAML reader used by shell scripts)
- Python 3 with packages in `requirements.txt` (or apt equivalents on the Pi)

## Network layout

```
Echo  --Wi-Fi-->  Pi AP (gateway 192.168.4.1)  --eth0 NAT-->  Internet
                       |
                    tshark on AP iface
```

Default DHCP range: `192.168.4.10`–`192.168.4.50`.
