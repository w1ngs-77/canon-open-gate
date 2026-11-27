"""Reproduce the three CTMD observations in the pinned Stage 5 R5 C reference clip."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import struct

from crm_header import boxes

CLIP = "1Ky9ikUQOfsB2B1EWXAIdSLJhwMQfRCTb"
FRAMES = (0, 612, 1223)


def child(data, start, end, kind):
    matches = [(a, b) for tag, a, b in boxes(data, start, end) if tag == kind]
    if len(matches) != 1:
        raise ValueError(f"Expected one {kind!r}")
    return matches[0]


def tags(tiff):
    if tiff[:4] != b"II*\0":
        raise ValueError("Expected little-endian TIFF")
    pos, = struct.unpack_from("<I", tiff, 4)
    count, = struct.unpack_from("<H", tiff, pos)
    return dict((tag, (typ, size, val)) for tag, typ, size, val in
                struct.iter_unpack("<HHII", tiff[pos+2:pos+2+count*12]))


def inspect_sample(data):
    records = {}
    pos = 0
    while pos < len(data):
        size, kind = struct.unpack_from("<IH", data, pos)
        if not 12 <= size <= len(data)-pos or kind in records:
            raise ValueError("Invalid or duplicate CTMD record")
        rec = data[pos:pos+size]
        entry = {"size": size, "sha256": sha256(rec).hexdigest()}
        if kind == 9:
            length, block = struct.unpack_from("<IH", rec, 12)
            if length != size-12 or block != 0x927c:
                raise ValueError("Unexpected record 9")
            entry["maker_tags"] = [hex(k) for k in tags(rec[20:])]
        records[kind] = entry
        pos += size
    return records


def inspect(directory):
    data = (directory/"prefix").read_bytes()
    previous = Path(__file__).resolve().parents[1]/"reports/stage5-crm.json"
    ref = json.loads(previous.read_text())[CLIP]
    if sha256(data).hexdigest() != ref["prefix_sha256"]:
        raise ValueError("Wrong reference prefix")
    moov, end = ref["moov"]
    tracks = []
    for kind, a, b in boxes(data, moov+8, end):
        if kind != b"trak":
            continue
        for name in (b"mdia", b"minf", b"stbl"):
            a, b = child(data, a+8, b, name)
        desc, limit = child(data, a+8, b, b"stsd")
        if any(tag == b"CTMD" for tag, _, _ in boxes(data, desc+16, limit)):
            tracks.append((a+8, b))
    (start, end), = tracks
    sc, _ = child(data, start, end, b"stsc")
    sz, _ = child(data, start, end, b"stsz")
    co, limit = child(data, start, end, b"co64")
    entries, first, per_chunk, description = struct.unpack_from(">4I", data, sc+12)
    size, count = struct.unpack_from(">2I", data, sz+12)
    chunks = list(struct.iter_unpack(">Q", data[co+16:limit]))
    if (entries, first, description) != (1, 1, 1) or size == 0 or len(chunks)*per_chunk != count:
        raise ValueError("Unsupported layout")
    samples = {}
    for frame in FRAMES:
        chunk, index = divmod(frame, per_chunk)
        pos = chunks[chunk][0] + index * size
        sample = (directory/f"{frame}.ctmd").read_bytes()
        if len(sample) != size:
            raise ValueError("Incomplete CTMD sample")
        samples[frame] = dict(offset=pos, size=size, sha256=sha256(sample).hexdigest(),
                              records=inspect_sample(sample))
    # Checked against the pinned prefix above; these offsets are clip-specific.
    tiff = data[2336:2328+0x1408]
    typ, n, v = tags(tiff)[0xe0]
    if (typ, n) != (3, 17):
        raise ValueError("Unexpected SensorInfo")
    return dict(clip=CLIP, prefix_sha256=ref["prefix_sha256"], samples=samples,
                cmt3_sensorinfo_words=struct.unpack_from("<17H", tiff, v),
                iad1_offset=19251, iad1_crop_inclusive=struct.unpack_from(">4H", data, 19251+24),
                iad1_second_rect_inclusive=struct.unpack_from(">4H", data, 19251+32))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    print(json.dumps(inspect(parser.parse_args().directory), indent=2))
