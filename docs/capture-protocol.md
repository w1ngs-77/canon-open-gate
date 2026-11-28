# Record two stock EOS R5 C MP4 controls

Canon lists both modes in the Full Frame MP4 table and gives an effective image of 8192 × 4320 for DCI 4K. This makes the pair suitable for a field-of-view comparison. [Frame rates and formats](https://gdlp01.c-wss.com/gds/5/0300043545/06/eosr5c-aug7-video-en.pdf) · [Image sensor specifications](https://global.canon/ja/c-museum/wp-content/uploads/2023/03/cesc900-2_en.pdf)

1. Note the camera model, installed firmware and lens. Mount the camera on a tripod. Place distinct markers at the top, bottom and sides of the frame and fine detail at the centre. Lock focal length, manual focus, exposure and white balance. Disable Digital IS, the digital teleconverter and lens stabilization. Optionally take a 3:2 still from the same position as an optical reference.
2. In VIDEO → Recording/Media Setup, choose Full Frame, normal recording and MP4 (HEVC) YCC422 10 bit as the main format. Use the same rate for both clips, either 59.94 Hz / 23.98P or 24.00 Hz / 24.00P. Use a supported card with space for 8K. Select one Canon Log 3 Custom Picture, write down its exact Gamma/Color Space setting and disable any baked-in Look File. Keep lens corrections identical.
3. Under Main Resolution/Bit Rate, select 8192 × 4320. Photograph the status screen showing the mode, resolution and rate, and the CP screen showing the gamma. Record 5–10 seconds. Change only the resolution to 4096 × 2160, recheck the settings and repeat. If a combination is unavailable, save a photo of the screen and note the firmware version.
4. Copy both original main MP4s directly from the card, preserving filenames. Include any XML and label settings photos with the corresponding clip name. Avoid proxies, editor exports and messaging apps that transcode video. Compare SHA-256 hashes on the card and after copying. The settings record identifies the selected CP. VUI fields alone cannot identify Canon Log 3. [Canon recording configuration, Custom Picture and status screens](https://gdlp01.c-wss.com/gds/5/0300043545/08/eosr5c-aug9-video-en.pdf)

From the repository root, substitute the actual paths:

```sh
sha256sum /path/to/8K.MP4 /path/to/4K.MP4
python tools/hevc_geometry.py /path/to/8K.MP4 /path/to/4K.MP4 > pair.json
```

Compare coded and decoded dimensions, hvcC, profile, level, window fields and block size. If they disagree, save the full VPS/SPS/PPS trace from FFmpeg trace_headers and the stream and tag listing from ffprobe. Check frame rate and PTS intervals over each entire clip. Downsample 8K to 4K and compare all four marker positions. Matching fields of view provide a control for future tests. Both stock modes use an effective image height of 4320.

[Stage 8](stage8.md) describes a separate series of menu exports for studying Sensor Mode selection. Those exports are optional for the MP4 pair.
