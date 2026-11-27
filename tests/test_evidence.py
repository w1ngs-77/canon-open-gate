import bz2
import gzip
import lzma
import os
from pathlib import Path
import sys
import unittest
import zlib
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from fir_evidence import compression, signatures
from fir_layout import read_fir


class EvidenceTests(unittest.TestCase):
    def test_compression_controls(self):
        payload=b"test sample"*1000
        for name,encode in [("bzip2",bz2.compress),("xz",lzma.compress),
                            ("gzip",gzip.compress),("zlib",zlib.compress)]:
            with self.subTest(name=name):
                self.assertEqual(compression(encode(payload))[name],
                                 dict(output_bytes=len(payload),eof=True))

    @unittest.skipUnless(os.environ.get("R5C_ARCHIVE"),"requires private reference ZIP")
    def test_signature_regions(self):
        data=bytearray(read_fir(Path(os.environ["R5C_ARCHIVE"])))
        def state():
            return [s["valid_under_test_key"] for s in signatures(data)]
        self.assertEqual(state(),[True,True])
        for offset,expected in [(0x120,[False,True]),(28329562,[True,False])]:
            with self.subTest(offset=offset):
                data[offset]^=1
                self.assertEqual(state(),expected)
                data[offset]^=1
        self.assertEqual(state(),[True,True])
