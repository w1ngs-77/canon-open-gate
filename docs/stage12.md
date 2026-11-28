# Limits of observable geometry in R5 C CRM files

Starting commit: 4175c72. This experiment tested whether the static Canon SensorInfo tag or per-frame CTMD track independently identifies the physical sensor window. Three byte ranges from the media payload of DSI Pictures’ original clip had not been inspected. Stage 5 used only the first MiB. The [source publication by Steve Chan](https://www.youtube.com/watch?v=iTkVVL3d4Ss), file ID and prefix hash were checked against reports/stage5-crm.json. HTTP 206 responses returned the exact ranges requested from a file of 6585204652 bytes. MakerNote 0x0007 in the file’s CMT3 reports Firmware Version 1.0.0.1. Applicability to 1.1.3.1 was not tested separately.

**Static data.** The TIFF in CMT3 contains tag 0x00E0 of type SHORT[17]. The first word is 34 (byte length). All subsequent words are zero. ExifTool independently returned zero for SensorWidth, SensorHeight and the starting borders. This tag supplies no physical ROI coordinates. The type-0 IAD1 block at offset 19251 contains two inclusive rectangles: (16,8)–(8207,4327) and (0,0)–(8223,4335). The first describes the visible 8192×4320 region. The second spans the entire 8224×4336 surface encoded according to CMP1. This confirms internal agreement between two file structures. It does not identify the full still-sensor coordinate system, the presence of additional rows upstream of the ISP or the point of vertical cropping. Rawler calls the second group sensor_x/y_start/end but uses the first group for CRM active_area. [IAD1 parser](https://github.com/dnglab/dnglab/blob/4c64720653976343479a883bfd1e6066151ac093/rawler/src/formats/bmff/ext_cr3/iad1.rs) · [Desktop consumer](https://github.com/dnglab/dnglab/blob/4c64720653976343479a883bfd1e6066151ac093/rawler/src/decoders/cr3.rs)

**Per-frame check.** The stsd/stsc/stsz/co64 tables identify the CTMD track, with 1224 samples of 17050 bytes and 24 samples per chunk. Samples 0, 612 and 1223 contain record types 1–12. SHA-256 comparisons showed differences for types 1 and 12. The other ten types, including type 9, were identical across these samples. The type-9 MakerNotes contain four tags: 0x4015, 0x4033, 0x402e and 0x4045. Comparison with ExifTool suggests a possible relationship to lens correction. Some assignments derive from the R5 Mark II. The consumer of these tags on R5 C is unknown. The remaining opaque records have not been shown to exclude ROI information. Within one unchanged mode, neither constancy nor variation identifies a Sensor Mode field. [ExifTool Canon.pm](https://github.com/exiftool/exiftool/blob/3d7a0538324e9b04aa8930201b007009491321d2/lib/Image/ExifTool/Canon.pm)

ffprobe read a local sparse file containing the original moov and the three genuine packets at their original offsets. Stream 6 matched on pos, size and SHA-256 for all three samples. Unpopulated regions provided no observations. Git contains only the results and analyzer. The script deliberately checks the hash of this particular prefix. Static offsets for another clip must be derived from that clip’s structure.

## Reproduce on a computer

```sh
d=$(mktemp -d)
url='https://drive.usercontent.google.com/download?export=download&confirm=t&id=1Ky9ikUQOfsB2B1EWXAIdSLJhwMQfRCTb'
curl -fsSL --range 0-1048575 --max-filesize 1048576 "$url" -o "$d/prefix"
while read -r frame span; do
  curl -fsSL --range "$span" --max-filesize 17050 "$url" -o "$d/$frame.ctmd" || exit 1
done <<'RANGES'
0 130781996-130799045
612 3358235048-3358252097
1223 6585187602-6585204651
RANGES
python tools/inspect_reference_ctmd.py "$d" > "$d/result.json"
diff reports/stage12-reference.json "$d/result.json"
```

## Remaining unknowns

The current ML dev, cbasic_examples main, d8_oracle main and qemu-eos-v4.2.1 branches matched the revisions already catalogued. An additional check of the three FPS getters in the R5.152 port found that all return the constant 1. Their read operations are commented out. This implementation supplies no measured timing even for this R5 firmware. [ML source](https://github.com/reticulatedpines/magiclantern_simplified/blob/142472e95054d73640f50789ac0fd66325499d82/platform/R5.152/fps-engio_per_cam.c)

This meets criterion D in a limited sense. Three original per-frame packets were obtained and independently verified, providing a reference for later mode-change tests. Criteria A–C remain unmet. The project needs either an authorized VIDEO 1.1.3.1 executable module with its load map or an observation of the applied window before the ISP. For the verified metadata track, the most informative next input would be a pair of stock Full Frame and Super 35 CRM files from one R5 C running 1.1.3.1 with the same frame rate, scene and optics. Their output RAW rasters also differ. Comparing CTMD/CMT3/IAD1 can narrow the candidates for mode metadata. Definitively distinguishing an output profile ID from the applied sensor window requires an independent trace or a code consumer. Repeating the same FIR block analysis requires new input to be informative.
