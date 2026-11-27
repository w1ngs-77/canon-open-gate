"""Read-only comparison of five labelled VIDEO menu exports. JSON to stdout only."""
import argparse
import hashlib
import itertools
import json
import os
from pathlib import Path
import stat
import zlib

LABELS = ("FF1", "FF2", "S35_1", "S35_2", "FF3")
LIMIT = 16 * 1024 * 1024
MAX_RUNS = 4096
MAGICS = {b"PK\x03\x04": "ZIP", b"\x1f\x8b\x08": "gzip", b"SQLite format 3\0": "SQLite",
          b"\xfd7zXZ\0": "xz", b"bplist00": "binary plist", b"<?xml": "XML"}


def signature(data):
    return next((label for magic, label in MAGICS.items() if data.startswith(magic)), None)


def read_inputs(paths):
    if len(paths) != len(LABELS):
        raise ValueError("five independent exports required")
    samples = []
    seen = set()
    for label, path in zip(LABELS, paths):
        if not path.is_file():
            raise ValueError(f"{label}: expected a regular file")
        with path.open("rb") as stream:
            before = os.fstat(stream.fileno())
            identity = before.st_dev, before.st_ino
            if identity in seen:
                raise ValueError(f"{label}: same file supplied twice")
            seen.add(identity)
            if not stat.S_ISREG(before.st_mode) or not 0 < before.st_size <= LIMIT:
                raise ValueError(f"{label}: empty, nonregular or exceeds size limit")
            data = stream.read(before.st_size + 1)
            after = os.fstat(stream.fileno())
            if len(data) != before.st_size or after.st_mtime_ns != before.st_mtime_ns:
                raise ValueError(f"{label}: file changed while reading")
        samples.append(data)
    return samples


def checksum_matches(samples):
    matches = []
    size = len(samples[0])
    if size <= 4:
        return matches
    for start in (0, size - 4):
        for func in (zlib.crc32, zlib.adler32):
            for endian in ("little", "big"):
                def matches_one(data):
                    payload = memoryview(data)[4:] if start == 0 else memoryview(data)[:-4]
                    return func(payload) == int.from_bytes(data[start:start + 4], endian)
                if all(matches_one(data) for data in samples):
                    matches.append(dict(start=start, end=start + 4, algorithm=func.__name__,
                                        endian=endian))
    return matches


def analyze(paths):
    samples = read_inputs(paths)
    inventory = {label: dict(bytes=len(data), sha256=hashlib.sha256(data).hexdigest(),
                             signature_hint=signature(data))
                 for label, data in zip(LABELS, samples)}
    result = {"inputs": inventory}
    if len({len(data) for data in samples}) != 1:
        return dict(result, status="unequal_lengths_no_offset_comparison")
    if any(signature(data) for data in samples):
        return dict(result, status="recognised_wrapper_or_document_parse_structure_first")
    checksums = checksum_matches(samples)
    excluded = {i for match in checksums for i in range(match["start"], match["end"])}

    # Runs are half-open. Bound JSON growth even on alternating noisy inputs.
    counts = {}
    ranges = []
    run_count = 0
    pair_changes = dict.fromkeys(("FF1_FF2", "FF1_FF3", "FF2_FF3", "S35_1_S35_2"), 0)
    def classify():
        for i, (a, repeat_a, b, repeat_b, returned) in enumerate(zip(*samples)):
            pair_changes["FF1_FF2"] += a != repeat_a
            pair_changes["FF1_FF3"] += a != returned
            pair_changes["FF2_FF3"] += repeat_a != returned
            pair_changes["S35_1_S35_2"] += b != repeat_b
            if i in excluded:
                yield "matching_checksum"
            elif a == repeat_a == returned and b == repeat_b:
                yield "mode_correlated" if a != b else "constant"
            else:
                yield "failed_holdout" if a != b else "repeat_noise"

    offset = 0
    for kind, run in itertools.groupby(classify()):
        length = sum(1 for _ in run)
        counts[kind] = counts.get(kind, 0) + length
        if run_count < MAX_RUNS:
            ranges.append(dict(start=offset, end=offset + length, kind=kind))
        offset += length
        run_count += 1
    return dict(result, status="compared", ranges=ranges, range_count=run_count,
                ranges_truncated=run_count > MAX_RUNS, bytes_by_kind=counts,
                differing_bytes_within_mode=pair_changes, tested_checksum_matches=checksums)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for label in LABELS:
        parser.add_argument("--" + label.lower(), required=True, type=Path)
    args = parser.parse_args()
    try:
        result = analyze([getattr(args, label.lower()) for label in LABELS])
    except (OSError, ValueError) as exc:
        parser.exit(2, f"{exc}\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
