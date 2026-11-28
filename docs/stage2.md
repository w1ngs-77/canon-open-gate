# Stage 2 · November 26, 2026

Continues commit 8070be7. Measurements refer to original FIR bytes after extraction from the outer ZIP. All offsets are file positions. Mapping them to RAM or ROM requires separate evidence.

## Historical firmware

VUA3.FIR was recovered from an [August 19, 2025 snapshot of the official ZIP](https://web.archive.org/web/20250819055909id_/https://gdlp01.c-wss.com/gds/8/0400010728/01/c400-v1031-win.zip). All ZIP entries passed CRC checks. The filename and size of 98,920,160 bytes match [Canon's release notice](https://www.canon.co.nz/support/support-news/firmware-updates/eos-c400-firmware-update-version-1-0-3-1). The locally calculated FIR SHA-256 is bee6fe3c7a7f2dd8bc37fb4aef71417fe617bd8244a20962323e0206b3703eeb. This stage did not verify a manufacturer signature. See reports/c400-1031-inventory.json for the ZIP inventory.

Canon lists VUA5.FIR as 99,116,304 bytes. The direct ZIP link returned 404 and Wayback's availability endpoint reported no snapshot of that ZIP. The [archived macOS package](https://web.archive.org/web/20260209094311id_/https://gdlp01.c-wss.com/gds/4/0400011094/01/c400-v1041-mac.dmg) returned 5,242,880 bytes with HTTP Warning 299 reporting truncation by length. The fragment alone has SHA-256 ab1c314e9a188108acfdc236025d16661119089f02805220aa4839e5862888d6. The verified Debian 7-Zip package could not recognize the fragment as a complete DMG. The Korean 1.0.4.1 notice pointed to 1.0.5.1 identifiers at the time of the search. Publicly indexed GitHub and forum results yielded no verifiable complete copy. Proprietary materials are excluded.

## Container format

Six complete images across four models were checked. The outer header contains little-endian u32 fields. In every sample the value at 0x38 matches the FIR length. Words at 0x24 and 0x28 equal 0x100 and 0x120. The value at 0x30 points to the second record. Two independent calculations give the end of the first payload: 0x120 + u32(0x100) and 0x100 + u32(0x5c). In the second record, words at relative offsets +4, +8 and +16 describe the 48-byte header, record length through EOF and remaining length after the header. Ranges are half-open [start,end). A and B are labels for regions.

For the R5 C, A spans [0x120,0x223a20) and B spans [0x223a50,0x586d790). Full 64 KiB windows and three signatures, including ELF, were checked separately. The Stage 1 match for 8192×4320 lies in B at relative offset 0x18e0c0a. High entropy and the absence of ELF limit signature searches. The packing algorithm remains unknown and flat code is still possible. The analysis established no executable module boundaries, instruction architecture for these regions or code references to the match. Field meanings inferred across the four models apply only to packaging. The placement of Photo and Cinema EOS components remains unknown.

## C400 before and after Open Gate

VUA3 and VUA6 were compared with each region aligned to its own start. According to [Canon's release history](https://asia.canon/en/support/0401123402), 1.0.5.1 includes the nine changes in 1.0.4.1 plus an automatic-update fix. A grew by 1,536 bytes and B by 194,656 bytes. Neither region shared any complete 4,096-byte page between versions when pages were aligned to the region start and compared regardless of page index. In B, 377,853 of 96,440,304 bytes matched at corresponding positions (0.392%). Internal insertions can disrupt alignment. The growth cannot be attributed specifically to Open Gate. Results could differ for unpacked images or another serialization.

## Evidence from source code

The pinned [Magic Lantern revision](https://github.com/reticulatedpines/magiclantern_simplified/blob/142472e95054d73640f50789ac0fd66325499d82/platform/R5.152/include/platform/mvr.h) explicitly marks the R5.152 mvr_config structure as an incorrect copy from the 50D. It describes older video compression parameters, which rules it out as evidence for CRM. The EVF state pointer in the adjacent header also does not specify sensor geometry. See docs/research.md for the FPS stubs and qemu-eos model. Ghidra and qemu-system-arm were unavailable. No identified R5 C executable module with a verified load map was obtained. Arbitrary ARM/Thumb disassembly could produce plausible-looking false functions.

## Findings and next experiment

* Continuous operation at 5,464 rows and 24/23.976 fps remains unverified. [Canon](https://www.usa.canon.com/shop/p/eos-r5-c) specifies burst still photography at up to 20 fps with the electronic shutter. That motivates investigating 20p, subject to burst length, ADC configuration and the separate video pipeline.
* The height limit, permitted encoder dimensions, existence of a hidden profile and ability to change profiles safely in RAM remain unknown. Without a verified mechanism there is no meaningful enablement PoC. The parser checks file structure only. At 12p the frame period is less restrictive. A 4096×2732 output retains the field of view only with full-area readout followed by downsampling, or full-area binning.
* The most valuable input would be a lawfully provided **decoded image for a specific R5 C version with a known module map** tied to its build number. Verify that a descriptor tracks at least two stock modes with different windows, then trace its sensor, RAW and CRM consumers independently. A value used solely by the menu, preview or container would falsify the readout-control hypothesis. In the meantime, compare geometry and calibration fields in original stock CRM files against factory modes and paired stills. These measurements alone cannot identify an R5 C function address.
