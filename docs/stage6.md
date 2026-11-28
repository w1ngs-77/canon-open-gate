# Stage 6 · 4K Canon Log 3 priority · 26 November 2026

The objective changed for the first time after ec44866. The primary target is internal card recording at 4096×2732, 24000/1001 or 24p, Canon Log 3 and 10-bit YCbCr 4:2:2. The fallback raster is 3840×2560. 8K RAW remains a diagnostic goal. Result D establishes a testable lower codec-level bound for both geometries and a documented reason to pursue HEVC on the R5 C.

## A. Sensor input

Stills use 8192×5464. Three original CRM files confirm 8192×4320 video and an 8224×4336 mosaic (stage 5). The proposed 8224×5480 mosaic remains hypothetical. Documented still bursts and rolling-shutter measurements do not establish continuous full-height video. Both paths require a suitable window profile, ADC timing, calibration and delivery of the full height to memory. A future test could compare stills and frames of a fixed target with the same lens, focus and camera position, disabling digital stabilization and distortion correction. Look for additional vertical detail at the same horizontal coverage and check for repeated frames and duplicated lines. This is a criterion for future footage. No hardware test was performed.

## B. Downsampling

Canon's Image Sensor table maps effective areas of 8192×4320 to 4096×2160 output and 7680×4320 to 3840×2160 in Full Frame. Halving the full still geometry gives exactly 4096×2732, approximately 3:2 (4096/2732≈1.4993). Exact 3:2 at 3840×2560 can retain full width but needs fractional scaling and a decision on the few nominal still lines affected or on subpixel resampling. Reusing the stock UHD window of 7680 pixels would lose width. ISP input height, demosaicing, line memory, DMA stride, AF and LUT compatibility, and intermediate surface heights remain unknown. Reducing output size leaves the upstream workload. A hard height limit or system buffers tied to the stock window would rule out simple reuse of the profile. [Canon, pp. 235–236, Image Sensor](https://global.canon/ja/c-museum/wp-content/uploads/2023/03/cesc900-2_en.pdf)

## C. Encoding and recording

Canon's Quick Start MP4 (HEVC) 10-bit 4:2:2 table includes 8192×4320 up to 30p and stock 4K. XF-AVC 4:2:2 10-bit modes reach 4096×2160 in MXF. HEVC uses MP4 and Long GOP. HEVC is preferable because the R5 C already combines a larger frame area with the desired subsampling. No document confirms arbitrary heights between stock profiles. [Canon Quick Start, MP4 section](https://www.usa.canon.com/bin/canon/downloadasset?path=%2Fcontent%2Fdam%2Fcanon-assets%2Fproduct-assets%2FCameras%2Fcinema-eos-cameras%2Fcinema-eos%2Feos-r5-c%2Fresources%2FEOS_R5_C_Quick-Start_Guide_Video.pdf)

The script reads the FFmpeg n7.1 H.264 and H.265 tables. For progressive AVC it checks the number of 16×16 macroblocks rounded up and the macroblock rate. For HEVC it checks the minimum luma sample count implied by output area and the sample rate. For both target sizes and both frame rates these two constraints give a lower bound of Level 6.0. Level 5.2 allows at most 36864 AVC macroblocks or 8912896 HEVC samples. 4096×2732 requires 43776 macroblocks or 11190272 samples, and 3840×2560 requires 38400 or 9830400 respectively. AVC needs a 2736-line macroblock grid for 2732 visible lines and a corresponding crop. This does not determine Canon memory stride. For HEVC, check coded picture dimensions and the conformance window in the SPS. The visible raster alone cannot determine the stored surface. Both widths meet the even-width requirement for 4:2:2. Frame area alone cannot establish compatibility with profile, tier, bitrate, CPB/DPB, slice count, GOP, MXF descriptor or card class.

