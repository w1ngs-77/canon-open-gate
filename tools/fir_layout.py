"""Measure the observed Canon FIR layout, without executing or modifying input."""
import argparse
import hashlib
import json
import struct
from collections import Counter
from math import log2
from pathlib import Path
from zipfile import ZipFile


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read_fir(path):
    if path.suffix.lower() != ".zip":
        return path.read_bytes()
    with ZipFile(path) as archive:
        names = [name for name in archive.namelist() if name.upper().endswith(".FIR")]
        if len(names) != 1:
            raise ValueError("Expected a single FIR")
        return archive.read(names[0])


def layout(data):
    def word(offset):
        return struct.unpack_from("<I", data, offset)[0]

    if len(data) < 0x120:
        raise ValueError("Short header")
    directory, first, second = (word(i) for i in (0x24, 0x28, 0x30))
    if not (directory == 256 and first == 288 and first <= second <= len(data)-48):
        raise ValueError("Unsupported boundaries")
    if not (word(0x38) == len(data) and word(0x5c) == second-directory
            and word(directory) == second-first):
        raise ValueError("Inconsistent outer lengths")
    if not (word(second+4) == 48 and word(second+8) == len(data)-second
            and word(second+16) == len(data)-second-48):
        raise ValueError("Inconsistent second record")
    return [("outer", 0, directory), ("descriptor_A", directory, first),
            ("body_A", first, second), ("descriptor_B", second, second+48),
            ("body_B", second+48, len(data))]


def describe(data):
    regions = []
    for name,start,end in layout(data):
        region = memoryview(data)[start:end]
        info = dict(name=name, start=start, end=end, sha256=sha(region))
        if name.startswith("body"):
            windows = [region[i:i+65536] for i in range(0,len(region)-65535,65536)]
            entropies = [-sum((n/65536)*log2(n/65536) for n in Counter(w).values())
                         for w in windows]
            info.update(full_windows=len(windows), entropy_min=min(entropies,default=None),
                        entropy_max=max(entropies,default=None))
            info["literal_counts"] = {s.decode("ascii"):data.count(s,start,end)
                                      for s in [b"\x7fELF",b"Full Frame 3:2",b"Cinema RAW Light"]}
        regions.append(info)
    return dict(bytes=len(data), sha256=sha(data),regions=regions)


def compare(before, after):
    rows = []
    for (name,a,b),(_,c,d) in zip(layout(before),layout(after)):
        x,y=memoryview(before)[a:b],memoryview(after)[c:d]
        overlap=min(len(x),len(y))
        chunk=4096
        left={sha(x[i:i+chunk]) for i in range(0,len(x)-chunk+1,chunk)}
        right={sha(y[i:i+chunk]) for i in range(0,len(y)-chunk+1,chunk)}
        rows.append(dict(name=name,old_bytes=len(x),new_bytes=len(y),
                         delta=len(y)-len(x), common_unique_aligned_pages=len(left & right),
                         identical_bytes_at_same_offset=sum(p==q for p,q in zip(x[:overlap],y[:overlap])),
                         overlap=overlap))
    return rows


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("files",nargs="+",type=Path)
    p.add_argument("--compare",action="store_true")
    args=p.parse_args()
    if args.compare:
        if len(args.files)!=2:
            p.error("--compare requires exactly two files")
        old,new=map(read_fir,args.files)
        result=dict(files=[f.name for f in args.files],sha256=[sha(old),sha(new)],regions=compare(old,new))
    else:
        result={f.name:describe(read_fir(f)) for f in args.files}
    print(json.dumps(result,indent=2))
