"""Decimal units, one tightly packed 12-bit Bayer sample per active pixel."""
import csv
import sys
from fractions import Fraction

out = csv.writer(sys.stdout)
out.writerow(["mode","width","height","fps","Mpix/s","MB/frame","GB/s","GB/min"])
for label,w,h,rates in [
    ("DCI",8192,4320,[Fraction(24000,1001),24,Fraction(30000,1001),Fraction(60000,1001)]),
    ("full-height hypothesis",8192,5464,[12,20,Fraction(24000,1001),24]),
    ("half dimensions output hypothesis",4096,2732,[24])]:
    for fps in rates:
        pixels = float(w*h*fps)
        gb = pixels*1.5/1e9
        out.writerow([label,w,h,str(fps),round(pixels/1e6,4),round(w*h*1.5/1e6,5),
                      round(gb,6),round(gb*60,4)])