Table sources: [H.264](https://github.com/FFmpeg/FFmpeg/blob/n7.1/libavcodec/h264_levels.c) and [HEVC](https://github.com/FFmpeg/FFmpeg/blob/n7.1/libavcodec/h265_profile_level.c). For 10-bit 4:2:2 HEVC inspect range extensions and profile constraints. A Main 10 label alone is insufficient. For AVC check High 4:2:2, chroma_format_idc=2 and bit_depth_minus8=2. For MP4 compare hvcC/SPS, sample entry, pasp/clap when present, sample durations and a decoded frame. For MXF check the picture descriptor, stored/sampled/display sizes, component depth and AVC stream. VUI primaries, transfer and matrix describe only part of the signal. Gamut and bit depth cannot identify Canon Log 3. Verify Custom Picture/camera metadata or a known test chart at controlled exposure. A monitoring LUT also cannot establish recorded gamma.

## Reference originals and code

Canon documents R6 Mark III 6912×4608, 3:2, XF-HEVC S 10-bit 4:2:2 or 4:2:0, including 24.00 and 23.98. Jason Pischke specifies 24p, XF-HEVC Long GOP and CLog2, but the description does not link a camera-original MP4. A DSI Pictures folder for a different test contains four CRM files. Ollie Kenchington's R5 C files linked to a disabled Dropbox folder, and Photography Blog returned 403. At this stage we lack a bitstream comparison of original R6 III and R5 C video, measured SAR, VUI, SPS profile/level, PTS and decoded height for those clips. Platform transcodes were excluded. [Canon R6 III](https://cam.start.canon/en/C022/manual/html/UG-04_Shooting_0090.html) · [Pischke](https://www.youtube.com/watch?v=oQvVeYE63YU) · [DSI](https://www.youtube.com/watch?v=g4IU6wXd5W4) · [Kenchington](https://www.youtube.com/watch?v=9XKUqI9frB8)

A search for new public VSD18, Cinema EOS and DIGIC X results found no decoded 1.1.3.1 module, test vector or documented interface for arbitrary sensor areas. Named Sensor Mode and format selections limit the combinations offered in the menu. They do not identify the addresses of internal consumers. Confidence is limited by public source coverage. We did not repeat signature or CRM checks.

## Reproduction

```sh
mkdir -p /tmp/og6
for f in h264_levels h265_profile_level; do
  curl -fsSL "https://raw.githubusercontent.com/FFmpeg/FFmpeg/n7.1/libavcodec/$f.c" -o "/tmp/og6/$f.c"
done
python tools/video_level_limits.py /tmp/og6
python -m unittest discover -s tests -p test_video_level_limits.py -v
```
The respective source SHA-256 hashes are 62eab700aee553c6438731af57cfbc656b5f69f6b0af93be6f14a8954a66f358 and 26156da1e7a27923e3558fc227b92caafb589fd84796d093030460c3635c3d67. See reports/stage6-levels.csv. The test checks eight target rows and area thresholds. Levels in the table are lower bounds calculated independently of video bitstreams.

## Decision and next experiment

| Path | Confirmed | Still to verify |
|---|---|---|
| 4K HEVC Log 3 | Stock downsampling, Log 3, 10-bit 4:2:2, MP4 and even 8K HEVC 4:2:2 | Full sensor height, 3:2 ISP input/output, valid encoder surface, recording profile and consistency of MP4/VUI/Custom Picture |
| 4K XF-AVC | Stock 4K 4:2:2 10-bit in MXF | Same sensor and ISP requirements. No stock AVC Level 6 example for the proposed area on this camera. |
| 8K RAW | Stock Bayer data, 12-bit CRM and measurable geometry | Full height, buffer and acceptable RAW encoder tiles. This path bypasses 4K scaling and Log/YUV conversion but requires higher recording throughput. |

First obtain a camera-original R5 C 4K/8K HEVC 4:2:2 pair with identical Log 3 Custom Picture and an R6 III Open Gate 4:2:2 clip. Retain the hash, firmware version and settings for each. Run ffprobe -show_streams -show_frames and ffmpeg -c:v copy -bsf:v trace_headers. Compare SPS with decoded dimensions and test Resolve import without a LUT. This checks existing output profiles. Physical coverage requires a comparable capture with a still reference. A prototype still needs the stock readout descriptor linked to executable code. RAW remains the preferred diagnostic path if the full-height mosaic can be observed before the ISP. HEVC Log 3 remains the final target. No hardware actions were performed.
