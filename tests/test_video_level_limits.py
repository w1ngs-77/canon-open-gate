import csv
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[1]


class LevelRegression(unittest.TestCase):
    def test_saved_table_against_annex_limits(self):
        with (ROOT/'reports/stage6-levels.csv').open() as f:
            rows=list(csv.DictReader(f))
        targets=[r for r in rows if int(r['height']) in (2560,2732)]
        self.assertEqual(len(targets),8)
        for r in targets:
            w,h=int(r['width']),int(r['height'])
            units=int(r['MBs_or_luma_samples'])
            if r['codec']=='HEVC':
                self.assertEqual(units,w*h)
                self.assertGreater(units,8912896)
            else:
                self.assertEqual(units,((w+15)//16)*((h+15)//16))
                self.assertGreater(units,36864)
            self.assertEqual(r['minimum_level_by_area_and_rate'],'6')
