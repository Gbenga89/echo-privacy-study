# Architecture

The Pi is both the Echo’s Wi-Fi gateway and the capture/analysis host.

```
Echo device  <--- WPA2 Wi-Fi --->  Raspberry Pi AP  <--- Ethernet NAT --->  Internet
                                      |
                                   tshark (pcap)
                                      |
                                   analyze.py
                                      |
                          CSV, plots, optional Flask dashboard
```

## Components

| Piece | Responsibility |
|-------|----------------|
| `hostapd` | Broadcasts the lab SSID (`ap_ssid` in config) |
| `dnsmasq` | DHCP on the AP subnet |
| iptables NAT | Forwards client traffic via `uplink_iface` |
| `start_capture.sh` | Rotating `tshark` capture on the AP interface |
| `analyze.py` | Parse pcap, summarise domains, plot, export, serve dashboard |
| `config.yaml` | Single source of truth for interfaces, SSID, capture dir, dashboard port |

## Data flow

1. Echo associates with the Pi AP.
2. All IP traffic is NATed through the Pi.
3. `tshark` writes rotating pcaps (default 200 MB).
4. `analyze.py` loads config, finds the latest pcap (or `--pcap`), and emits summaries.

Thesis architecture chart: [figures/thesis/system_architecture_flowchart.png](figures/thesis/system_architecture_flowchart.png).

## Related files

- [`setup_ap.sh`](../setup_ap.sh) — one-time AP + NAT setup
- [`start_capture.sh`](../start_capture.sh) — capture start/stop
- [`services/echocap.service`](../services/echocap.service) — optional boot-time capture
- [`ARCHITECTURE_SUMMARY.md`](../ARCHITECTURE_SUMMARY.md) — original thesis notes
