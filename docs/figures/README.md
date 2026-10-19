# Result figures

Anonymized charts from the October 2025 lab CSV export (136 packets, ~151 KB). Device MAC addresses and raw IPs are not shown.

Regenerate locally (needs `matplotlib` and a capture CSV that stays gitignored):

```bash
python3 scripts/generate_result_figures.py
```

| File | What it shows |
|------|----------------|
| `architecture.png` | Capture path: Echo → Pi AP → internet, with tshark/analyze.py |
| `traffic_over_time.png` | Bytes in 5-second bins across the ~2-minute export |
| `destination_share.png` | Bytes by remote service (CloudFront, AWS, multicast) |
| `direction_volume.png` | Inbound to the Echo vs outbound from the Echo |
| `protocol_share.png` | TCP vs other protocols by bytes |
