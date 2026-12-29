"""High-bit-depth inputs, audit consistency and privacy checks using generated data."""

import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
import tifffile
from PIL import Image

from lab_bridge.auto_prepare_kit import parser, prepare
from lab_bridge.demo import make_demo
from lab_bridge.pack_review_html import pack_kit
from lab_bridge.utils_animal_io import extract, load_fields, read_map
from lab_bridge.utils_io_plot import read_plane

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class PlaneSelection(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)

    def test_ome_time_channel_and_z(self):
        data = np.arange(2 * 3 * 2 * 18 * 20, dtype="uint16").reshape(2, 3, 2, 18, 20)
        path = self.root / "stack.ome.tif"
        tifffile.imwrite(path, data, photometric="minisblack", metadata={"axes": "TCZYX"})
        np.testing.assert_array_equal(read_plane(path, 2, 1, 1), data[1, 2, 1])
        for indices in ((2, None, 1), (2, 0, None), (3, 0, 0), (1, 2, 1), (1, -1, 0)):
            with self.subTest(indices=indices), self.assertRaises(ValueError):
                read_plane(path, *indices)

    def test_single_plane_wrong_axis(self):
        path = self.root / "gray.tif"
        tifffile.imwrite(path, np.zeros((8, 8), dtype="uint16"))
        with self.assertRaisesRegex(ValueError, "Z"):
            read_plane(path, z=1)
        with self.assertRaisesRegex(ValueError, "T"):
            read_plane(path, t=-1)

    def test_duplicate_sources_are_not_different_channels(self):
        source = self.root / "one.tif"
        tifffile.imwrite(source, np.ones((12, 15), dtype="uint16"))
        args = parser().parse_args(
            [
                "--panck",
                str(source),
                "--cd8",
                str(source),
                "--dapi",
                str(source),
                "--fast-watershed",
                "--pixel-only-mode",
                "--output-dir",
                str(self.root / "unexpected"),
            ]
        )
        with self.assertRaisesRegex(ValueError, "重复选择"):
            prepare(args)
        self.assertFalse(args.output_dir.exists())

    def test_grayscale_png_retains_16_bit_range(self):
        pixels = np.arange(256, dtype="uint16").reshape(16, 16) * 257
        path = self.root / "channel.png"
        Image.fromarray(pixels).save(path)
        np.testing.assert_array_equal(read_plane(path), pixels)
        self.assertEqual(read_plane(path).dtype, np.uint16)
        with self.assertRaises(ValueError):
            read_plane(path, t=2)

    def test_single_color_16_bit_png_preserves_low_bits(self):
        import cv2

        pixels = np.zeros((16, 16, 3), dtype="uint16")
        pixels[..., 1] = np.arange(256, dtype="uint16").reshape(16, 16) * 257
        path = self.root / "绿色.png"
        path.write_bytes(cv2.imencode(".png", pixels)[1].tobytes())
        plane = read_plane(path)
        self.assertEqual(plane.dtype, np.uint16)
        np.testing.assert_array_equal(plane, pixels[..., 1])
        pixels[3, 1, 0] = 1
        path.write_bytes(cv2.imencode(".png", pixels)[1].tobytes())
        with self.assertRaisesRegex(ValueError, "RGB"):
            read_plane(path)

    def test_ambiguous_png_inputs(self):
        path = self.root / "channel.png"
        for mode in ["P", "RGBA", "LA"]:
            with self.subTest(mode=mode), self.assertRaises(ValueError):
                Image.new(mode, (8, 8)).save(path)
                read_plane(path)
        Image.new("L", (8, 8)).save(path, transparency=0)
        with self.assertRaisesRegex(ValueError, "透明"):
            read_plane(path)
        Image.new("RGB", (8, 8)).save(path, format="JPEG")
        with self.assertRaisesRegex(ValueError, "PNG"):
            read_plane(path)

    def test_optional_brightfield_roundtrip(self):
        source = self.root / "sample"
        make_demo(source)
        he = self.root / "overlay.png"
        Image.new("RGB", (544, 320), (23, 49, 202)).save(he)
        kit = self.root / "field"
        args = parser().parse_args(
            [
                "--input-dir",
                str(source / "lab_bridge_input"),
                "--he",
                str(he),
                "--pixel-size-um",
                "0.25",
                "--fast-watershed",
                "--field-id",
                "F03",
                "--pack-html",
                "--output-dir",
                str(kit),
            ]
        )
        meta = prepare(args)
        self.assertEqual(meta["scale_status"], "user_supplied")
        target = pack_kit(kit, self.root / "second.html")
        self.assertEqual(target.read_bytes(), (kit / "review_studio.html").read_bytes())
        self.assertNotIn(str(self.root), target.read_text(encoding="utf8"))

    def test_invalid_or_private_field_ids(self):
        for value in (" ", "example/field", "example\\field", "x" * 121, "id\nid"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                make_demo(self.root / "rejected", field_id=value)
            self.assertFalse((self.root / "rejected").exists())


class ArchivedAudits(unittest.TestCase):
    def record(self):
        return json.loads((EXAMPLES / "simulated/DEMO-01.json").read_text(encoding="utf8"))

    def test_tutorial_matches_archived_browser_result(self):
        fields, skipped = load_fields(
            EXAMPLES / "simulated", read_map(EXAMPLES / "animal_group_map.csv")
        )
        self.assertEqual((len(fields), skipped), (4, 0))
        self.assertEqual(len({r["animal"] for r in fields}), 3)
        first = extract(self.record())
        self.assertEqual(
            (first["n_cells"], first["reviewed"], first["before_num"], first["before_den"]),
            (118, 23, 7, 38),
        )

    def test_off_queue_edits_are_invalid(self):
        a = self.record()
        c = next(c for c in a["cells"] if not c["reviewed"])
        c["reviewed"] = True
        with self.assertRaisesRegex(ValueError, "队列外"):
            extract(a)

    def test_duplicate_source_hashes_even_if_renamed(self):
        a = self.record()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            mapping = {}
            for case in ("one", "two"):
                a["case_id"] = case
                (root / (case + ".json")).write_text(json.dumps(a), encoding="utf8")
                mapping[case] = ("SIM-01", "A")
            with self.assertRaisesRegex(ValueError, "重复使用"):
                load_fields(root, mapping)

    def test_reject_malformed_audit(self):
        for key, value in (("schema_version", True), ("cells", [])):
            a = self.record()
            a[key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                extract(a)
