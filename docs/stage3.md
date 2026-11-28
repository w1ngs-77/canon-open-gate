# Stage 3 · Offline signature verification and limits of code extraction

Starting commit 808b743. Target: VSD18.FIR, R5 C 1.1.3.1, SHA-256 fef13223f4eb993ad12eb8090f6485f05147fc7dfd4190ef4835238066cb3b60. We confirmed the signature layout in this sample. We obtained no decoded Cinema EOS module. The symmetric algorithm, whether encryption covers the entire payload and whether the R5 uses the same transformation remain unknown.

## Experiment

We inspected [d810_verif.py](https://github.com/lclevy/d8_oracle/blob/a98533090e1ef16a8f56193dbb5dd410222a71aa/d810_verif.py), SHA-256 751854670585d1f7fd0032b446785f64f4b01950ae3f684ca3831ddca8a5e45b, and ran it on the extracted FIRs with PyCryptodome 3.23.0. A second implementation reads the ranges described in the header and verifies P-256/SHA-256 with cryptography 50.0.0 and the published DIGIC 10 public point. See reports/stage3-upstream.json and reports/stage3.json. The public key comes from the research project. We have no independent Canon chain of trust for it.

| Images | Upstream verifier | Verification with the published key |
|---|---|---|
| R5 C and R5 | Both signatures valid | Both valid |
| C400 1.0.3.1, 1.0.5.1, 1.0.8.1 | ID absent from list | Both valid for each FIR |
| R6 Mark III 1.1.2 | ID absent from list | Both valid |

For R5 C, the first signature covers the concatenation of half-open intervals [0,32), [36,104), [256,2243104). The second covers [2243104,92723088). Flipping one bit at offset 0x120 in computer memory produced false/true. Flipping a bit at offset 28329562 (the earlier geometry match) produced true/false. Restoring the byte restored both checks. The match therefore belongs to the second signed range. Its purpose remains unknown.

We tested the first 64 KiB of bodies A and B in six images with bounded output. The zlib, gzip, bzip2 and XZ decoders rejected all 12 starts. Positive controls decompressed a known sample. The test addresses only those wrappers and boundaries. Other formats, dictionary compression, streams at different offsets, proprietary packing and combinations remain possible.

## Why an executable image is still unavailable

Clévy's DIGIC 8 extraction uses code from the separately obtained ROM of a compatible model, followed by a recovered updater. The distributed dump_fir.py expects an already transformed result. The public verification key authenticates signed messages without providing the FIR body transformation. The publication does not demonstrate the procedure on the R5 C. [Hack.lu talk](https://archive.hack.lu/hack-lu-2025/speaker/LWBGBS/) · [Project](https://github.com/lclevy/d8_oracle)

The CBasic example extend_fw_sign.m sums words in memory on the camera. This separate check provides no offline representation of VSD18.FIR. Its tests on R6.150 and R.180 establish no R5 C addresses. Neither the qemu-eos model nor the Magic Lantern R5 port inspected in Stage 2 provides a verified Cinema EOS R5 C load map. Public search results yielded no 1.1.3.1 map with corresponding module bytes. [CBasic](https://github.com/lclevy/cbasic_examples/blob/main/Universal/extend_fw_sign.m) · [Earlier source review](stage2.md)

Two possible inputs would advance the analysis: (a) a legally redistributable decoded Cinema EOS module for this build, with provenance and load information, or (b) a verifiable description of the transformation of these specific bodies, with an R5 C test vector and all required inputs. The evidence does not establish that one particular key suffices, that the entire ROM is necessary or that offline decoding is impossible. No unverified payload was imported into Ghidra. The ISA, base address, vectors, entry points and call graph remain unknown.

## Video pipeline and C400

The official R5 C manual confirms CRM and three stock RAW geometries: 8192×4320, 5952×3140 and 2976×1570. The first two were also confirmed as Full Frame and Super 35. No functions, callers or consumers were verified for sensor setup, frame period, DMA, RAW or CRM. [Manual](https://gdlp01.c-wss.com/gds/5/0300043545/08/eosr5c-aug9-video-en.pdf) · [Canon Quick Start](https://www.usa.canon.com/bin/canon/downloadasset?path=%2Fcontent%2Fdam%2Fcanon-assets%2Fproduct-assets%2FCameras%2Fcinema-eos-cameras%2Fcinema-eos%2Feos-r5-c%2Fresources%2FEOS_R5_C_Quick-Start_Guide_Video.pdf)

VUA3, VUA6 and VUA9 now have an additional check of their signed regions. No complete VUA5.FIR was obtained. A second availability query for the official Windows ZIP returned empty archived_snapshots. Search results included regional Canon listings, including a Korean listing with filename and size. Changes to black balance, RAW and proxy recording could not be localized to specific functions.

## Reproduction and next experiment

From the project root, in a Python environment with cryptography installed:

```sh
python tools/fir_evidence.py ../originals/*.zip
R5C_ARCHIVE=../originals/r5c.zip python -m unittest discover -s tests -v
```

For an independent control, pass the extracted original FIR to the upstream d810_verif.py above with PyCryptodome installed. Five tests passed, including the actual R5 C image.

The strongest next evidence would be an input/output pair for a specific module of this build with known provenance and placement. Check the input against the signed image, the output against a known hash, then the section bounds and consistent references to code and data. After that, compare selection of the three stock modes and trace sensor and encoder consumers separately. A value used only by the UI or CRM header does not establish window control. There is still no working Open Gate candidate.
