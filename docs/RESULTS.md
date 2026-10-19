# Results (sample session)

These figures describe **one lab CSV export** from the thesis work (1 October 2025), not a large-N study. Treat them as a baseline, not a universal Echo fingerprint.

The charts classify traffic by **remote service** (including inbound CDN payloads). That is why CloudFront dominates this export; destination-hostname fields on inbound packets were often empty.

## Session statistics

| Metric | Value |
|--------|--------|
| Duration of this export | ~2 minutes (136 packets) |
| Packets analysed | 136 |
| Total bytes | ~155 KB (~151 KB) |
| Average rate | ~75 KB/minute in this burst |
| Peak 5-second bin | most of the volume in the first seconds |

The longer “~64 minute / 151 KB/hour” narrative in [RESEARCH_FINDINGS.md](../RESEARCH_FINDINGS.md) describes the broader observation period; the figures below are generated from the committed-style export used for plotting.

## Destinations (by share of traffic)

Classified by remote peer (both directions):

| Service | Share of bytes |
|---------|----------------|
| CloudFront (CDN) | ~99.2% |
| Amazon AWS (EC2) | ~0.6% |
| Multicast / mDNS | ~0.2% |

![Traffic over time](figures/traffic_over_time.png)

![Traffic by remote service](figures/destination_share.png)

![Inbound vs outbound](figures/direction_volume.png)

![Protocol share](figures/protocol_share.png)

![Capture architecture](figures/architecture.png)

## Protocols

- TCP: ~99.8% of bytes
- UDP: ~0.2% of bytes (including DNS)
- Application data: TLS/HTTPS (payloads not inspected)

## Qualitative observations

- Idle periods still show periodic check-ins to Amazon infrastructure.
- Voice use is associated with short outbound spikes, then elevated traffic for tens of seconds.
- The device stays associated and continues talking to AWS even when unused.

Full narrative and presentation talking points: [RESEARCH_FINDINGS.md](../RESEARCH_FINDINGS.md).
