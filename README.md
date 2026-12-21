# Echo Privacy Study

Master's thesis toolkit for **capturing and analysing Amazon Echo network traffic** using a Raspberry Pi as a controlled Wi-Fi access point.

The Pi broadcasts a lab SSID, NATs the Echo to the internet, records packets with `tshark`, and summarises destinations, volume, and timing in Python.

> Application payloads are TLS-encrypted. This project studies **metadata** (hosts, volume, timing), not spoken audio.

## Research snapshot

In the thesis measurements, idle Echo traffic was about **151 KB/hour** and active traffic about **2,300 KB/hour**. **96.5%** of classified traffic went to Amazon services and **0.7%** to third parties. TCP carried about **99.8%** of bytes. Charts: [docs/RESULTS.md](docs/RESULTS.md).

![Idle and active volume compared with other studies](docs/figures/thesis/chapter6_traffic_volume_comparison.png)

![Amazon and third-party share](docs/figures/thesis/chapter6_destination_analysis.png)

## Documentation

| Document | Contents |
|----------|----------|
| [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) | System diagram and components |
| [docs/METHODOLOGY.md](docs/METHODOLOGY.md) | Experimental design and limits |
| [docs/HARDWARE.md](docs/HARDWARE.md) | Pi, Echo, OS, network layout |
| [docs/ETHICS.md](docs/ETHICS.md) | Consent, legal, data handling |
| [docs/RESULTS.md](docs/RESULTS.md) | Thesis findings and charts |
| [docs/figures/thesis/](docs/figures/thesis/) | Thesis result figures (volume, destinations, privacy, method) |
| [RESEARCH_FINDINGS.md](RESEARCH_FINDINGS.md) | Full thesis findings write-up |
| [PRESENTATION_GUIDE.md](PRESENTATION_GUIDE.md) | Defence talk structure |

## Architecture

```
┌─────────────────┐    Wi-Fi     ┌──────────────────┐    Ethernet    ┌─────────────┐
│  Amazon Echo    │◄────────────►│  Raspberry Pi    │◄──────────────►│  Internet   │
│                 │   WPA2-PSK   │  AP + NAT        │                │  (AWS, CDN) │
└─────────────────┘              └──────────────────┘                └─────────────┘
                                          │
                                       tshark
                                          │
                                     analyze.py
```

## Requirements

- Raspberry Pi with Wi-Fi and an **Ethernet uplink**
- Amazon Echo you are allowed to study
- Raspberry Pi OS (or similar Debian) with `sudo`

## Quick start

### 1. Clone and configure

```bash
git clone https://github.com/Gbenga89/echo-privacy-study.git
cd echo-privacy-study
cp config.example.yaml config.yaml
# Edit config.yaml: Wi-Fi interface (wlan0 or ap0), SSID, and a strong AP password
```

Confirm the AP interface with `iw dev` and set `wlan_iface` accordingly.

### 2. Install system packages (on the Pi)

```bash
sudo apt-get update
sudo apt-get install -y hostapd dnsmasq iptables-persistent tshark tcpdump python3-pip yq
sudo apt-get install -y python3-pandas python3-matplotlib python3-yaml python3-tldextract python3-flask
pip install pyshark
# Or: python3 -m venv venv && source venv/bin/activate && pip install -r requirements.txt
```

### 3. Start the access point

```bash
sudo ./setup_ap.sh
```

This installs AP packages if needed, writes hostapd/dnsmasq config from `config.yaml`, enables forwarding and NAT, and starts services.

### 4. Capture traffic

```bash
chmod +x start_capture.sh setup_ap.sh monitor_connection.sh
./start_capture.sh start
```

Optional: install the systemd unit after editing the project path in [`services/echocap.service`](services/echocap.service).

### 5. Join the Echo

Connect the Echo to the SSID and passphrase in `config.yaml`, then finish setup in the Alexa app.

### 6. Analyse

```bash
python3 analyze.py --summary
python3 analyze.py --export /tmp/echo_data.csv
python3 analyze.py --plot
python3 analyze.py --serve          # dashboard at http://<pi-ip>:8050
python3 analyze.py --annotate wake_word "Said Alexa"
```

Without a Pi capture, plot the anonymized sample:

```bash
python3 simple_plot.py sample_data/traffic_sample.csv
```

## Configuration

Copy [`config.example.yaml`](config.example.yaml) to `config.yaml` (gitignored). Important keys:

| Key | Meaning |
|-----|---------|
| `wlan_iface` | AP interface (`ap0` or `wlan0`) |
| `uplink_iface` | Internet interface (`eth0`) |
| `ap_ssid` / `ap_pass` | Lab Wi-Fi credentials |
| `capture_dir` | Where rotating pcaps are written |
| `echo_ip` / `echo_mac` | Optional pin; empty = auto-detect top talker |

## Scripts

| Script | Role |
|--------|------|
| `setup_ap.sh` | hostapd, dnsmasq, NAT |
| `start_capture.sh` | `start` / `stop` rotating tshark |
| `analyze.py` | Summary, plot, CSV, dashboard, annotations |
| `simple_plot.py` | 5-minute binned plot from a CSV |
| `monitor_connection.sh` | AP, stations, routes |
| `analyze_latest.sh` | Analyse newest `/tmp/echo_capture*.pcap` |
| `demo_script.sh` | Interactive defence demo |
| `scripts/generate_result_figures.py` | Rebuild `docs/figures/*.png` from a local CSV |

## Troubleshooting

**AP not broadcasting**

```bash
sudo systemctl status hostapd
iw dev
sudo systemctl restart hostapd dnsmasq
```

**No traffic**

```bash
./start_capture.sh start
ls -la "${capture_dir:-/tmp}"/echo_capture_*.pcap
tail -f /tmp/tshark.log
```

**Permissions on pcaps**

```bash
sudo chown "$USER:$USER" /tmp/echo_capture_*.pcap
```

## Security

- Use a **unique lab SSID and password**; never commit `config.yaml`.
- Keep pcaps and identified CSVs off GitHub (see `.gitignore`).
- Read [docs/ETHICS.md](docs/ETHICS.md) before capturing household traffic.

## Citation

See [CITATION.cff](CITATION.cff). Code is MIT-licensed ([LICENSE](LICENSE)); captured datasets are **not** included.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md).
