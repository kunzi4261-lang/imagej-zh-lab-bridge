import json
import os
import tempfile
import unittest
from fractions import Fraction as F
from itertools import combinations
from pathlib import Path

from lab_bridge.core_animal_audit import aggregate, exact_permutation, mann_whitney
from lab_bridge.summarize_animal_audits import summarize
from lab_bridge.utils_animal_io import extract, load_fields, read_map


def record(case="A", mode="physical"):
    suffix = "um" if mode == "physical" else "px"
    t = {"near_positive": 1, "positive_total": 2, "uncertain": 0, "rate_pct": 50.0}
    cells = []
    for i, (d, y) in enumerate([(3.0, 1), (24.0, 1), (8.0, 0)]):
        cells.append(
            dict(
                id=i,
                x=i,
                y=i,
                initial=y,
                final=y,
                reviewed=d <= 20,
                **{"distance_before_" + suffix: d, "distance_after_" + suffix: d},
            )
        )
    poly = [[0, 0], [12, 0], [0, 12]]
    return dict(
        schema_version=2,
        case_id=case,
        measurement_mode=mode,
        finished_at="2026-01-01",
        cells=cells,
        scale={"x_um_per_px": 0.5, "y_um_per_px": 0.5} if mode == "physical" else {},
        queue={"radius_" + suffix: 20, "ids": [0, 2]},
        geometry=dict(before=poly, after=poly),
        readouts=dict(before=t, after=t.copy()),
        timings=dict(stage1_seconds=3.0, stage2_seconds=5.0, paused_time_excluded=True),
    )


class AnimalTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(dir=os.environ.get("LAB_BRIDGE_TEST_TMP") or None)
        self.root = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_two_denominators(self):
        f = extract(record())
        f.update(animal="mouse1", group="A")
        r = aggregate([f, dict(f, case="B", before_num=0, before_den=8, after_num=0, after_den=8)])
        self.assertEqual(r[0]["before"], F(1, 10))
        self.assertEqual(r[1]["before"], F(1, 4))
        self.assertEqual(r[0]["stage2"], 10.0)
        b = aggregate([dict(f, before_den=0, before_num=0)])
        self.assertIsNone(b[0]["before"])
        self.assertIsNone(b[0]["delta"])

    def test_permutation_matches_exact_ties(self):
        a = [F(1, 3), F(1, 3), F(0)]
        b = [F(1), F(2, 3), F(1, 3), F(1)]
        values = a + b
        n = len(a)
        allc = list(combinations(range(len(values)), n))

        def delta(ix):
            total = sum(values[i] for i in ix)
            return abs(total / n - (sum(values) - total) / len(b))

        observed = delta(range(n))
        count = sum(delta(ix) >= observed for ix in allc)
        self.assertEqual(exact_permutation(a, b), (F(count, len(allc)), count, len(allc)))
        self.assertEqual(exact_permutation(b, a)[0], F(count, len(allc)))
        self.assertEqual(mann_whitney([1, 1], [1, 1]), (2.0, 1.0))
        self.assertAlmostEqual(mann_whitney([1, 2], [3, 4])[1], 0.2452781168067728, places=12)

    def test_corrupt_counts_time_and_queue(self):
        a = record()
        a["readouts"]["after"]["positive_total"] = 3
        with self.assertRaises(ValueError):
            extract(a)
        a = record()
        a["timings"]["stage2_seconds"] = -1
        with self.assertRaises(ValueError):
            extract(a)
        a = record()
        a["cells"][0]["reviewed"] = False
        with self.assertRaises(ValueError):
            extract(a)
        a = record()
        a["finished_at"] = None
        with self.assertRaises(ValueError):
            extract(a)

    def test_isolate_modes_and_reject_duplicates(self):
        src = self.root / "audits"
        src.mkdir()
        m = self.root / "map.csv"
        for case, mode in [("a", "physical"), ("b", "pixel_only")]:
            (src / (case + ".json")).write_text(json.dumps(record(case, mode)), encoding="utf-8")
        m.write_text("case_id,animal_id,group\na,m1,A\nb,m2,B\n", encoding="utf8")
        with self.assertRaisesRegex(ValueError, "不能混合"):
            summarize(src, m, self.root / "out")
        (src / "duplicate.json").write_text((src / "a.json").read_text(), encoding="utf8")
        with self.assertRaisesRegex(ValueError, "多次"):
            load_fields(src, read_map(m))
        m.write_text("case_id,animal_id,group\na,m1,A\nb,m1,B\n", encoding="utf8")
        with self.assertRaisesRegex(ValueError, "两个组"):
            read_map(m)

    def test_legacy_and_one_group(self):
        src = self.root / "audits"
        src.mkdir()
        m = self.root / "map.csv"
        a = record("v1")
        a["schema_version"] = 1
        a.pop("measurement_mode")
        (src / "v1.json").write_text(json.dumps(a), encoding="utf8")
        m.write_text("视野编号,动物编号,组别\nv1,animal,A\n", encoding="utf8")
        self.assertEqual(summarize(src, m, self.root / "out", True), (1, 1))
        self.assertIn(
            "仅有一个组", (self.root / "out" / "动物复核总结单.html").read_text(encoding="utf8")
        )


if __name__ == "__main__":
    unittest.main()
