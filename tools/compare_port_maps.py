"""Compare explicit numeric Thumb symbol declarations in two pinned ML ports."""
import argparse
import hashlib
import json
import re
from pathlib import Path


def symbols(path):
    raw = path.read_bytes()
    source = re.sub(r"/\*.*?\*/", "", raw.decode(), flags=re.S)
    pattern = r"^\s*THUMB_FN\(\s*(0[xX][0-9a-fA-F]+)\s*,\s*(\w+)\s*\)"
    result = {}
    for address, name in re.findall(pattern, source, re.M):
        value = int(address, 16)
        if name in result and result[name] != value:
            raise ValueError(f"Ambiguous declaration: {name}")
        result[name] = value
    return hashlib.sha256(raw).hexdigest(), result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("first", type=Path)
    parser.add_argument("second", type=Path)
    args = parser.parse_args()
    sha1, first = symbols(args.first)
    sha2, second = symbols(args.second)
    names = sorted(first.keys() & second.keys())
    print(json.dumps(dict(input_sha256=[sha1,sha2], counts=[len(first),len(second)],
                          shared=len(names), same=sum(first[n]==second[n] for n in names),
                          different=[n for n in names if first[n]!=second[n]],
                          equal=[n for n in names if first[n]==second[n]]),indent=2))
