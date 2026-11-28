# Stage 9. Testing Sensor Mode exports

**Status — awaiting real samples.** Starting commit 3cf7dbb. Neither the working directory nor the supplied files contained the FF1, FF2, S35_1, S35_2, FF3 series or a corresponding pair of original MP4s. The samples directory contains earlier test data. No R5 C export byte range has yet been measured. This stage included no further FIR investigation.

## One series from one camera

Use VIDEO and record the installed version. Choose a stock combination available in both modes: DCI 4096×2160, MP4 HEVC 4:2:2 10-bit, one frame rate (23.98P or 24.00P), and one Canon Log 3 Custom Picture. Before each export, check the actual selections on screen, including resolution, frame rate, IS and Gamma/Color Space. If the camera automatically changes other items and the settings cannot be matched, record those differences as confounding factors. [Source and rationale](stage8.md)

1. Using a new SD card or one without an earlier export in slot 2, save FF1 through System Setup → Transfer Menu/CP → Save → To SD Card. Copy the file to the FF1 folder on the computer, retaining its original name and relative path. Preserve the entire tree if the camera creates several files.
2. Without changing mode, **save FF2 again from the camera**. Select Super 35 and make independent saves S35_1 and S35_2. Return to Full Frame and save FF3. Immediately copy each save to its own folder, since the next save overwrites the file on the card. Record actual save times, preferably at unequal intervals, to help identify time-dependent changes. Do not load the exports back onto the camera.
3. Include a screen photo or a written record of the display readings for each label. Use a private directory outside Git. Check for network and personal information before any publication. The owner can perform the entire analysis locally. If clips exist, record their names, hashes and matching labels separately. Avoid recording clips between repetitions of a mode in the main series, to keep counters stable.
4. Match exported components by their original relative paths and analyze each complete set of five separately. Record any component appearing or disappearing as a separate structural observation.

## Running the comparison on a computer

In this example, `export` denotes the same on-card component in each save. Python 3.10+ is required, with no third-party dependencies. Run from the repository root:

```sh
python tools/sensor_mode.py --ff1 ../private/FF1/export --ff2 ../private/FF2/export \
  --s35_1 ../private/S35_1/export --s35_2 ../private/S35_2/export \
  --ff3 ../private/FF3/export > ../private/comparison.json
python -m unittest discover -s tests -v
```

Choose a separate, new output path. Shell redirection opens the output before Python starts. The analyzer opens inputs read-only. Its JSON includes lengths, SHA-256 hashes, format hints, offsets and counts. It omits strings and values taken from the saves.

## Interpreting the results

* The analyzer recognizes prefixes for ZIP, gzip, xz, SQLite, binary plist and XML with a declaration. A match suggests a parser to try. For recognized formats or unequal lengths, offset comparison stops. Unknown formats allow only a preliminary fixed-position comparison. Reordered records can invalidate it even when lengths match.
* Offsets are zero-based decimal with exclusive ends. FF1 and S35_1 define the initial difference. The mode_correlated class requires FF2 and FF3 to match FF1 and S35_2 to match S35_1. failed_holdout means an initial difference failed to repeat. repeat_noise means the first pair matched but repeats varied. constant means all five match. Separate counters show differences across all pairs within each mode before filtering.
* The four-byte prefix and suffix are tested as CRC32 and Adler32 checksums of the remaining bytes in both byte orders. Matches across all five inputs are reported separately. Other checksums, coarse timestamps, duplicated enums and dependent parameters can remain candidates. Repeat at a different time, log settings and use an independent control. Bytes alone cannot establish time semantics. Byte-level classification can also miss a stable bit next to a noisy bit within one byte.
* Components are limited to 16 MiB each. Output ranges are limited to the first 4096 runs, while total counts remain complete. When ranges_truncated is set, the report cannot supply an exhaustive offset list. Different paths to the same inode are rejected. Separate exports with identical content are allowed. The owner confirms provenance and independent saves.

## Evidence needed to test each hypothesis

| Hypothesis | Evidence that would change confidence |
|---|---|
| A. Menu identifier | A repeatable change across five saves would correlate the field with the named mode. Check the return transition and rule out settings that changed automatically. |
| B. Profile identifier | After the five saves, cross two Sensor Modes with two stock resolutions supported by both, holding other parameters fixed and repeating each combination. A field that follows resolution within one mode would falsify the simple Sensor Mode enum interpretation. Independence from resolution still allows a profile identifying a family of modes. |
| C. Table reference | Requires a structure decoder or a consumer of the field with a verified table mapping for this build. A number resembling an address is insufficient. |
| D. Readout geometry | Requires a consumer identified in this VIDEO version showing applied window coordinates and timing, or an independent synchronized sensor-boundary and input-buffer trace in at least two stock modes. Open Gate additionally requires useful image content over the full height in successive frames at the target rate. |

If an MP4 pair is available, run `python tools/hevc_geometry.py FF.MP4 S35.MP4` on copies. Compare SPS and decoded dimensions, hvcC, profile, level, window, color, frame rate and duration. Use FFmpeg trace_headers for VPS/SPS/PPS contents and ffprobe for tags and timed samples. Leave unknown Canon blocks unattributed. For equal rasters, compare peripheral markers on one stationary scene with fixed optics and focus and Digital IS off. This tests the field of view of the selected mode. Two MP4s alone cannot locate the crop.

## Preparation checks

Four new synthetic-byte tests cover the held-out FF3 return, checksum and unstable-field filtering, SHA-256, input preservation, bounds, unequal lengths, wrapper recognition, identical saves, repeated use of the same file and the report size limit. The full run passed nine tests and skipped one earlier signature test because R5C_ARCHIVE was unset. Fixtures are created in a temporary directory. A report of camera-specific candidates requires a real series.
