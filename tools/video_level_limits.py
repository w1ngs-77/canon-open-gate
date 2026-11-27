"""Check progressive picture-size and throughput limits using FFmpeg n7.1 tables."""
import argparse
import csv
from fractions import Fraction
from pathlib import Path
import re
import sys


def read_levels(path, codec):
    levels = []
    for line in path.read_text().splitlines():
        row = re.match(r'\s*\{\s*"([\d.]+)",\s*([\d, ]+)\s*\}', line)
        if row:
            values = [int(v.strip()) for v in row[2].split(',')]
            size, rate = (values[3],values[2]) if codec == "AVC" else (values[1],values[7])
            levels.append((row[1],size,rate))
    if not any(level == "6" for level,_,_ in levels):
        raise ValueError(f"Unexpected level table: {path}")
    return levels


def evaluate(folder):
    for codec, name in [('AVC','h264_levels.c'),('HEVC','h265_profile_level.c')]:
        levels=read_levels(folder/name,codec)
        for width,height in [(4096,2160),(3840,2160),(4096,2732),(3840,2560),(8192,4320),(6912,4608)]:
            size=((width+15)//16)*((height+15)//16) if codec=='AVC' else width*height
            for fps in [Fraction(24000,1001), Fraction(24)]:
                required=next((level for level,area,rate in levels if size<=area and size*fps<=rate),None)
                yield [codec,width,height,str(fps),size,required]


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source_directory',type=Path)
    writer=csv.writer(sys.stdout)
    writer.writerow(['codec','width','height','fps','MBs_or_luma_samples','minimum_level_by_area_and_rate'])
    writer.writerows(evaluate(parser.parse_args().source_directory))
