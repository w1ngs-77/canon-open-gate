# Stage 7 · HEVC geometry · 26 November 2026

Continuing from 5d5fe77, result D verifies how a stream describes a height that is not a multiple of the CTU size and how to check the first decoded frame independently. We could not obtain verifiable camera originals of the three requested modes. We performed no work on a device.

## New inputs

We checked the [official Canon EOS VR Utility page](https://app.ssw.imaging-saas.canon/app/en/vru.html). The RF5.2mm Original Clip is CRM. The two other Original Clip links lead to camera-original MP4 files, both identifying the Canon EOS R50 V. These clips independently test the analyzer. We downloaded bytes=0-8388607 of each file (HTTP 206, full sizes of 525980520 and 517537462 bytes for C043 and C039 respectively). reports/stage7-canon-controls.json contains the results and SHA-256 hashes of those prefixes.

| Field | Both R50 V originals |
|---|---|
| hvcC | 201 bytes, one NAL unit each of types 32/33/34 (VPS/SPS/PPS), four-byte length prefix |
| Profile/level | profile_idc 4, Range Extensions, High tier, Level 5.0 |
| Geometry | 3840×2160 in the SPS and first decoded frame, MinCb 8, CTU 32 |
| Stream | 4:2:2, 10-bit, hvc1, nominally 30000/1001, timescale 30000, first packet duration 1001 ticks |
| Color | ffprobe reports full range, bt709 matrix and unspecified primaries/transfer. MediaInfo also reports a BT.709 matrix. Gamma requires additional evidence. |

We read the model identifier with strings and checked codec and structure using ffprobe, FFmpeg trace_headers, direct parsing of hvcC arrays and an actual frame decode. We did not inspect packets and PTS stability across the entire clip. Both files contain additional data tracks. Their role in carrying Canon Log 3 information is unverified.

We decoded the A and B FFmpeg FATE streams (Main_422_10_A_RExt_Sony_1.bin and its B counterpart) from the [conformance suite](https://fate-suite.ffmpeg.org/hevc-conformance/) the same way. A has height 1080, CTU 64, MinCb 8 and zero window offsets. B has dimensions 2560×1600, MinCb 8 and CTU 64. This verifies a configuration with a partial final row of CTUs. Full results are in reports/stage7-controls.json. Remuxing A into MP4 exposed a potential first-frame comparison error. With an artificially specified rate and the default edit list, the first frame hash differed. With -use_editlist 0, input and output first-frame hashes matched (76debd80aca2c67ea3166dfbe4f143e91cc393f0be024ea223d12dc3f37271ff). When comparing originals, check PTS and content as well as frame index.

## Height constraint and its implications

Under [H.265 section 7.4.3.2.1](https://www.itu.int/rec/T-REC-H.265), SPS picture dimensions are multiples of MinCbSizeY. For 4:2:2 the vertical conformance-window unit is one luma line and the horizontal unit is two samples. The target height of 2732 is not divisible by 8. With MinCb 8 the smallest coded height is 2736, leaving 2732 visible lines after cropping four lines in total (e.g. bottom_offset=4). MinCb 16 also yields 2736. MinCb 32 gives 2752 with 20 lines cropped. With CTU 64, a surface allocated in whole CTUs could have 2752 lines even with an SPS height of 2736. This arithmetic cannot establish physical stride or allocated memory. These figures are conditional because MinCb has not been measured for the target R5 C mode. Stage 6's Level 6.0 remains the lower bound by area. 4096×2732 is exactly half the nominal still dimensions on each axis, approximately 3:2.

The tested hvc1/hvcC implementation carries parameter sets in ordinary MP4. A new profile must keep the SPS, sample-entry dimensions, track presentation, SAR/clean aperture when present, timing tables and gamma consistent. The standard container cannot establish that Canon's muxer will accept the profile. The R5 C's documented mode table maps each sensor mode to listed output dimensions, including 8K HEVC 4:2:2. We have found neither a fixed table in executable code nor a height limit between stock modes. Stock 8K establishes that the camera accepts its width and height together in that configuration. Independent selection of those parameters remains unverified.

## Search for originals and executable code

The [R6 III creator's example](https://www.youtube.com/watch?v=oQvVeYE63YU) describes 24p and CLog2. Its available transcode does not reveal the camera SPS. The [official mode list](https://cam.start.canon/en/C022/manual/html/UG-04_Shooting_0090.html) confirms 6912×4608 and 4:2:2 10-bit without specifying individual clip fields. An [R5 C sample collection](https://www.youtube.com/watch?v=9XKUqI9frB8) previously linked to a disabled Dropbox folder. We also checked [Hugh Hou's VR180 description](https://www.youtube.com/watch?v=2GW7nb47rB4), which describes RAW LT source files. The [Canon Quick Start guide](https://www.usa.canon.com/bin/canon/downloadasset?path=%2Fcontent%2Fdam%2Fcanon-assets%2Fproduct-assets%2FCameras%2Fcinema-eos-cameras%2Fcinema-eos%2Feos-r5-c%2Fresources%2FEOS_R5_C_Quick-Start_Guide_Video.pdf) confirms 8K HEVC 4:2:2 up to 30p. VPS/SPS/PPS, tier, crop, actual timing, color and differences from stock 4K remain unmeasured on this model.

Searching for VSD18, DIGIC X, Cinema EOS and window maps yielded no new route to executable code. We need an authorized R5 C 1.1.3.1 Video Mode module linked to a known build and address space, or an independently reproducible decoder input/output pair. Unsent question for the community: “Is there a shareable build-specific symbol map or verified module digest for the EOS R5 C 1.1.3.1 Cinema EOS video pipeline, and how was the Video Mode attribution validated?” Repeating FIR checks without new input has little value.

## Test sequence once evidence becomes available

| Stage | Required access | Acceptance criterion | Risk of a false conclusion |
|---|---|---|---|
| A. Window | A mode-specific sensor description and a sequence of original frames | Additional lines show new detail at the same width, with unique frames at 24000/1001 or 24 fps | Lens, correction or stabilization changes the optical field. A still burst ends when the buffer fills. |
| B. ISP input | Known bounds, stride and format of a captured surface, plus a pre-processing reference | Top and bottom remain visible in consecutive full buffers with no skipped lines | Padding, black rows or overflow may look like valid signal. |
| C. Scaler | Source and output for the same frame and the ISP configuration | A target confirms full field coverage and nominal coordinates halved to 4096×2732 | A fixed 4320-line crop precedes resizing, or the image stretches vertically. |
| D. Encoder | Output surface and a valid R5 C profile | Decoded 4096×2732, 4:2:2/10-bit, correct SPS crop, row size and level constraint | Padding lines enter the image or the encoder accepts only stock surfaces. |
| E. Recording | Original MP4, Custom Picture settings, test chart and fixed scene | SPS/hvcC agree with the decoded frame. A chart or associated metadata confirms CLog3. Check PTS/DTS, dropped frames, stability and field of view against a still. | Monitoring LUT, MP4 edit list or VUI may be misinterpreted as a sensor property. |

Both paths still lack the address and meaning of the window configuration and evidence that the full height reaches the ISP. RAW may expose part of the path before scaling but also needs support for a nonstandard height. None of these checks was run on hardware.

## Reproduction

From the project root, use Python 3.11+, ffmpeg and ffprobe with trace_headers support:
```sh
mkdir -p /tmp/og7
for sample in A B; do
  curl -fsSL "https://fate-suite.ffmpeg.org/hevc-conformance/Main_422_10_${sample}_RExt_Sony_1.bin" -o "/tmp/og7/$sample.bin"
done
for clip in A_0006C043H260222_211632NZ_CANON A_0006C039H251103_110330IM_CANON; do
  curl -fsSL --range 0-8388607 --max-filesize 8388608 "https://app.ssw.imaging-saas.canon/data/vr/$clip.MP4" -o "/tmp/og7/$clip.prefix"
done
python tools/hevc_geometry.py /tmp/og7/{A,B}.bin /tmp/og7/*.prefix
```
The analyzer checks the first video stream, uses the first available parameter set and frame, and requires 4:2:2. SHA-256 covers the entire file supplied locally, which may be a full original or a downloaded range. The reports contain no original binary clips.
