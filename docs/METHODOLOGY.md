# Methodology

## Research question

What network destinations, volumes, and timing patterns does an Amazon Echo exhibit when connected through a controlled Raspberry Pi access point, including idle “heartbeat” traffic and spikes around voice use?

## Experimental setup

1. Configure the Pi as a WPA2 access point with NAT to a wired uplink (`setup_ap.sh`).
2. Join a single Echo to that SSID so all of its traffic transits the Pi.
3. Capture packets on the AP interface with rotating `tshark` files (`start_capture.sh`).
4. Parse the latest pcap in `analyze.py`: identify the Echo as the top talker (or pin IP/MAC in config), reverse-DNS destinations, and summarise by domain/root.
5. Optionally annotate scenarios (`--annotate`) to align voice events with traffic.

## What is observed

- Packet timestamps, lengths, and transport protocol
- Source/destination IPs and MACs
- Resolved hostnames and registrable domains (via `tldextract`)
- Time-series volume (plots) and CSV exports

## What is not observed

- Decrypted Alexa/HTTPS payloads
- Audio of voice commands
- Traffic that never leaves the Echo (on-device only)

## Limitations

- Results are from a **single device and session length** in the published sample statistics (see [RESULTS.md](RESULTS.md)).
- Auto-detection of the Echo can fail if another client is the top talker.
- DNS and CDN hostnames can change over time.
- Interface names differ by Pi (`wlan0` vs `ap0`); match `config.yaml` to `iw dev`.
