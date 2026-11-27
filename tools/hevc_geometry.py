"""Audit first HEVC configuration for 4:2:2, using FFmpeg trace + decoded frame."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess


def run(args):
    return subprocess.run(args,capture_output=True,text=True,check=True)


def mp4_config(stream):
    # ffprobe emits 16-byte hexdump rows for the selected sample entry.
    raw = bytearray()
    for line in stream.get("extradata","").splitlines():
        if ":" in line:
            raw.extend(bytes.fromhex(line.split(":",1)[1].strip().split("  ",1)[0]))
    if len(raw)<23 or raw[0]!=1:
        raise ValueError("Missing HEVCDecoderConfigurationRecord")
    arrays={}
    pos=23
    for _ in range(raw[22]):
        if pos+3>len(raw):
            raise ValueError("Truncated hvcC array")
        kind=raw[pos]&63
        count=int.from_bytes(raw[pos+1:pos+3],"big")
        pos+=3
        for _ in range(count):
            size=int.from_bytes(raw[pos:pos+2],"big")
            if size<2 or pos+2+size>len(raw) or ((raw[pos+2]>>1)&63)!=kind:
                raise ValueError("Invalid hvcC NAL length/type")
            pos+=2+size
        arrays[kind]=arrays.get(kind,0)+count
    if pos!=len(raw):
        raise ValueError("Unexpected hvcC tail")
    return dict(array_counts=arrays,level_idc=raw[12],tier=(raw[1]>>5)&1,
                profile_idc=raw[1]&31,length_size=1+(raw[21]&3))


def inspect(path):
    probe=run(["ffprobe","-v","error","-select_streams","v:0","-show_streams",
               "-read_intervals","%+#1","-show_packets","-of","json",str(path)])
    metadata=json.loads(probe.stdout)
    stream=metadata["streams"][0]
    if stream["codec_name"]!="hevc":
        raise ValueError("HEVC input required")
    config=None
    if stream.get("codec_tag_string") in ("hvc1","hev1"):
        record=run(["ffprobe","-v","quiet","-select_streams","v:0","-show_entries","stream=extradata","-show_data","-of","json",str(path)])
        config=mp4_config(json.loads(record.stdout)["streams"][0])
    trace=run(["ffmpeg","-hide_banner","-i",str(path),"-map","0:v:0","-frames:v","1",
               "-c:v","copy","-bsf:v","trace_headers","-f","null","-"]).stderr
    fields={}
    for key,value in re.findall(r"\]\s+\d+\s+(\w+)\s+[01]+\s+=\s+(-?\d+)",trace):
        fields.setdefault(key,int(value))
    if fields["chroma_format_idc"]!=2:
        raise ValueError("4:2:2 input required")
    minimum=1<<(3+fields["log2_min_luma_coding_block_size_minus3"])
    ctu=minimum<<fields["log2_diff_max_min_luma_coding_block_size"]
    w,h=(fields["pic_"+axis+"_in_luma_samples"] for axis in ("width","height"))
    def crop(side):
        return fields.get("conf_win_"+side+"_offset",0)
    visible=[w-2*(crop("left")+crop("right")),h-crop("top")-crop("bottom")]
    decoded=run(["ffmpeg","-hide_banner","-i",str(path),"-map","0:v:0","-vf","showinfo",
                 "-frames:v","1","-f","null","-"]).stderr
    match=re.search(r"\bn:\s*0\b.*?\bs:(\d+)x(\d+)",decoded)
    if not match or visible!=list(map(int,match.groups())):
        raise ValueError("Decoder geometry differs from first SPS")
    if w%minimum or h%minimum:
        raise ValueError("SPS geometry violates minimum block alignment")
    if config and config["level_idc"]!=fields["general_level_idc"]:
        raise ValueError("hvcC and first parameter set disagree on level")
    keys=("codec_tag_string","profile","level","pix_fmt","sample_aspect_ratio","display_aspect_ratio",
          "time_base","r_frame_rate","color_range","color_space","color_transfer","color_primaries","extradata_size")
    with path.open("rb") as f:
        digest=hashlib.file_digest(f,"sha256").hexdigest()
    return dict(file=path.name,sha256=digest,stream={k:stream.get(k) for k in keys},
                syntax={k:v for k,v in fields.items() if k.startswith(("general_","conf_win_","bit_depth_","vui_"))},
                hvcc=config,coded=[w,h],decoded=visible,min_cb=minimum,ctu=ctu,
                target_minimum_coded_height=((2732+minimum-1)//minimum)*minimum,
                first_packet=metadata.get("packets",[])[:1])


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files",type=Path,nargs="+")
    print(json.dumps([inspect(path) for path in parser.parse_args().files],indent=2))
