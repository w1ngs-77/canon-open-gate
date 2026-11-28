# What the Sony experiments can tell us about Canon readout

## From a drive mode to a recorded frame

The FX3 7.02 work started from an A7S III 5.01 design with a reported camera test. The authors matched a table map, thirteen complete 40-row tables and the consuming drive calculator. For each selected mode the generator checks old values, timing relationships and selector outputs against the reference, allowing for relocated pointers. This establishes correspondence across those two specific images. The port alone does not reconstruct the original discovery of each register. The A7 IV 6.02 release provides a field kit and a comparison utility that evaluates captured snapshots against predictions and hashes backup data. A passing snapshot comparison establishes the identity of an input. It cannot establish extra scene coverage. [FX3 generator](https://github.com/ArcaneLantern/fx3-open-gate-test/blob/e3899b5995a347a340dbb25e0c14dc911a839448/windows/tools/modding/fx3/build_og_fx3.py) · [FX3 port evidence](https://github.com/ArcaneLantern/fx3-open-gate-test/blob/e3899b5995a347a340dbb25e0c14dc911a839448/PORT_NOTES.md) · [A7 IV comparator](https://github.com/ArcaneLantern/a7iv-open-gate-test/blob/493eebae63fe5abe3fc03868a86ba4bf87e07faa/windows/tools/camera_tests/CT1_usb_first_contact/ct1_compare.py)

The drive calculator harness constructs the control and parameter objects from the image and runs the calculator for each mode. The selector associates a mode with processing records. The movie-size harness executes the setup function against zeroed state and skips external calls. These are three separate observations. A mode ID, scaler rectangle and encoder size can agree while the allocation supplying the encoder is too small. [Drive calculator](https://github.com/ArcaneLantern/fx6-open-gate-test/blob/6259cd107eaf7817c3550ef656e48bcc2a24b031/windows/tools/modding/fx6/emu_drvparam.py) · [Movie size harness](https://github.com/ArcaneLantern/fx6-open-gate-test/blob/6259cd107eaf7817c3550ef656e48bcc2a24b031/windows/tools/modding/fx6/emu_size_table.py) · [Selector](https://github.com/ArcaneLantern/fx6-open-gate-test/blob/6259cd107eaf7817c3550ef656e48bcc2a24b031/windows/tools/modding/fx6/emu_record_selector.py)

## FX6 6.02: locating the repeat

Tester 2 reported an XAVC-I 3840 × 2560 recording whose last 256 rows repeated the first 256. The measured boundary and stock allocation agree exactly: 13,271,040 bytes / 2,304 rows = 5,760 bytes per row, or 1.5 bytes per output pixel. At that rate 2,560 rows require 14,745,600 bytes. The upstream notes report a match between all 1,147 stock unit records in a tester dump and the configuration file. The builder checks the parent allocation, unit keys, sizes and counts. After changing the memory layout the tester reported distinct image rows and a 3:2 MXF at 23.98p. Together these observations support a capacity limit for that recording configuration. The per-pixel rate is inferred from the boundary. Tester 1's XAVC-L runs included a recording failure and camera lockup. A successful result on one path cannot validate the other. This review checked source and arithmetic; the original clips and dumps were not independently measured here. [Physical-test matrix and memory accounting](https://github.com/ArcaneLantern/fx6-open-gate-test/blob/6259cd107eaf7817c3550ef656e48bcc2a24b031/PORT_NOTES.md) · [Builder checks](https://github.com/ArcaneLantern/fx6-open-gate-test/blob/6259cd107eaf7817c3550ef656e48bcc2a24b031/windows/tools/modding/fx6/build_dmm_fx6.py)

The FX6 Unicorn harness executes the coprocessor allocator's setup, parser and open/free handlers on a real configuration stream. Requests and workspace are supplied by the harness, external calls are stubbed, and the parser self-check compares its output with an independent file parser. It tests what the allocator would do for a supplied sequence. The sequence used by a particular live mode requires separate evidence. FX3 QEMU runs extracted VDF display-calculation leaf functions from a hash-identified image and compares every output rectangle with Unicorn. Agreement validates the arithmetic on those inputs; neither emulator measures sensor timing or recorded field of view. We inspected both harnesses without executing camera software. [Allocator harness](https://github.com/ArcaneLantern/fx6-open-gate-test/blob/6259cd107eaf7817c3550ef656e48bcc2a24b031/windows/tools/modding/fx6/emu_dmm_server.py) · [Independent parser](https://github.com/ArcaneLantern/fx6-open-gate-test/blob/6259cd107eaf7817c3550ef656e48bcc2a24b031/windows/tools/modding/fx6/parse_dmmcfg.py) · [FX3 QEMU comparison](https://github.com/ArcaneLantern/fx3-open-gate-test/blob/e3899b5995a347a340dbb25e0c14dc911a839448/windows/tools/modding/fx3/lcd_fx3_qemu.py)

## Offline Canon capacity control

Run from the repository root:

```python
import json
from pathlib import Path

clips = json.loads(Path("reports/stage13-ctmd.json").read_text())["clips"]
for clip, record in clips.items():
    width, height = record["iad1"][:2]
    print(clip, width, height, width * height * 12 // 8)
```

For clips 1, 2 and 8 this gives 53,488,896, 28,290,384 and 53,488,896 bytes respectively. These are conditional single-plane, densely packed 12-bit budgets calculated from actual mosaic dimensions, not measured buffer allocations or compressed frame sizes. Under the same assumption an 8,224 × 5,480 diagnostic surface would require 67,601,280 bytes, a difference of 14,112,384 bytes from the Full Frame control. That taller mosaic is hypothetical. Padding, packing, parallel planes, tiling or streaming could invalidate a single-buffer comparison. No Canon repeat boundary or capacity shortfall was observed.

## Canon hypotheses and discriminating evidence

1. **Sensor window changes with mode.** A receiver trace showing the same active rows and physical row interval in both stock modes would falsify a smaller transmitted window as the cause of their different heights. A register shadow alone describes a request.
2. **A digital stage selects a shorter region.** Match a producer frame to its consumer by frame identity, route, pixel format, active rectangle and stride. A trace with the reduced active window already present at sensor output would falsify downstream cropping as the sole cause.
3. **An allocation limits a taller processed frame.** Compare actual accessible capacity with the consumer's last required byte for the same surface and lifetime. Adequate capacity for every plane and correct distinct content through the last row would falsify this explanation for that surface. Encoded height alone cannot test it.

Magic Lantern adtg_gui can observe configuration requests on supported cameras. EDMAC dimensions describe transfers whose source, units and packing must be identified separately. Multiple transfers may contribute to a frame. No R5 C VIDEO 1.1.3.1 route map or representative executable is available here. Static table matching and firmware-function emulation require a provenance-checked image, load map and known stock inputs. File-side geometry and capacity accounting can already run offline. [Canon diagnostics](stage14.md) · [Original Canon measurements](stage13.md)

**Highest-value next experiment:** obtain an existing, annotated pair of stock FF/S35 traces from the same R5 C VIDEO build. Reconstruct one frame per mode across the receiver and the surface feeding RAW, recording active row intervals, per-plane stride, accessible capacity and consumer rectangle. Compare these with the recorded mosaics. The earliest verified difference localizes the change between two observations. If only the downstream surface is known, localization remains open. No Sony register, address or patch is used in this comparison.
