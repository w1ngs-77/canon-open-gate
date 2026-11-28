# Full Frame and Super 35 in original EOS R5 C clips

[Optyczne sample footage, files 1, 2 and 8](https://www.optyczne.pl/60.5-Inne_testy-_Canon_EOS_R5_C_-_test_trybu_filmowego_Podsumowanie_i_filmy_przyk%C5%82adowe.html). HTTP range requests retrieved the first 1048576 bytes and complete CTMD track of each CRM. The source labels the recordings RAW ST, HQ and LT, respectively. ExifTool identified Canon EOS R5 C and Firmware Version 1.0.0.1 in all three files. We did not obtain an original Super 35 clip of verifiable provenance from firmware 1.1.3.1. Sensor Mode assignments follow [Canon’s table of stock RAW modes](https://faq.canon.jp/app/answers/detail/a_id/103233/) and the recorded CRAW parameters. No menu photos from the shoot were available.

| Clip | Recording mode | CTMD frames | CMP1 mosaic | IAD1 visible region (inclusive) | IAD1 second rectangle |
|---|---|---:|---|---|---|
| 1 | Full Frame ST, 25p | 96 | 8224×4336 | (16,8)–(8207,4327) | (0,0)–(8223,4335) |
| 2 | Super 35 HQ, 25p | 72 | 5976×3156 | (12,8)–(5963,3147) | (0,0)–(5975,3155) |
| 8 | Full Frame LT, 50p | 144 | 8224×4336 | (16,8)–(8207,4327) | (0,0)–(8223,4335) |

In Super 35, both rectangles are relative to the origin of the smaller mosaic. Both modes exclude eight rows at the top and eight at the bottom. This layout does not locate row 0 on the full-frame sensor. ExifTool read zero for the SensorInfo Width, Height and four Border fields in each prefix. tools/crm_header.py independently checked the CMP1 dimensions and 12-bit depth.

## Comparing all 312 packets

Each packet is 17050 bytes and contains types 1–12. Every packet’s position and SHA-256 matched an independent ffprobe extraction from a sparse copy containing the prefix and real CTMD chunks at their original positions. Unpopulated regions were never decoded as pictures. The numbers of distinct whole records of types 1/9/12 were 5/16/49 in clip 1, 4/10/49 in clip 2 and 4/9/81 in clip 8. Thus type 9 can vary during a stock recording without a Sensor Mode change. Types 2, 10 and 11 were byte-identical across the entire sample. No whole-record type yielded one shared hash for all Full Frame packets and a distinct shared hash for Super 35.

A less restrictive byte-level filter retained 706 positions. Each was constant within individual recordings, matched across both Full Frame clips and differed in Super 35. Of these, 687 belong to type 12, which has no definition in the cited ExifTool table. The JSON records the exact offsets relative to the start of each record. These are candidates for independent testing. The sample contains only one Super 35 clip. Clips 1 and 2 also differ in RAW quality (ST/HQ), focal length (24/67 mm), ISO (100/800) and shutter speed (1/200 and 1/160). No individual byte has been reliably associated with Sensor Mode independently of these settings.

* [FFmpeg mov.c, 73de978](https://github.com/FFmpeg/FFmpeg/blob/73de9781b6319e0051249b73e7d9b4c09451edf2/libavformat/mov.c) uses stsc, stsz and co64 to locate samples. Agreement with the demuxer validates the extraction boundaries.
* [ExifTool Canon.pm, 3d7a053](https://github.com/exiftool/exiftool/blob/3d7a0538324e9b04aa8930201b007009491321d2/lib/Image/ExifTool/Canon.pm) identifies type 1 as time, type 4 as FocalInfo, type 5 as ExposureInfo and type 9 as the ExifInfo9 wrapper. Block tag 0x927c identifies a Canon MakerNote. These meanings come from the decoder. A group name alone cannot establish hardware semantics for opaque fields on R5 C.
* [dnglab coordinate parser](https://github.com/dnglab/dnglab/blob/4c64720653976343479a883bfd1e6066151ac093/rawler/src/formats/bmff/ext_cr3/iad1.rs) reads two rectangles from small IAD1. The [CRM decoder](https://github.com/dnglab/dnglab/blob/4c64720653976343479a883bfd1e6066151ac093/rawler/src/decoders/cr3.rs) derives active_area from the first. A desktop decoder’s use of the field does not locate the operation inside the camera.

## Indirect test using rolling-shutter timing

[Optyczne’s Rolling shutter measurements](https://www.optyczne.pl/60.4-Inne_testy-_Canon_EOS_R5_C_-_test_trybu_filmowego.html) give 13.9 ms for RAW 8K 25p and 10.1 ms for RAW 5.9K 25p. These are external measurements of the modes. No such timestamps were extracted from the three CRM files. The ratio 10.1/13.9 ≈ 0.727 matches 3140/4320 ≈ 0.727 within rounding. Both a smaller readout window and full sequential readout followed by selection of the central 3140 rows would reduce the interval between the outermost **visible** rows. The measurements cannot distinguish these implementations. They also do not measure the physical number of rows read or the maximum frame rate for 5464 rows.

## Reproduction

Run from the project root with Python 3.10+. The first run downloads only the public byte ranges. The second uses local copies.

```sh
python tools/compare_optyczne_ctmd.py /tmp/optyczne-crm --fetch > /tmp/optyczne.json
diff reports/stage13-ctmd.json /tmp/optyczne.json
python tools/compare_optyczne_ctmd.py /tmp/optyczne-crm > /tmp/optyczne-offline.json
cmp /tmp/optyczne.json /tmp/optyczne-offline.json
```

The analyzer targets the observed structure of these three clips. Git contains the code and numerical results. Footage and personal metadata fields are excluded.

**Next discriminating experiment.** Obtain an existing trace tied to R5 C VIDEO 1.1.3.1 in two stock modes, showing the number of rows actually transmitted at the sensor-to-ISP boundary before any crop, synchronized with the first RAW buffer descriptor. If full height is present at that boundary and absent in the recording, the restriction lies downstream. If the sensor already delivers a reduced active raster, that localizes window selection for the stock mode. Full-height 24p capability would still require a separate test.
