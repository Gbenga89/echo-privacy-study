# Contributing

This repository is a Master's thesis research artifact. Small, well-documented improvements are welcome.

## Before you change capture or analysis behaviour

- Keep packet captures and device identifiers out of git.
- Do not commit a real `config.yaml`.
- Prefer anonymized examples in `sample_data/`.

## How to contribute

1. Fork the repository.
2. Create a branch for one change.
3. Test on Raspberry Pi OS if you touch `setup_ap.sh`, `start_capture.sh`, or the systemd unit.
4. Open a pull request that explains the research or operational impact.

## Issues

Please include Pi OS version, Wi-Fi chipset if known, Echo model, and relevant logs (`hostapd`, `dnsmasq`, `tshark.log`). Redact SSIDs, passwords, and MAC addresses.
