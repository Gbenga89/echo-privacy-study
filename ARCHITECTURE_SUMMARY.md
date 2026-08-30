# System Architecture Summary

## 🏗️ Technical Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    ECHO PRIVACY STUDY SYSTEM                │
└─────────────────────────────────────────────────────────────┘

    ┌─────────────────┐    Wi-Fi     ┌──────────────────┐    Ethernet    ┌─────────────────┐
    │   Echo Device   │◄────────────►│  Raspberry Pi    │◄──────────────►│   Internet      │
    │   (DHCP client) │   WPA2-PSK   │  Access Point    │   NAT/Gateway  │   (AWS Servers) │
    │                 │              │  (192.168.4.1)   │                │                 │
    └─────────────────┘              └──────────────────┘                └─────────────────┘
                                              │
                                              ▼
                                     ┌─────────────────┐
                                     │  Packet Capture │
                                     │  (tshark/pcap)  │
                                     │  /tmp/*.pcap    │
                                     └─────────────────┘
                                              │
                                              ▼
                                     ┌─────────────────┐
                                     │ Analysis Engine │
                                     │  (Python/pandas)│
                                     │  analyze.py     │
                                     └─────────────────┘
                                              │
                                              ▼
                                     ┌─────────────────┐
                                     │    Outputs      │
                                     │ • CSV exports   │
                                     │ • Visualizations│
                                     │ • Statistics    │
                                     └─────────────────┘
```

## 🔧 Component Details

### Raspberry Pi Access Point
- **Interface**: `ap0` (virtual AP interface)
- **SSID**: `EchoTestNetwork`
- **Security**: WPA2-PSK
- **IP Range**: 192.168.4.10-50 (DHCP)
- **Services**: hostapd, dnsmasq

### Network Configuration
- **Gateway**: 192.168.4.1 (Pi)
- **DNS**: 1.1.1.1, 8.8.8.8
- **NAT**: iptables MASQUERADE
- **Uplink**: eth0 (Ethernet)

### Packet Capture
- **Tool**: tshark (Wireshark CLI)
- **Interface**: ap0 (monitor all traffic)
- **Rotation**: 200MB files
- **Storage**: /tmp/echo_capture_*.pcap

### Analysis Pipeline
- **Language**: Python 3
- **Libraries**: pyshark, pandas, matplotlib
- **Features**: 
  - Auto Echo device detection
  - Domain resolution
  - Traffic visualization
  - CSV export

## 📊 Data Flow

1. **Echo connects** to Pi AP via Wi-Fi
2. **All traffic** passes through Pi (gateway)
3. **tshark captures** packets in real-time
4. **Files rotate** automatically (200MB limit)
5. **Analysis scripts** process captured data
6. **Results exported** as CSV/plots

## 🛠️ Key Files

### Configuration
- `config.yaml` - Central configuration
- `/etc/hostapd/hostapd.conf` - AP settings
- `/etc/dnsmasq.conf` - DHCP settings

### Scripts
- `setup_ap.sh` - Initial AP configuration
- `start_capture.sh` - Packet capture management
- `analyze.py` - Main analysis tool
- `monitor_connection.sh` - System status

### Generated Data
- `/tmp/echo_capture_*.pcap` - Raw packet data
- `*.csv` - Exported traffic analysis
- `*.png` - Traffic visualizations

## 🔒 Security & Privacy

### Network Isolation
- Separate subnet (192.168.4.0/24)
- No access to main network
- Controlled internet access

### Data Protection
- Local storage only
- No cloud uploads
- Encrypted Wi-Fi (WPA2)

### Research Ethics
- Controlled environment
- Own device testing
- Academic research purpose
