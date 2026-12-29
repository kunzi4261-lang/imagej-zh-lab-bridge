import tempfile
import unittest
from pathlib import Path

import numpy as np
import tifffile

from lab_bridge.__main__ import main
from lab_bridge.auto_prepare_kit import parser, prepare
from lab_bridge.demo import make_demo, synthetic_field


class HandoffTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "合成 demo"

    def test_demo_reproducibility_and_lossless_repack(self):
        meta = make_demo(self.root)
        self.assertGreater(meta["n_cells"], meta["near_n"])
        self.assertGreater(meta["near_n"], 0)
        self.assertGreaterEqual(meta["n_nests"], 2)
        self.assertIsNone(meta["weights_sha256"])
        kit = self.root / "review"
        for role, expected in synthetic_field().items():
            actual = tifffile.imread(kit / f"channel_{role}.tif")
            np.testing.assert_array_equal(actual, expected)
            self.assertEqual(actual.dtype, np.uint16)
        page = self.root / "again.html"
        main(["pack", "--kit", str(kit), "--output", str(page)])
        self.assertEqual(page.read_bytes(), (kit / "review_studio.html").read_bytes())
        self.assertNotIn(str(self.root), page.read_text(encoding="utf8"))
        with self.assertRaises(ValueError):
            make_demo(self.root)

    def test_input_modes_cannot_be_mixed(self):
        for bad in (
            ["--ome", "data.tif"],
            ["--panck", "x.tif"],
            ["--cd8-index", "0"],
            ["--z-index", "0"],
        ):
            with self.subTest(bad=bad), self.assertRaisesRegex(ValueError, "input-dir"):
                prepare(
                    parser().parse_args(
                        [
                            "--input-dir",
                            "test",
                            "--output-dir",
                            str(self.root),
                            "--fast-watershed",
                            "--pixel-only-mode",
                            *bad,
                        ]
                    )
                )
        self.assertFalse(self.root.exists())

    def test_unequal_image_size_fails_before_output(self):
        self.root.mkdir()
        for i, role in enumerate(("panck", "cd8", "dapi")):
            tifffile.imwrite(self.root / f"{role}.tif", np.zeros((20, 20 + i), dtype="u1"))
        with self.assertRaisesRegex(ValueError, "尺寸"):
            prepare(
                parser().parse_args(
                    [
                        "--input-dir",
                        str(self.root),
                        "--output-dir",
                        str(self.root / "bad"),
                        "--fast-watershed",
                        "--pixel-only-mode",
                    ]
                )
            )
        self.assertFalse((self.root / "bad").exists())
