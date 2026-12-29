"""可由 pytest 收集，亦可在没有 pytest 的离线机器用 unittest 执行。"""

import csv
import gzip
import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr
from pathlib import Path

import numpy as np
import tifffile
from PIL import Image

from lab_bridge.auto_prepare_kit import parser, prepare
from lab_bridge.core_cells import load_model, score_cells
from lab_bridge.core_geometry import boundary_distances, nests_from_ck, simple_polygon
from lab_bridge.utils_io_plot import read_plane, scalar


class GeometryTests(unittest.TestCase):
    def test_crossings_and_contacts(self):
        self.assertTrue(simple_polygon([[0, 0], [3, 0], [3, 2], [0, 2]]))
        for poly in (
            [[0, 0], [4, 4], [0, 4], [4, 0]],
            [[0, 0], [4, 0], [4, 4], [2, 0], [0, 4]],
            [[0, 0], [4, 0], [0, 0], [0, 4]],
            [[1, 1], [2, 2], [3, 3]],
            [[0, 0], [2, np.nan], [2, 3]],
        ):
            self.assertFalse(simple_polygon(poly))

    def test_segment_distance(self):
        x = np.array([2.0, 8.0, 0.0])
        y = np.array([1.0, 7.0, 0.0])
        np.testing.assert_allclose(
            boundary_distances(x, y, [[0, 0], [4, 0], [4, 4], [0, 4]]), [1.0, 5.0, 0.0]
        )

    def test_nests_and_empty(self):
        a = np.zeros((100, 120), "u2")
        a[10:48, 8:55] = 1000
        a[52:80, 76:106] = 1500
        mask, nests, _ = nests_from_ck(a)
        self.assertEqual(len(nests), 2)
        self.assertTrue(all(simple_polygon(n["vertices"]) for n in nests))
        self.assertEqual(np.count_nonzero(mask), sum(n["area_px"] for n in nests))
        self.assertGreater(nests[0]["area_px"], nests[1]["area_px"])
        _, none, _ = nests_from_ck(np.zeros_like(a))
        self.assertEqual(none, [])


class QuantitationTests(unittest.TestCase):
    def test_local_ring_background(self):
        m = np.zeros((48, 80), "i4")
        m[14:24, 11:21] = 6
        m[14:24, 57:67] = 19
        a = np.where(np.indices(m.shape)[1] < 40, 10, 80).astype("u2")
        a[m == 6] = 50
        a[m == 19] = 90
        rows, cut, missing = score_cells(m, a)
        self.assertEqual(missing, 0)
        self.assertEqual([r["ring_bg"] for r in rows], [10.0, 80.0])
        self.assertEqual([r["score"] for r in rows], [40.0, 10.0])
        self.assertEqual([r["initial"] for r in rows], [1, 0])
        self.assertEqual(rows[0]["x"], 15.5)

    def test_blank(self):
        self.assertEqual(
            score_cells(np.zeros((20, 20), "i4"), np.zeros((20, 20), "u2")), ([], None, 0)
        )

    def test_rgb_merge(self):
        a = np.zeros((3, 4, 3), "u1")
        a[1, 1, 0] = 10
        a[1, 2, 1] = 12
        with self.assertRaisesRegex(ValueError, "RGB"):
            scalar(a, "测试")


class InputTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def setup_ome(self):
        yy, xx = np.mgrid[:96, :96]
        stack = np.zeros((3, 96, 96), "u2")
        stack[0, 12:60, 20:65] = 32770
        for x, y in [(25, 30), (52, 50), (75, 75), (35, 76)]:
            spot = (xx - x) ** 2 + (yy - y) ** 2 <= 49
            stack[2, spot] = 65535
            stack[1, spot] = 20000 if x < 50 else 1200
        f = self.path / "source.ome.tif"
        tifffile.imwrite(f, stack, metadata={"axes": "CYX"}, photometric="minisblack")
        return f, stack

    def parse(self, f, *args):
        return parser().parse_args(
            [
                "--output-dir",
                str(self.path / "kit"),
                "--ome",
                str(f),
                "--panck-index",
                "0",
                "--cd8-index",
                "1",
                "--dapi-index",
                "2",
                "--fast-watershed",
                *args,
            ]
        )

    def test_channel_lookup_and_boundaries(self):
        f, a = self.setup_ome()
        np.testing.assert_array_equal(read_plane(f, 1), a[1])
        with self.assertRaises(ValueError):
            read_plane(f, 3)
        with self.assertRaises(ValueError):
            read_plane(f)

    def test_scale_required(self):
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            parser().parse_args(["--output-dir", str(self.path / "x")])
        f, _ = self.setup_ome()
        for val in ("0", "-1", "nan"):
            with self.assertRaises(ValueError):
                prepare(self.parse(f, "--pixel-size-um", val))

    def test_weights_fail_closed(self):
        f = self.path / "bad"
        f.write_bytes(b"invalid")
        with self.assertRaisesRegex(ValueError, "SHA-256"):
            load_model(str(f), "cpu")

    def test_registered_size(self):
        f, _ = self.setup_ome()
        he = self.path / "he.png"
        Image.new("RGB", (11, 20)).save(he)
        with self.assertRaisesRegex(ValueError, "H&E"):
            prepare(self.parse(f, "--pixel-only-mode", "--he", str(he)))

    def test_pack_pixel_only_roundtrip(self):
        f, a = self.setup_ome()
        meta = prepare(self.parse(f, "--pixel-only-mode", "--pack-html"))
        dst = self.path / "kit"
        self.assertGreater(meta["n_cells"], 1)
        self.assertIsNone(meta["perimeter_um"])
        self.assertIsNone(meta["near_n"])
        self.assertTrue(
            simple_polygon(
                json.loads((dst / "polygon.json").read_text(encoding="utf-8"))["vertices"]
            )
        )
        for i, role in enumerate(["panck", "cd8", "dapi"]):
            np.testing.assert_array_equal(tifffile.imread(dst / ("channel_" + role + ".tif")), a[i])
        with (dst / "cells.csv").open(encoding="utf-8-sig") as file:
            rows = list(csv.DictReader(file))
        self.assertEqual(len(rows), meta["n_cells"])
        self.assertNotIn("近界20微米", rows[0])
        self.assertRegex(rows[0]["质心横坐标像素"], r"^\d+\.\d{2}$")
        self.assertEqual(
            len(json.loads(gzip.decompress((dst / "cells_full.json.gz").read_bytes()))), len(rows)
        )
        self.assertTrue((dst / "review_studio.html").is_file())
        with self.assertRaisesRegex(ValueError, "已有|既有"):
            prepare(self.parse(f, "--pixel-only-mode"))

    def test_blank_no_fake_boundary(self):
        f, a = self.setup_ome()
        a[0] = 0
        tifffile.imwrite(f, a, metadata={"axes": "CYX"}, photometric="minisblack")
        meta = prepare(self.parse(f, "--pixel-size-um", ".5", "--pack-html"))
        self.assertEqual(meta["n_nests"], 0)
        self.assertIsNone(meta["near_n"])
        self.assertEqual(
            json.loads((self.path / "kit" / "polygon.json").read_text(encoding="utf-8"))[
                "vertices"
            ],
            [],
        )


if __name__ == "__main__":
    unittest.main()
