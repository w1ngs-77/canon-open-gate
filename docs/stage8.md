# Stage 8 — Observing the sensor mode selection

Starting commit 7996c64. We verified a documented way to export VIDEO menu settings to a computer. The R5 C's applied window coordinates, pre-ISP image buffer, executable module and original recordings in the three target video modes remain unavailable. All work took place offline.

## What can now be measured

The manual's Saving and Loading Menu Settings section documents export of the VIDEO menu to the SD card in slot 2 via System Setup → Transfer Menu/CP → Save → To SD Card. The list of exceptions omits Sensor Mode. This justifies testing the export. Its structure, whether the selection has a separate field, and the field's meaning remain unknown. Canon's 1.1.2.1 release notes list Sensor Mode, Main Resolution, Digital IS and Gamma/Color Space on DISP Level 2. On 1.1.3.1, the display and export offer two independent records of operator settings. Both observations are above the hardware level. [VIDEO manual, p. 141](https://gdlp01.c-wss.com/gds/5/0300043545/08/eosr5c-aug9-video-en.pdf) · [Firmware history](https://my.canon/en/support/0401178402)

Proposed owner experiment, subject to separate agreement. Use a spare SD card without an earlier export because the next save overwrites it. At fixed DCI 4K, 24p, HEVC 4:2:2, set A = Full Frame and B = Super 35. Before each save, verify the combination on the display and log any settings the camera changes automatically. Save in order A1, A2, B1, B2, A3. After each save, copy the result to a distinct folder on the computer and record the filename, length and SHA-256. Use the SD card as the destination. The experiment involves no reload onto the camera.

On the computer, first compare repeated saves of the same state with cmp and sha256sum. Look for positions that stay constant within A and B, change on A→B and revert on B→A. If the length or the entire file changes, direct offset comparison is uninformative. Repeat with only the output resolution changed in a single sensor mode to distinguish the output-raster field. Account separately for checksums and automatically changed parameters. At best this identifies a candidate encoding of the menu selection. Register address, applied height, 24p hardware capability and crop location require independent evidence. If only an enum is available, stop until its consumer is identified. No exports were available at this stage.

## Access and limits of observation

| Pipeline stage | What the R5 C exposes | Evidence needed |
|---|---|---|
| Mode selection | The status display shows the named Sensor Mode, format, resolution and frame rate. Canon Browser Remote with WFT-R10 supports remote operation. No coordinate getter is documented. | A labeled pair of exports to classify the selection. The display can be read without a connection. |
| Readout | Canon lists 8192×4320 effective pixels for Full Frame DCI 4K. A still at 8192×5464 provides a separate static reference. | A VIDEO-specific descriptor of applied rows and timing, or time-series measurements before cropping. |
| Input buffer and ISP | The sources examined do not identify format, stride, allocated height or active area on R5 C 1.1.3.1. | Two stock configurations with boundaries of active data and matching frames. Distinguish padding using image content. |
| Scaler | Canon documents effective input and stock DCI output dimensions. The location of the 4320-row limit is unknown. | Input and output rectangles of the same frame, the component that consumes them, and a field-of-view check. |
| HEVC and MP4 | Both control combinations are documented. The container is downstream of the preceding stages. | Two original MP4s, status and Custom Picture settings. Encoder acceptance of a new size needs a separate test. |

Sources include the [VIDEO specifications](https://global.canon/ja/c-museum/wp-content/uploads/2023/03/cesc900-2_en.pdf), [Canon manual](https://gdlp01.c-wss.com/gds/5/0300043545/08/eosr5c-aug9-video-en.pdf) and [format tables](https://gdlp01.c-wss.com/gds/5/0300043545/06/eosr5c-aug7-video-en.pdf).

USB UVC provides video output. Content Transfer Professional transfers media and editorial metadata. Canon recommends Browser Remote for EOS R5 C movie mode. EOS Utility does not support remote shooting in that mode. The XC recommendation in the same document concerns the C50. The EDSDK/CCAPI overview covers shooting controls on supported models. We found no evidence that these SDKs expose memory, registers, actual height or ISP state on the Cinema EOS side of the R5 C. The CV Metadata Extraction Tool lists the C400 and R6 Mark III among supported models and omits the R5 C. [VR Recording Guide](https://cam.start.canon/en/V001/manual/html/UG-01_Shooting_0060.html) · [SDK](https://asia.canon/en/campaign/developerresources/camera/cap) · [CV Metadata](https://app.ssw.imaging-saas.canon/app/en/cvme.html)

The R5/R6 map from [stage 4](stage4.md) provides names to look for once an image becomes available. The [DIGIC X memory allocation discussion](https://github.com/reticulatedpines/magiclantern_simplified/issues/82) concerns the R5 and does not establish R5 C buffer types. [Canon Basic](https://github.com/lclevy/cbasic_examples/blob/main/index.md) requires on-device execution to access installed memory. We found no publicly validated method for reading that memory in R5 C VIDEO without changing camera state. QEMU runs on a computer, but the model and original ROM needed to trace this build were unavailable. The materials examined contained neither a public DIGIC X FIRv6 input/reference-output pair for VSD18 nor a module with a known load address and verified VIDEO provenance. Confidence is high for features explicitly documented by Canon and limited for negative search results.

## Camera originals and conditions for resuming

Additional sources included the [Photography Blog R6 III review](https://www.photographyblog.com/reviews/canon_eos_r6_mark_iii_review) (indexed, direct request returned 403) and search results for the [Photofacts R5 C review](https://photofacts.com/reviews/canon-eos-r5-c-video-review). We could not establish an accessible original in the required configuration. There are no new HEVC, Canon metadata or field-of-view measurements. Previous CRM and HEVC samples were not reanalyzed. An [owner capture protocol](capture-protocol.md) and an [unsent developer inquiry](community-questions.md) are available.

## Possible hardware studies

| Level | Access and observation | Risks, camera and conditions for proceeding |
|---|---|---|
| A. Stock capture and export | Two documented modes, original files, status and, if possible, repeated saves. | An ordinary R5 C suffices. A new export can overwrite an old one. Proceed to B only for a specific question the display and files leave unresolved. |
| B. Official readout | Check operator-visible state in Browser Remote on a supported configuration against the display. | No separate body required. Operator actions may change settings and network mode may affect operation. C requires model- and version-specific evidence about the data being read. |
| C. Third-party diagnostics | Requires a documented path to the applied parameters, independently verified for this build. None was found. | Unknown side effects require a dedicated test body. Possible hangs, misinterpretation or hidden writes. Proceed to D only after independently identifying the descriptor and reviewing the risk separately. |
| D. RAM changes and code execution | A possible future experiment once the consumer, buffer bounds and recovery procedure are known. | This plan requires a separate camera and explicit authorization. Temporary changes can cause DMA errors, hangs and data loss. Current evidence does not justify the experiment. |

A discriminating offline experiment becomes possible if Canon or a researcher provides an existing pre-ISP sequence with corresponding timed output. Distinct, stable frames with all 5464 rows carrying image data at 24p alongside a cropped output would place the restriction downstream of the observation point. Observing only 4320 rows there still leaves both a hardware limit and a software-selected mode possible. The most valuable contribution for investigating control would be an authorized two-mode trace identifying the build and the window consumer. A stock MP4 pair would suffice for the HEVC study. Repeating FIR searches or building a patch requires new inputs.

Repository check: python -m unittest discover -s tests -v passed five checks and skipped one conditional reference-signature check. This run did not produce hardware or media measurements.
