# Results (sample session)

These figures describe **one lab session** from the thesis work (October 2025), not a large-N study. Treat them as a baseline, not a universal Echo fingerprint.

## Session statistics

| Metric | Value |
|--------|--------|
| Duration | ~64 minutes |
| Packets analysed | 136 |
| Total bytes | ~155 KB (~151 KB) |
| Average rate | ~2.4 KB/minute |
| Peak 5-minute interval | ~154 KB |

## Destinations (by share of traffic)

| Root domain | Share |
|-------------|--------|
| amazonaws.com | ~96.5% |
| cloudfront.net | ~2.8% |
| DNS / other | ~0.7% |

## Protocols

- TCP: ~99.8% of bytes
- UDP: ~0.2% of bytes (including DNS)
- Application data: TLS/HTTPS (payloads not inspected)

## Qualitative observations

- Idle periods still show periodic check-ins to Amazon infrastructure.
- Voice use is associated with short outbound spikes, then elevated traffic for tens of seconds.
- The device stays associated and continues talking to AWS even when unused.

Full narrative and presentation talking points: [RESEARCH_FINDINGS.md](../RESEARCH_FINDINGS.md).
