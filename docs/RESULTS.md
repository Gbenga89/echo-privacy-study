# Results

These charts are the figures from the Master's thesis (*Echo Privacy Study*). They describe a controlled Raspberry Pi access-point capture of one Amazon Echo, compared with published studies. They are a baseline from that lab, not a universal Echo fingerprint.

Application payloads were TLS-encrypted. The analysis covers volume, timing, and destination metadata.

## Headline findings

| Measure | This study |
|---------|------------|
| Idle traffic | **151 KB/hour** |
| Active traffic | **2,300 KB/hour** |
| Amazon services | **96.5%** of traffic |
| Third-party destinations | **0.7%** |
| Protocols | **TCP ~99.8%**, UDP ~0.2% |
| Lab setup cost | about **$100** (Raspberry Pi) |

Idle volume sits in the same range as the comparison studies (160–200 KB/h). Active volume is also in the same band (2,300–3,000 KB/h). Amazon infrastructure accounts for almost all classified traffic; third-party share is lower than in the comparison papers (1–3%).

## Traffic volume

![Idle and active traffic compared with other studies](figures/thesis/chapter6_traffic_volume_comparison.png)

Short capture (Figure 4.1): a burst near 150 KB/min that falls to idle, with an average of about **50.5 KB/min** over that window.

![Traffic volume over a short session](figures/thesis/traffic_volume_over_time.png)

Longer window: one spike near **4,000 KB/min** around 01:13:55, then a return toward idle. Mean of that series is about **328 KB/min**; the median is much lower (**~5 KB/min**), so the mean is spike-driven.

![Long-term traffic volume](figures/thesis/traffic_volume_over_time_longterm.png)

![Heartbeat-style volume trace](figures/thesis/heartbeat_pattern.png)

![Volume distribution, trend, and spike threshold](figures/thesis/temporal_patterns_longterm.png)

## Destinations and protocols

Chapter 6 comparison: **96.5%** Amazon services and **0.7%** third-party.

![Amazon vs third-party share compared with other studies](figures/thesis/chapter6_destination_analysis.png)

Figure 4.2: **151.1 KB (99.8%) TCP** and **0.3 KB (0.2%) UDP**.

![Protocol distribution](figures/thesis/protocol_distribution.png)

Figure 4.3 is the raw destination breakdown of one export. Most bytes in that chart are labelled **Other** (about 150 KB, 99%), with small slices for `cloudfront.net`, `mcast.net`, and `amazonaws.com`. That labelling differs from the Chapter 6 Amazon-services share above, because many packets had no resolved hostname.

![Destination breakdown of one export](figures/thesis/destination_analysis.png)

## Timing and voice use

A wake-word annotation and a later traffic spike are marked on the time series. Mean traffic in the short bins is about **12.6 KB / 10 s**; the spike exceeds mean + one standard deviation.

![Temporal pattern with a wake-word marker](figures/thesis/temporal_patterns.png)

![Voice activation aligned with a traffic spike](figures/thesis/correlation_analysis.png)

![Longer correlation view](figures/thesis/correlation_analysis_longterm.png)

## Method and comparison

The Pi setup is costed at about **$100**, against roughly $3,000–$20,000 for the comparison setups, with a high reproducibility score (9/10), real-time analysis, and high scalability in the thesis scoring.

![Cost of this method vs other approaches](figures/thesis/methodology_cost_comparison.png)

![Cost, reproducibility, real-time analysis, and scalability](figures/thesis/chapter6_methodology_comparison.png)

![Rated impact of the technical choices](figures/thesis/chapter6_technical_innovation.png)

## Privacy reading

The thesis rates continuous monitoring, data volume, user tracking, limited transparency, and commercial use as **high consensus** concerns. Third-party sharing is rated **medium**, consistent with the small third-party byte share.

![Privacy concern consensus](figures/thesis/chapter6_privacy_concerns.png)

## Limitations

Encrypted payloads and a single device in a controlled lab are **moderate** limits. Temporal scope is **minor**. Reproducibility is not scored as a limitation of this study (the toolkit is published here).

![Limitation severity compared with other studies](figures/thesis/chapter6_limitations_comparison.png)

## Architecture figure

![System architecture](figures/thesis/system_architecture_flowchart.png)

Narrative write-up: [RESEARCH_FINDINGS.md](../RESEARCH_FINDINGS.md).
