"""Compare every CTMD sample of three published R5 C CRM files. No frame payload needed."""
import argparse
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import struct
from urllib.request import Request, urlopen

from crm_header import boxes
from inspect_reference_ctmd import child, inspect_sample


def read_range(directory, clip, start, length, fetch):
    path = directory / f"{clip}.{start if start else 'prefix'}"
    if fetch and not path.exists():
        url = f"https://pliki.optyczne.pl/CR5C/filmy_przykladowe/CR5C_-_film{clip}.CRM"
        span = f"{start}-{start+length-1}"
        with urlopen(Request(url, headers={"Range": f"bytes={span}"}), timeout=45) as res:
            if res.status != 206 or not res.headers["Content-Range"].startswith(f"bytes {span}/"):
                raise ValueError("Unexpected response range")
            data = res.read(length + 1)
        if len(data) != length:
            raise ValueError("Incomplete range")
        path.write_bytes(data)
    data = path.read_bytes()
    if len(data) != length:
        raise ValueError("Unexpected cached length")
    return data


def inspect(directory, clip, fetch):
    data = read_range(directory, clip, 0, 1 << 20, fetch)
    _, moov, limit = next(b for b in boxes(data, 0, len(data)) if b[0] == b"moov")
    digest = defaultdict(set)
    metadata = {}
    template = None
    unstable = set()
    for name, a, b in boxes(data, moov+8, limit):
        if name != b"trak":
            continue
        for kind in (b"mdia", b"minf", b"stbl"):
            a, b = child(data, a+8, b, kind)
        desc, end = child(data, a+8, b, b"stsd")
        for fmt, pos, stop in boxes(data, desc+16, end):
            if fmt == b"CRAW":
                cdi, cend = child(data, pos+90, stop, b"CDI1")
                iad, iend = child(data, cdi+12, cend, b"IAD1")
                if iend-iad != 40 or struct.unpack_from(">H", data, iad+18)[0] != 0:
                    raise ValueError("Expected small IAD1")
                metadata["iad1"] = struct.unpack_from(">14H", data, iad+12)
                metadata["craw_display"] = struct.unpack_from(">HH", data, pos+32)
            if fmt != b"CTMD":
                continue
            sc, scend = child(data, a+8, b, b"stsc")
            sz, _ = child(data, a+8, b, b"stsz")
            co, cend = child(data, a+8, b, b"co64")
            entries, first, per_chunk, idx = struct.unpack_from(">4I", data, sc+12)
            size, count = struct.unpack_from(">2I", data, sz+12)
            offsets = [x for x, in struct.iter_unpack(">Q", data[co+16:cend])]
            if (entries, first, idx) != (1, 1, 1) or scend-sc != 28 or size != 17050 or len(offsets)*per_chunk != count:
                raise ValueError("Unexpected CTMD sample or chunk layout")
            metadata.update(count=count, packet_size=size, chunks={})
            for off in offsets:
                chunk = read_range(directory, clip, off, per_chunk*size, fetch)
                metadata["chunks"][off] = sha256(chunk).hexdigest()
                for i in range(0, len(chunk), size):
                    sample = chunk[i:i+size]
                    records = inspect_sample(sample)
                    layout = tuple((t, r["size"]) for t, r in records.items())
                    if template is None:
                        template, expected_layout = sample, layout
                    if layout != expected_layout:
                        raise ValueError("Record boundaries changed")
                    unstable.update(j for j, (x, y) in enumerate(zip(template, sample)) if x != y)
                    if set(records) != set(range(1, 13)):
                        raise ValueError("Unexpected CTMD types")
                    for t, entry in records.items():
                        digest[t].add(entry["sha256"])
    if not digest or "iad1" not in metadata:
        raise ValueError("Missing track")
    metadata["prefix_sha256"] = sha256(data).hexdigest()
    metadata["distinct_record_hashes"] = {t: len(v) for t,v in digest.items()}
    return metadata, digest, (template, unstable, expected_layout)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--fetch", action="store_true", help="download missing public byte ranges")
    args = parser.parse_args()
    args.directory.mkdir(exist_ok=True, parents=True)
    results, fingerprints, patterns = {}, {}, {}
    for clip in (1, 2, 8):
        results[clip], fingerprints[clip], patterns[clip] = inspect(args.directory, clip, args.fetch)
    pairs = {}
    for x, y in ((1, 2), (1, 8), (2, 8)):
        pairs[f"{x}-{y}"] = {t: len(v & fingerprints[y][t]) for t,v in fingerprints[x].items()}
    base, crop, other = (patterns[c][0] for c in (1, 2, 8))
    excluded = set.union(*(x[1] for x in patterns.values()))
    offsets = {}
    start = 0
    layout = patterns[1][2]
    if any(x[2] != layout for x in patterns.values()):
        raise ValueError("Layouts differ across clips")
    for typ, length in layout:
        offsets[typ] = [i-start for i in range(start, start+length)
                        if i not in excluded and base[i] == other[i] and base[i] != crop[i]]
        start += length
    print(json.dumps(dict(clips=results, shared_distinct_record_hashes=pairs,
                          stable_byte_offsets_relative_to_record=offsets), indent=2))
