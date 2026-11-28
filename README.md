# Canon EOS R5 C full-sensor 3:2 video research

Can the R5 C record the vertical field of view of an 8192 × 5464 still at 24 fps? The target is a 4096 × 2732 MP4 with Canon Log 3, 10-bit 4:2:2 HEVC. Full-height Cinema RAW Light is a secondary diagnostic target. This repository contains offline analysis tools, file hashes and research findings. There is no working camera patch.

The comparison of [original Full Frame and Super 35 recordings](docs/stage13.md) shows that the recorded RAW mosaics already have reduced height. The point at which the extra rows disappear remains unknown. See [sensor and ISP diagnostics](docs/stage14.md) for the evidence needed to distinguish sensor readout from downstream cropping.

## Reproduce the initial analysis

The initial research snapshot is dated 26 November 2026. Start with the [findings](docs/research.md), [feasibility calculations](docs/open-gate-feasibility.md), [firmware inventory](docs/firmware.md), [camera comparison](docs/architecture.md) and [risks and prerequisites](docs/risks.md). Canon firmware and third-party executables are kept outside the repository.

Run these commands from the repository root with Python 3 and the standard library:

```sh
python3 tools/budget.py
python3 tools/inspect_pair.py samples/before.bin samples/after.bin
python3 tools/archive.py ../originals/*.zip
python3 tools/inspect_pair.py ../originals/c400-1051.fir ../originals/c400-later.fir
python3 tools/projects.py
```

Only the last command contacts GitHub to check current branches. For the C400 comparison, extract VUA6.FIR and VUA9.FIR from their respective ZIP archives into a separate directory using the filenames shown above. The two 13-byte binary fixtures in `samples/` contain 8192 × 4320 and 8192 × 5464 at offset 9. They check the search procedure. Comparing real files requires roughly their combined size in memory plus Python overhead.

```sh
python3 -m unittest discover -s tests -v
python3 tools/fir_layout.py ../originals/r5c.zip
python3 tools/fir_layout.py --compare ../originals/c400-1031.zip ../originals/c400-1051.zip
```

## Research stages

- [2. Firmware archive provenance and binary layouts](docs/stage2.md)
- [3. Signature verification and limits of executable extraction](docs/stage3.md)
- [4. DIGIC X ports, R5 C software components and scan time](docs/stage4.md)
- [5. Geometry in original CRM files](docs/stage5.md)
- [6. 4K Canon Log 3 and codec limits](docs/stage6.md)
- [7. HEVC stream controls and test plan](docs/stage7.md)
- [8. Sensor mode interfaces and capture protocol](docs/stage8.md)
- [9. Comparing VIDEO settings exports](docs/stage9.md)
- [10. Public settings files and owner controls](docs/stage10.md)
- [11. Remote interfaces and software encoding](docs/stage11.md)
- [12. Reference firmware and video-path evidence](docs/stage12.md)
- [13. Full Frame and Super 35 RAW comparison](docs/stage13.md)
- [14. Observing sensor output and ISP input](docs/stage14.md)
