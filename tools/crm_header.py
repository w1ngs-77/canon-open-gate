"""Inspect complete moov in first MiB of a Canon CRM, without reading mdat."""
import argparse
import hashlib
import json
from pathlib import Path
import struct
import subprocess


def boxes(data, start, end):
    while start < end:
        if end-start < 8:
            raise ValueError("Truncated box header")
        size, kind = struct.unpack_from(">I4s", data, start)
        if size < 8 or size > end-start:
            raise ValueError(f"Incomplete or unsupported box at {start}")
        yield kind, start, start+size
        start += size


def walk(data, start, end):
    for kind, pos, stop in boxes(data, start, end):
        if kind == b"stbl":
            entries=list(boxes(data,pos+8,stop))
            descriptions=[item for tag,a,b in entries if tag==b"stsd"
                          for item in walk(data,a+16,b)]
            for tag,a,b in entries:
                if tag != b"stsz" or not descriptions:
                    continue
                fixed,count=struct.unpack_from(">II",data,a+12)
                if not count or b-a != 20+(0 if fixed else 4*count):
                    raise ValueError("Invalid stsz")
                sizes=[fixed] if fixed else [v[0] for v in struct.iter_unpack(">I",data[a+20:b])]
                for item in descriptions:
                    item.update(samples=count,min_bytes=min(sizes),max_bytes=max(sizes))
            yield from descriptions
        elif kind in (b"moov", b"trak", b"mdia", b"minf", b"stsd"):
            yield from walk(data, pos+(16 if kind==b"stsd" else 8), stop)
        elif kind == b"CRAW":
            if stop-pos < 90:
                raise ValueError("Short CRAW")
            for child, at, limit in boxes(data,pos+90,stop):
                if child == b"CMP1" and limit-at >= 33:
                    yield dict(craw_offset=pos,cmp1_offset=at,
                               display=struct.unpack_from(">HH",data,pos+32),
                               raw_and_tile=struct.unpack_from(">IIII",data,at+16),
                               precision_field=data[at+32])


def inspect(path):
    with path.open("rb") as stream:
        data=stream.read(1<<20)
    for kind,pos,stop in boxes(data,0,len(data)):
        if kind == b"moov":
            raw=list(walk(data,pos+8,stop))
            break
    else:
        raise ValueError("Missing complete moov")
    probe=subprocess.run(["ffprobe","-v","quiet","-show_entries",
                          "stream=codec_tag_string,width,height,r_frame_rate,nb_frames",
                          "-of","json",str(path)],capture_output=True,check=True)
    return dict(prefix_sha256=hashlib.sha256(data).hexdigest(),prefix_bytes=len(data),
                moov=[pos,stop],raw=raw,streams=json.loads(probe.stdout)["streams"])


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("paths",type=Path,nargs="+")
    print(json.dumps({p.name:inspect(p) for p in p.parse_args().paths},indent=2))
