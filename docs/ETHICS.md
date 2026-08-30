# Ethics and legal notes

This toolkit intercepts network traffic on a **lab access point you operate**. Use it only in settings where interception is lawful and ethically justified.

## Intended use

- Academic research on IoT privacy
- Devices you own or have explicit permission to study
- An isolated Wi-Fi network created by the Raspberry Pi, not a shared home or campus LAN

## Consent and data handling

- Inform household members if a voice assistant on the AP might capture their usage metadata.
- Treat pcaps as sensitive: they can include DNS queries, TLS SNI/metadata, timing, and device identifiers.
- Do not publish raw captures, MAC addresses, or account-linked identifiers.
- Store captures locally; this project does not upload data to the cloud.

## Limits of the analysis

Application payloads are typically **TLS-encrypted**. Domain names, volume, and timing can still be informative, but they are not a full view of spoken content or account data.

## Institutional policy

Follow your university ethics process, GDPR/local privacy law, and Amazon's terms for the devices you use. This software does not constitute legal advice.
