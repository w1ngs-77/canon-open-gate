# Testing zrav's method without an R5 C

Continuation of 8a8abe0. The target series from stage 9 is still missing. We obtained one public **EOS R5** control file published by its owner. It lets us test the decoder's structural assumptions on a real input. This sample cannot identify VIDEO Sensor Mode on the R5 C.

## Results from the files

We inspected zrav revision 7e46a145b875b51c057428ae2ae757c240a970b1. Its tree contains five files including the decoder source. The two CSD examples mentioned in the README are absent. We reviewed the source and ran only its reading functions locally. In zrav's model the header occupies 40 bytes, each record occupies 20 bytes, and the trailer occupies 4 bytes. The decoder extracts a 12-bit SID and four values from the record body. KNOWN_SIDS is empty. Comparison uses record ordinal and skips positions present in only one file. The experiment did not establish the meaning of the last four bytes. [Source at the tested revision](https://github.com/zrav/canon-camera-settings/blob/7e46a145b875b51c057428ae2ae757c240a970b1/decode_csd.py)

| Input | Result |
|---|---|
| Owner-published R5 CAMSET01.CSD | 394464 bytes. All 19721 records have an FF FF prefix. The header size field reads 315536, exactly 16 body bytes per record. The date is a valid calendar date, with zero remainder bytes. Upstream classifies 16978 records as empty and 2743 as active. |
| Negative control — decode_csd.py source, 9014 bytes | Upstream returned 448 active records for Python source text. The independent check failed six criteria, found matching prefixes in 0/448 records and reported a 10-byte remainder. |

Decoded settings from the control file are withheld. The [report](../reports/stage10-r5-photo-control.json) records the source SHA-256 and numeric features. [Author's page](https://www.kenrockwell.com/canon/eos-r/r5.htm) · [Original CSD](https://www.kenrockwell.com/canon/eos-r/images/r5/setups/2021-04-02/CAMSET01.CSD)

## Reproduction

Run from the project root using a new temporary directory:
```sh
d=$(mktemp -d)
git clone -q https://github.com/zrav/canon-camera-settings "$d/upstream"
git -C "$d/upstream" checkout -q 7e46a145b875b51c057428ae2ae757c240a970b1
curl -fLsS https://www.kenrockwell.com/canon/eos-r/images/r5/setups/2021-04-02/CAMSET01.CSD -o "$d/R5.CSD"
python tools/check_csd_layout.py "$d/R5.CSD" > "$d/report.json"
diff reports/stage10-r5-photo-control.json "$d/report.json"
python tools/check_csd_layout.py "$d/upstream/decode_csd.py"
PYTHONPATH="$d/upstream" python - "$d/R5.CSD" "$d/upstream/decode_csd.py" <<'PY'
from pathlib import Path
import sys
from decode_csd import parse_file, active_records
for name in sys.argv[1:]:
    records = parse_file(Path(name))["records"]
    print(len(records), len(active_records(records)))
PY
```

The script checks resemblance to one layout. It cannot identify model, provenance, SID meaning or authenticity. A mismatch leaves open a different VIDEO format. Once five saves arrive, match files by relative path and SHA-256 first. Apply sensor_mode.py from [stage 9](stage9.md) to each shared component and check_csd_layout.py to test the CSD hypothesis. If the checks pass, independently verify that positions and tags remain stable in held-out saves before attempting to decode individual records. Omit raw data, values, user paths and network settings from any shared report.

## Search for target inputs

Canon documents export through Transfer Menu/CP. A Canon Community owner specifically names PRIVATE for VIDEO and CAMSET01 for PHOTO. The sources checked did not yield a verifiable R5 C 1.1.3.1 archive of the PRIVATE directory. The folder name alone is insufficient because it can contain other data such as audio. A standalone Custom Picture file cannot substitute for the menu. [Canon Quick Start](https://www.usa.canon.com/bin/canon/downloadasset?path=%2Fcontent%2Fdam%2Fcanon-assets%2Fproduct-assets%2FCameras%2Fcinema-eos-cameras%2Fcinema-eos%2Feos-r5-c%2Fresources%2FEOS_R5_C_Quick-Start_Guide_Video.pdf) · [Owner discussion](https://community.usa.canon.com/t5/Professional-Video/Save-restore-VIDEO-settings-on-R5-C-to-SD-card/td-p/564247)

We excluded an EOSHD collection with accessible R5 C 8K/4K links based on the author's own account: all published videos were processed in Premiere with EOS VR Utility. We also checked the VR180Film description and an upscale example. Neither established the camera-original HEVC provenance needed for SPS comparison. There are no new R5 C HEVC measurements. [EOSHD author's note at the end of the first post](https://www.eoshd.com/comments/topic/62284-r5c-vr-test-footage-with-canon-52mm-28l-fisheye-vr-lens/) · [VR180Film](https://www.reddit.com/r/VR180Film/comments/1jkxl8v) · [Upscale example](https://www.michaelverdi.com/16k-upscale/)

The next experiment without our own camera is to [request five stock saves from another owner](owner-request.md). No owner has yet agreed. Even one original export would establish the contents of PRIVATE and allow testing the structural hypothesis. A labeled series is needed to test correlation with the mode. Connecting any field to the sensor window still requires independent evidence about its consumer in VIDEO. Firmware was not reanalyzed.
