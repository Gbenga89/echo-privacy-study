# Sample data

This folder contains a **tiny, anonymized** CSV for trying the plotting script without capturing live traffic.

- MAC addresses are placeholders (`aa:bb:cc:dd:ee:01`).
- Hostnames are generic examples, not production Echo endpoints.
- Packet counts and sizes are illustrative only.

Do not add real capture exports here. Keep pcaps and identified device data off GitHub.

```bash
python3 simple_plot.py sample_data/traffic_sample.csv
```
