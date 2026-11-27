import struct
import sys
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from fir_layout import layout


def example():
    data=bytearray(512)
    for offset,value in {0x24:256,0x28:288,0x30:400,0x38:512,0x5c:144,
                         256:112,404:48,408:112,416:64}.items():
        struct.pack_into("<I",data,offset,value)
    return data


class LayoutTest(unittest.TestCase):
    def test_complete_partition(self):
        rows=layout(example())
        self.assertEqual(rows[-1],("body_B",448,512))
        self.assertEqual(sum(b-a for _,a,b in rows),512)

    def test_wrong_lengths(self):
        for offset in (0x24,0x28,0x30,0x38,0x5c,256,404,408,416):
            with self.subTest(offset=offset), self.assertRaises(ValueError):
                data=example()
                data[offset]^=1
                layout(data)

    def test_truncated(self):
        for size in [0,280,460,511]:
            with self.subTest(size=size), self.assertRaises(ValueError):
                layout(example()[:size])
