"""Count structural evidence for the zrav CSD layout without exposing settings."""
import argparse
import hashlib
import json
import struct
from datetime import datetime
from pathlib import Path


def inspect(data):
    result = {"size": len(data), "sha256": hashlib.sha256(data).hexdigest()}
    if len(data) < 64:
        return dict(result, compatible_layout=False, reason="shorter than one record")
    fields = struct.unpack_from("<10I", data)
    try:
        datetime(*fields[:6])
        date_valid = True
    except (ValueError, OverflowError):
        date_valid = False
    count, remainder = divmod(len(data) - 44, 20)
    tagged = 0
    nulls = 0
    # The public decoder represents a null slot as SID 0xBFC and 16 zero
    # decoded bytes. Count that pattern in place; no decoded values are logged.
    null_body = bytes.fromhex("cccfcdcfb0b4b6ad") * 2
    for offset in range(40, 40 + 20 * count, 20):
        tag = data[offset:offset+4]
        tagged += tag[:2] == b"\xff\xff"
        sid = ((~tag[2] & 15) << 8) | (~tag[3] & 255)
        nulls += sid == 0xbfc and data[offset+4:offset+20] == null_body
    checks = {"calendar_valid": date_valid, "zero_padding": fields[7] == 0,
              "separator_all_ones": fields[9] == 0xffffffff,
              "whole_records": remainder == 0, "all_tag_prefixes": tagged == count,
              "payload_size_equals_16_per_slot": fields[8] == 16 * count}
    return dict(result, checks=checks, slots=count, null_slots=nulls,
                tags_with_prefix=tagged, trailing_remainder=remainder,
                compatible_layout=all(checks.values()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    with args.file.open("rb") as stream:
        data = stream.read(16 * 1024 * 1024 + 1)
    if len(data) > 16 * 1024 * 1024:
        parser.error("limit is 16 MiB per component")
    print(json.dumps(inspect(data), indent=2))
