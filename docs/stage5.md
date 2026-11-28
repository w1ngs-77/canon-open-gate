# Stage 5 · 26 November 2026

Continuing from 4f3eefc, we verified the geometry of the recorded RAW image. The camera's internal sensor descriptor remains unidentified.

## Direct analysis of five CRM files

Three R5 C clips came from the author's links in the [DSI Pictures video by Steve Chan](https://www.youtube.com/watch?v=iTkVVL3d4Ss). Two C400 clips came from [Ben Fogarty's camera test](https://www.newsshooter.com/2024/10/13/camera-test-c400-vs-sony-venice-xocn-st-canon-raw-cinema-lite-st/). Each HTTP 206 response returned the first 1048576 bytes of the original with a complete moov box. The keys in reports/stage5-crm.json are the public Drive IDs from those publications. Hashes cover the prefixes only. We did not obtain or decode the complete image streams. We could not obtain a C400 6000×4000 original with verified authorship. We also consulted dnglab, ExifTool and canon_cr3.

| Originals | CRAW video track | CMP1 width and height | CMP1 tile size | Frame rate and sample counts | Compressed sample size from stsz |
|---|---|---|---|---|---|
| R5 C, 3 | 8192×4320 | 8224×4336 | 8224×4336 | 50p, 1224 / 1296 / 2136 | 5225496–5446056 bytes |
| C400, 2 | 6000×3164 | 6024×3184 | 6024×3184 | 50p, 1344 / 1608 | 4401808–4500184 bytes |

We followed moov/trak/mdia/minf/stbl/stsd/CRAW/CMP1 and found precision=12 in every entry. ffprobe independently parsed the same headers and confirmed dimensions and sample counts. The report also records audio, time and CTMD track IDs. We compared the CMP1 layout with [Canon CR3/CRX research](https://github.com/lclevy/canon_cr3) and checked active-area interpretation against [dnglab regression data](https://github.com/dnglab/dnglab/tree/4c64720653976343479a883bfd1e6066151ac093/rawler/data/testdata/rawdb/Canon). The R5 C record gives rawWidth/Height=8224×4336 and an 8192×4320 active area starting at (16,8). A separate ISO 100 R6 Mark III pair shows 6984×3688 with 6960×3672 active in normal mode and 6984×4656 with 6960×4640 active in Open Gate. Both start at (12,8). These are published decoder results on other files. We did not decode that pair ourselves. The decoder's reported bitDepth=16 does not establish CMP1 recording precision.

A test needs at least three independent checks: a decodable mosaic, the active rectangle and actual vertical field-of-view gain using a still as reference. Keeping the stock R5 C margins would predict 8224×5480 for 8192×5464 active pixels. Tile geometry and margins may change. These dimensions do not establish encoder limits. Canon Cinema RAW Development provides a second decoder. Version 2.14.0 lists support for C400 firmware 1.0.4.1. [Canon](https://sg.canon/en/support/0200767202)

## Reproduction

For any ID in the report, retrieve just the first MiB. The script expects the observed layout with a complete moov in that range. Frame rate and count describe the tables and do not establish recording continuity.
```sh
clip_id=1Ky9ikUQOfsB2B1EWXAIdSLJhwMQfRCTb
curl --fail --range 0-1048575 "https://drive.usercontent.google.com/download?export=download&confirm=t&id=$clip_id" -o "/tmp/$clip_id"
python tools/crm_header.py "/tmp/$clip_id"
```

## Code, sensor and experiment selection

| Goal | Evidence and missing information | Check and risk |
|---|---|---|
| A. Video Mode module | R5/R6 maps are public. No VSD18 executable bytes have been tied to the build and mode. | For an authorized existing image, verify provenance, hash, module map and evidence of the active Video OS. Photo Mode could be mistaken for Cinema EOS. |
| B. DIGIC X decoder | Stage 3 verified signatures. Clévy's published decoder needs the ROM of a supported DIGIC 8 model. | Obtain an independently verifiable input and reference output. Signature verification cannot establish decoding. |
| C. RAW geometry | The output file structure is verified. Its internal consumer is unknown. | Obtain stock C400 clips at 6000×3164 and 6000×4000 at matching frame rate and quality. Compare CMP1, tiles, stsz and the active area of the first decoded frame on a computer. Decoder scaling could be mistaken for extra coverage. |
| D. Sensor | 15.5 and 11.5 ms measure the interval between exposures of the outermost rows in two modes. Extrapolations to 19.6 and 20.0 ms share an assumption about line period. | The stock still-burst control below could test timing. A short burst cannot establish sustained Cinema RAW recording. |

Searching GitHub issues and PRs in four repositories for R5C/R5 C/VSD18 returned one match in magiclantern_simplified (“Update raw.c R5 DXO DR data”). d8_oracle, cbasic_examples and qemu-eos had no matches in this search. Public posts yielded no reproducible confirmation of an R5 C Cinema EOS dump. The search does not cover private development. Laurent Clévy's work and the reticulatedpines ports cover related models. No R5 C procedure was confirmed. Any future acquisition plan requires verified model, build and Video Mode attribution, a known list of reads, assessment of incidental writes, owner permission and separate approval. The stock test below requires no dump.

Frame periods at 24, 20 and 12p are 41.67, 50 and 83.33 ms. Subtracting rolling-shutter time does not establish the available DMA budget or transfer time. Vertical window, hardware profile, buffer and RAW encoder limits are unknown. Stock stills provide a 20p scenario. Canon notes the effect of buffer saturation on burst shooting. [Canon](https://www.usa.canon.com/shop/p/eos-r5-c) · [CineD](https://www.cined.com/canon-eos-r5-c-lab-test-rolling-shutter-dynamic-range-and-latitude/)

Preferred experiment D: first locate a complete R5 C electronic-shutter CR3 burst with an independent timer visible in frame. If none is available, separately agree on a stock capture of a stationary target with an optical timer using ordinary files on the card. Check each active rectangle, full field of view, interframe intervals and slowdown after buffer saturation. The 20p criterion is a sequence of unique full-height frames about 50 ms apart, with the actual burst duration reported. Interpret failure only after controlling shutter speed, power, lens and card. Success would not establish 24p or Cinema EOS recording of the same mosaic. We ran no hardware tests. Planning a stock control is reasonable. Experimental register writes, firmware installation and an unverified dumper remain unjustified.

## Questions for the community (unsent draft)

1. Has anyone identified a legitimately shareable module map specific to EOS R5 C 1.1.3.1 Cinema EOS Video Mode? What observable build or module identifier distinguishes it from Photo Mode?
2. Is there a publishable DIGIC X FIR input/output test vector with model, firmware version and independently verified output digest, distinct from signature verification?
3. Can an owner share unmodified C400 clips of a fixed scene recorded at 6000×3164 and 6000×4000, with the same lens, frame rate, RAW quality, firmware version and permission to analyse the files? A short clip per mode suffices.
4. Has anyone measured sustained full-height EOS R5 C electronic-shutter still capture with optical timing before and after buffer saturation, and can they share original frames and conditions?

Pending new inputs, we deferred repeated FIR signature checks, number-pair searches and speculative disassembly of the opaque payload. Confidence is high for the five header measurements. Extending the geometry to a future profile and inferring physical sensor behavior remain hypotheses.
