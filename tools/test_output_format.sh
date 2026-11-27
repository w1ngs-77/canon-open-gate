#!/bin/sh
# Generate one second of square-pixel software test imagery; refuse overwrite.
set -eu
out=${1:?supply a new .mp4 path}
ffmpeg -hide_banner -loglevel error -nostdin -n -f lavfi \
  -i 'testsrc2=size=4096x2732:rate=24,format=yuv422p10le,setsar=1' \
  -frames:v 24 -an -c:v libx265 -profile:v main422-10 -preset ultrafast \
  -x265-params 'pools=2:frame-threads=1:log-level=error' -tag:v hvc1 \
  -movflags +faststart -f mp4 "$out"
ffprobe -v error -select_streams v:0 -count_frames \
  -show_entries stream=codec_name,codec_tag_string,profile,level,width,height,pix_fmt,sample_aspect_ratio,r_frame_rate,avg_frame_rate,duration,nb_read_frames \
  -of json "$out"
ffmpeg -v error -xerror -i "$out" -map 0:v:0 -f null -
