# Stage 4 · November 26, 2026 · Outcome D

Starting commit 1343d4f. We checked three potential code sources: a decoding publication, public ports for related cameras and components from the official R5 C package. None supplied a usable VSD18 module, a reference DIGIC X transformation or a confirmed source for obtaining the proprietary module. We did not repeat the Stage 3 signature checks.

## Reproducible evidence for DIGIC X

Clévy distinguishes two sources of bytes: page 4 describes access to installed R5/R6 firmware through Canon Basic running on the device, while page 29 summarizes update decoding experiments on DIGIC 8. The author reports different key material for the R5 generation. The R6 example in the ECDSA section establishes signature verification. The talk provides no version-specific R5 C result converting a FIR block into a module. The update stages and boundary checks provide a methodology. Transformation code, inputs, peripheral dependencies and placement remain model-specific. Confidence in the scope of the published experiment is high. The internal VSD18 scheme is unknown. [Slides at the pinned revision](https://github.com/lclevy/d8_oracle/blob/a98533090e1ef16a8f56193dbb5dd410222a71aa/hacklu2025_slides/d8_oracle_hacklu_final.pdf) · [Talk](https://pretalx.com/hack-lu-2025/talk/3UEDY8/) · [Canon Basic](https://github.com/lclevy/cbasic_examples)

The documented DIGIC 8 experiment requires a separate flat binary ROM from a supported EOS R/RP. The emulator reads the transformation code from this ROM, which is not bundled. Studying installed R5/R6 firmware requires the corresponding ROM bytes and their address mapping. The stubs.S files contain named references to those bytes. Public Makefiles and stubs.S files can be examined offline. No evidence establishes that an R5/R6 ROM suffices for the R5 C. Offline R5 C emulation lacks a verified input and reference output. QEMU cannot reconstruct missing ROM contents. Some parameters in the inspected R5 model are marked as assumptions and Video mode is unimplemented (see docs/research.md). No emulator experiment was performed without control data.

## Comparing related model maps

We obtained Makefile and stubs.S for R5.152 and R6.150 from revision 142472e95054d73640f50789ac0fd66325499d82. Both Makefiles specify ARMv7-A, Thumb and MAIN_FIRMWARE_ADDR 0xE0100000. Each stubs.S binds firmware_entry to that base. These are port-author declarations without independent hardware measurements here. Addresses in the FIR, RAM and main program have different meanings. Literal active THUMB_FN declarations yielded 85 names for the R5 and 15 for the R6. Of 14 shared names only cstart and init_task have identical addresses. Twelve differ, including bzero32 and create_init_task. We checked those two control cases and the category totals. Confidence is high for the texts of these ports. Transferring addresses to the R5 C lacks supporting evidence. Names and relationships could guide hypotheses once an image exists. They identify no verified geometry consumer. [R5](https://github.com/reticulatedpines/magiclantern_simplified/tree/142472e95054d73640f50789ac0fd66325499d82/platform/R5.152) · [R6](https://github.com/reticulatedpines/magiclantern_simplified/tree/142472e95054d73640f50789ac0fd66325499d82/platform/R6.150)

## Official third-party software inventory

A byte comparison matched Canon's standalone PDF to eosr5c-ossinfo.pdf inside the official 1.1.3.1 ZIP. Both are 133005 bytes, SHA-256 8761f069f0797dbfe399e686493d7ce9c95c0a9d3e08a6e836ea81338b2e17f7. Page 3 of document DIM-1309-000B lists five components:

| Module | Potential landmark in an already decoded image |
|---|---|
| wpa_supplicant | Network stack and Wi-Fi authentication |
| jQuery | JavaScript resource |
| jQuery Easing Plugin | Related user-interface resource |
| cJSON | JSON processing library |
| iAP2Link | Apple accessory interface component. Apple terms separately restrict source distribution. |

The list and PDF match were directly verified. Component locations and processor assignments remain unknown. Neither the list nor the ZIP contains precise library build versions, a Canon source archive, an address map, an identified OS, a bootloader or an identified RAW encoder. The firmware listing refers source inquiries to the PDF, which contains licenses and gives no download address for the exact R5 C build tree. Upstream sources are available for open projects. Their correspondence with Canon's integrations remains unknown. The document cannot rule out an OS or third-party software outside its list. [Canon document listing](https://asia.canon/en/support/0304354302) · [PDF](https://gdlp01.c-wss.com/gds/3/0300043543/03/eosr5c-ossinfo3-8l.pdf) · [Firmware listing](https://www.canon.com.au/support/sims-content?cid=3BF797D88414440A8840D64012C5548E&pid=abbbb0caa3444185ba6c8331ef262e22)

## Sensor measurements and limits of the calculation

CineD measured rolling shutter on the R5 C: 15.5 ms in 8K DCI and 11.5 ms in 5.9K APS-C CRAW. Assuming one effective interval between adjacent output rows, divide by 4319 and 3139 intervals to obtain 3.589 and 3.664 µs. Independent extrapolations to 5463 intervals give 19.61 and 20.01 ms. These are two model estimates rather than a confidence interval. The nominal 24p period is 41.67 ms. This calculation describes the exposure time offset between the first and last rows. It does not measure total ADC occupancy, service rows, transmission protocol, lane count, processing or recording time. Agreement between estimates supports a line-scan timing hypothesis conditional on keeping the scan mode. The full raster is demonstrated in stills. Continuous full-raster operation at 24p remains unknown. The sources establish neither the sensor interface version nor DMA/RAW limits for 5464 rows. [CineD measurements](https://www.cined.com/canon-eos-r5-c-lab-test-rolling-shutter-dynamic-range-and-latitude/) · [Stock mode geometry](https://downloads.canon.com/nw/camera/products/cinema-eos/x-eos-r5-c/EOSR5C_specifications.pdf)

## Commands and reproduction

From the repository root, using a local copy of the official ZIP and the two stubs.S files linked above:

```sh
unzip -p ../originals/r5c.zip '*/eosr5c-ossinfo.pdf' > /tmp/r5c-notices.pdf
curl -fsSL https://gdlp01.c-wss.com/gds/3/0300043543/03/eosr5c-ossinfo3-8l.pdf -o /tmp/r5c-public.pdf
cmp /tmp/r5c-notices.pdf /tmp/r5c-public.pdf
sha256sum /tmp/r5c-notices.pdf /tmp/r5c-public.pdf
pdftotext -layout /tmp/r5c-notices.pdf -
python tools/compare_port_maps.py /tmp/og4/R5.152-stubs.S /tmp/og4/R6.150-stubs.S
```

The comparison and input hashes are stored in reports/stage4-port-maps.json. The parser counts explicit numeric THUMB_FN declarations and excludes comments. These counts do not measure the size of a complete firmware function table.

## Experiment that would change the assessment

Progress requires an artifact cleared for use and tied to a model and build: a decoded R5 C module with its load map or a transformation test vector (identifiable input bytes, expected output and a reproducible way to obtain it). A concrete question for port authors or the manufacturer is whether a **publishable FIRv6 test vector** already exists for a particular R5/R6 or R5 C build, and what independent checks validate its output. The inquiry was not sent. No authorized supplier has been confirmed, hence outcome D rather than C. With a vector for another model, reproduce that exact case first and then test the R5 C separately. Without a vector or an authorized image, reinterpreting high-entropy data cannot distinguish a correct implementation from a false one. No sensor geometry control candidate has been found.
