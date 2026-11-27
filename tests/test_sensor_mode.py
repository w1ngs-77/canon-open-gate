import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zlib
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import sensor_mode as sm


class ExportTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.paths = [Path(folder.name) / label for label in sm.LABELS]

    def inputs(self, samples):
        for path, data in zip(self.paths, samples, strict=True):
            path.write_bytes(data)
        result = sm.analyze(self.paths)
        self.assertEqual(samples, [p.read_bytes() for p in self.paths])
        return result

    def test_held_out_return_checksum_and_noise(self):
        for checksum in (zlib.crc32, zlib.adler32):
            for order, prefix in (("big", True), ("little", False)):
                payloads = [bytes([17, mode, false, noise]) for mode, false, noise in
                            [(1, 0, 0), (1, 0, 1), (2, 1, 0), (2, 1, 1), (1, 1, 2)]]
                def wrap(p):
                    field = checksum(p).to_bytes(4, order)
                    return field + p if prefix else p + field
                samples = list(map(wrap, payloads))
                result = self.inputs(samples)
                self.assertEqual(result["inputs"]["FF1"]["sha256"],
                                 hashlib.sha256(samples[0]).hexdigest())
                self.assertEqual(result["bytes_by_kind"], dict(constant=1, mode_correlated=1,
                                 failed_holdout=1, repeat_noise=1, matching_checksum=4))
                self.assertEqual(result["differing_bytes_within_mode"]["FF1_FF3"],
                                 sum(a != b for a,b in zip(samples[0],samples[-1])))
                candidates = [r for r in result["ranges"] if r["kind"] == "mode_correlated"]
                offset = 5 if prefix else 1
                self.assertEqual(candidates, [dict(start=offset, end=offset+1, kind="mode_correlated")])

    def test_guards(self):
        self.assertIn("unequal_lengths", self.inputs([b"a"]*4+[b"ab"])["status"])
        self.assertIn("parse_structure", self.inputs([b"PK\x03\x04sample"]*5)["status"])
        with self.assertRaises(ValueError):
            sm.analyze([self.paths[0]]*5)
        for bad in (b"", b"1234"):
            with patch.object(sm, "LIMIT", 3), self.assertRaises(ValueError):
                self.inputs([bad]*5)

    def test_capped_runs_still_count_all(self):
        with patch.object(sm, "MAX_RUNS", 1):
            result = self.inputs([b"abc", b"abc", b"xby", b"xby", b"abc"])
        self.assertTrue(result["ranges_truncated"])
        self.assertEqual(result["range_count"], 3)
        self.assertEqual(result["bytes_by_kind"], {"mode_correlated":2,"constant":1})

    def test_identical_separate_files(self):
        self.assertEqual(self.inputs([b"same"]*5)["bytes_by_kind"], {"constant":4})
