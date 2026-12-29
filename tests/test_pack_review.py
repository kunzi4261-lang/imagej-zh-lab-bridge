import base64
import hashlib
import json
import re
import tempfile
import unittest
import zlib
from pathlib import Path

import numpy as np
from PIL import Image

from lab_bridge.pack_review_html import pack_kit, pack_review


def specimen():
    a = np.arange(768, dtype=np.uint16).reshape(24, 32) * 70
    return dict(
        channels={"panck": a, "cd8": a[:, ::-1], "dapi": (a % 251).astype("u1")},
        cells=[
            dict(id="01", x=1.23, y=3.45, score=1.11, initial=1),
            dict(id="02", x=30, y=22, score=0.11, initial=0),
        ],
        polygon=[[2, 2], [21, 2], [21, 18], [2, 18]],
        case_id="模拟试片",
    )


def embedded(file):
    page = file.read_text(encoding="utf-8")
    m = re.search(r'<template id="bridge-preload">(.+?)</template>', page, re.S)
    return page, json.loads(m.group(1))


class ReviewPackTests(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.tmp = Path(d.name)

    def test_lossless_embedded_and_range(self):
        tmp_path = self.tmp
        info = specimen()
        path = pack_review(tmp_path / "physical.html", pixel_size_um=0.7, **info)
        body, pack = embedded(path)
        for role, box in pack["channels"].items():
            raw = zlib.decompress(base64.b64decode(box["data"]))
            assert hashlib.sha256(raw).hexdigest() == box["sha256"]
            np.testing.assert_array_equal(
                np.frombuffer(raw, "<u2").reshape(24, 32), info["channels"][role]
            )
        assert pack["channels"]["dapi"]["original_dtype"] == "uint8"
        assert len(pack["cells"]) == 2 and pack["pixel_size_um"] == 0.7
        assert not re.search(r'<(?:script|link)[^>]+(?:src|href)=["\']https?://', body, re.I)

    def test_aligned_optional_brightfield(self):
        s = specimen()
        rgb = np.zeros((24, 32, 3), np.uint8)
        rgb[:, :, 1] = 187
        rgba = embedded(pack_review(self.tmp / "he.html", pixel_size_um=0.5, he=rgb, **s))[1]["he"]
        data = base64.b64decode(rgba["data"])
        from io import BytesIO

        np.testing.assert_array_equal(np.array(Image.open(BytesIO(data))), rgb)
        self.assertEqual(hashlib.sha256(data).hexdigest(), rgba["sha256"])
        with self.assertRaises(ValueError):
            pack_review(self.tmp / "bad.html", pixel_size_um=0.5, he=rgb[:-1], **s)

    def test_pixel_mode_and_script_injection(self):
        tmp_path = self.tmp
        s = specimen()
        s["case_id"] = "病例</template><script>alert(1)</script>"
        warning = "物理标尺元数据存在冲突，当前仅作像素级联调演示，不报微米读数"
        body, kit = embedded(pack_review(tmp_path / "pixel.html", pixel_warning=warning, **s))
        assert kit["pixel_size_um"] is None and warning in body.split("</title>", 1)[0]
        assert len(re.findall(r"<script>", body, re.I)) == 1
        assert kit["case_id"] == s["case_id"]

    def test_invalid_inputs(self):
        for mutation in ["scale", "coord", "intersect", "duplicate", "source_path"]:
            with self.subTest(mutation=mutation):
                self.check_bad_inputs(self.tmp, mutation)

    def check_bad_inputs(self, tmp_path, mutation):
        s = specimen()
        s["pixel_size_um"] = 1
        if mutation == "scale":
            s["pixel_size_um"] = float("nan")
        if mutation == "coord":
            s["cells"][0]["x"] = -1
        if mutation == "intersect":
            s["polygon"] = [[2, 2], [22, 16], [22, 2], [2, 16]]
        if mutation == "duplicate":
            s["cells"][1]["id"] = s["cells"][0]["id"]
        if mutation == "source_path":
            s["scale_source"] = "X:/example/private"
        with self.assertRaises(ValueError):
            pack_review(tmp_path / "reject.html", **s)
        assert not (tmp_path / "reject.html").exists()

    def test_pack_again_from_standard_kit(self):
        tmp_path = self.tmp
        import gzip

        s = specimen()
        for name, a in s["channels"].items():
            Image.fromarray(a).save(tmp_path / (name + ".tif"))
        with gzip.open(tmp_path / "full.json.gz", "wt", encoding="utf-8") as f:
            json.dump(s["cells"], f)
        (tmp_path / "polygon.json").write_text(
            json.dumps({"vertices": s["polygon"]}), encoding="utf-8"
        )
        m = dict(
            case_id="fixture",
            pixel_size_um=0.75,
            channels={k: k + ".tif" for k in s["channels"]},
            cells_full="full.json.gz",
            polygon="polygon.json",
            scale_source="试验标尺",
        )
        (tmp_path / "kit_manifest.json").write_text(json.dumps(m), encoding="utf-8")
        dest = pack_kit(tmp_path)
        assert embedded(dest)[1]["cells"][0]["x"] == 1.23
        m["cells_full"] = "../outside.json.gz"
        (tmp_path / "kit_manifest.json").write_text(json.dumps(m), encoding="utf-8")
        with self.assertRaises(ValueError):
            pack_kit(tmp_path)


if __name__ == "__main__":
    unittest.main()
