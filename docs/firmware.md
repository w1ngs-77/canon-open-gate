# Firmware releases examined

Dates come from the regional Canon release pages. The ZIP inventory, SHA-256 for every archive entry (including PDFs), FIR sizes and search results are in reports/firmware.json. Original ZIPs are stored outside Git. The table records releases examined during this stage.

| Camera | Version | Date | Material examined | Source |
|---|---|---|---|---|
| R5 C | 1.1.3.1 | 22.07.2026 | VSD18.FIR | https://my.canon/en/support/0401178402 |
| R5 | 2.2.1 | 06.11.2025 | EOSR5221.FIR | https://asia.canon/en/support/0401103802 |
| R6 Mark III | 1.1.2 | 08.10.2026 | R6311200.FIR | https://asia.canon/en/support/0401201802 |
| C400 | 1.0.3.1 | 25.07.2025 | release page, VUA3.FIR, 98 920 160 bytes according to Canon | https://www.canon.co.nz/support/support-news/firmware-updates/eos-c400-firmware-update-version-1-0-3-1 |
| C400 | 1.0.4.1 | 03.12.2025 | release page, VUA5.FIR, 99 116 304 bytes according to Canon | https://my.canon/en/support/0401109102 |
| C400 | 1.0.5.1 | 19.01.2026 | VUA6.FIR | https://sg.canon/en/support/0401123402 |
| C400 | 1.0.8.1 | 14.10.2026 | VUA9.FIR | https://vn.canon/en/support/0401206402 |

The official CDN returned HTTP 404 for c400-v1031-win.zip and c400-v1041-win.zip at /gds/8/0400010728/01/ and /gds/1/0400011091/01/, respectively. These results apply to those requests. Later packages were available on the same domain, gdlp01.c-wss.com. Both later versions already include the mode and serve as a control pair.

Stage 2 recovered a complete VUA3.FIR. See [stage 2](stage2.md) for the updated status and provenance checks.
