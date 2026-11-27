"""Read-only inventory of two files. All offsets are file-relative."""
import argparse
import hashlib
import json
import struct
from pathlib import Path

SIZES = [(8192, 4320), (8192, 5464), (6000, 4000), (1920, 1280),
         (6960, 4640), (6912, 4608)]
BLOCK = 65536

def digest(data):
    return hashlib.sha256(data).hexdigest()

def inventory(path, data):
    matches = []
    for width, height in SIZES:
        for layout in ("<HH", ">HH", "<II", ">II"):
            token = struct.pack(layout, width, height)
            offset = data.find(token)
            while offset >= 0:
                matches.append(dict(offset=offset, size=[width, height], layout=layout,
                                    field_sha256=digest(token), status="literal only"))
                offset = data.find(token, offset + 1)
    return dict(file=path.name, bytes=len(data), sha256=digest(data), candidates=matches)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("first", type=Path)
    parser.add_argument("second", type=Path, nargs="?")
    args = parser.parse_args()
    first = args.first.read_bytes()
    result = {"first": inventory(args.first, first)}
    if args.second:
        second = args.second.read_bytes()
        result["second"] = inventory(args.second, second)
        changes = []
        for offset in range(0, max(len(first), len(second)), BLOCK):
            a, b = first[offset:offset+BLOCK], second[offset:offset+BLOCK]
            if a != b:
                changes.append(dict(offset=offset, old_bytes=len(a), new_bytes=len(b),
                                    old_sha256=digest(a), new_sha256=digest(b)))
        result["changed_aligned_blocks"] = changes
        result["block_bytes"] = BLOCK
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
