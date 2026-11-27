"""Inventory trusted local Canon distribution archives, never execute members."""
import argparse
from collections import Counter
from hashlib import sha256
import json
import math
from pathlib import Path
from zipfile import ZipFile
from inspect_pair import inventory

p = argparse.ArgumentParser()
p.add_argument("archives", nargs="+", type=Path)
args = p.parse_args()
rows = []
for path in args.archives:
    with ZipFile(path) as z:
        row = {"archive":path.name, "sha256":sha256(path.read_bytes()).hexdigest(),
               "members":[], "firmware":[]}
        for item in z.infolist():
            if item.is_dir():
                continue
            data = z.read(item)
            row["members"].append({"name":item.filename, "bytes":len(data),
                                   "sha256":sha256(data).hexdigest()})
            if item.filename.lower().endswith(".fir"):
                stats = inventory(Path(item.filename),data)
                sample = data[len(data)//2:len(data)//2+65536]
                stats["middle_64KiB_entropy_bits"] = -sum((n/len(sample))*math.log2(n/len(sample)) for n in Counter(sample).values())
                stats["prefix_hex"] = data[:48].hex()
                row["firmware"].append(stats)
        rows.append(row)
print(json.dumps(rows,indent=2))
