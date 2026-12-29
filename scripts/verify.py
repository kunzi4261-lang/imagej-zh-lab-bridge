"""Exercise the actual JAR, installed wheel and portable demo outside the source tree."""

import argparse
import hashlib
import json
import os
import sys
import tempfile
import zipfile
from pathlib import Path

from build import OUTPUT, ROOT, VERSION, jdk, run
from check_repo import check_docs, check_examples

BUNDLE = f"imagej-zh-lab-bridge-{VERSION}"
WHEEL = f"lab_bridge-{VERSION}-py3-none-any.whl"
PYTHON = [sys.executable, "-B", "-X", "utf8"]
ROLES = ("panck", "cd8", "dapi")


def require(ok, message):
    if not ok:
        raise RuntimeError(message)


def check_bundle(dist, work):
    names = (BUNDLE + ".zip", WHEEL, "ij.jar")
    sums = (dist / "SHA256SUMS").read_text(encoding="ascii").splitlines()
    require(
        sorted(sums)
        == sorted(hashlib.sha256((dist / n).read_bytes()).hexdigest() + "  " + n for n in names),
        "Artifact names or digests do not match SHA256SUMS",
    )
    with zipfile.ZipFile(dist / names[0]) as z:
        paths = z.namelist()
        require(len(paths) == len(set(paths)), "Duplicate ZIP entry")
        for member in paths:
            require(
                member.startswith(BUNDLE + "/")
                and ".." not in member.split("/")
                and "\\" not in member
                and ":" not in member,
                "Unexpected ZIP path",
            )
            name = member[len(BUNDLE) + 1 :]
            require(
                name
                in (
                    "ij.jar",
                    WHEEL,
                    "LICENSE",
                    "README.md",
                    "README.html",
                    "CONTRIBUTING.html",
                    "CHANGELOG.html",
                    "CONTRIBUTING.md",
                    "CHANGELOG.md",
                    "Start-ImageJ.bat",
                    "start-imagej.sh",
                    "imagej/LICENSE.txt",
                    "imagej/THIRD_PARTY_NOTICES.txt",
                    "plugins/README.txt",
                    "examples/animal_group_map.csv",
                    "demo/review_studio.html",
                    "demo/summary.html",
                    "START.html",
                )
                or name in {f"examples/simulated/DEMO-{i:02}.json" for i in range(1, 5)}
                or name.startswith(("docs/", "macros/"))
                or name in {f"demo/lab_bridge_input/{role}.tif" for role in ROLES},
                f"Unexpected release file {name}",
            )
        for key in names[1:]:
            require(z.read(BUNDLE + "/" + key) == (dist / key).read_bytes(), f"Wrong copy of {key}")
        require(z.testzip() is None, "ZIP CRC failed")
        z.extractall(work)
    release = work / BUNDLE
    check_docs(release)
    check_examples(release)
    for name in (
        "Start-ImageJ.bat",
        "start-imagej.sh",
        "README.md",
        "docs/media/review.gif",
        "imagej/LICENSE.txt",
        "imagej/THIRD_PARTY_NOTICES.txt",
        "LICENSE",
    ):
        require((release / name).stat().st_size > 0, "Missing file " + name)
    require(
        "模拟" in (release / "demo/summary.html").read_text(encoding="utf8"), "Missing demo report"
    )
    return release


def check_java(jar, work, gui):
    with zipfile.ZipFile(jar) as z:
        for key in (
            "ij/ImageJ.class",
            "ij/Chinese.class",
            "ij/plugin/LabBridgeExporter.class",
            "META-INF/LICENSE",
            "META-INF/LICENSE.txt",
            "META-INF/THIRD_PARTY_NOTICES.txt",
        ):
            require(z.read(key), f"Missing JAR resource {key}")
        require(b"Main-Class: ij.ImageJ" in z.read("META-INF/MANIFEST.MF"), "Not runnable")
        require(b"ij.plugin.LabBridgeExporter" in z.read("IJ_Props.txt"), "No export menu")
    jar = os.path.relpath(jar, work)
    tests = Path(os.path.relpath(ROOT / "tests/java", work))
    run(
        [
            jdk("javac"),
            "-encoding",
            "UTF-8",
            "--release",
            "8",
            "-proc:none",
            "-cp",
            jar,
            "-d",
            ".",
            tests / "BridgeCheck.java",
            tests / "MenuCheck.java",
        ],
        cwd=work,
    )
    java = [jdk("java"), "-Duser.home=.", "-cp", os.pathsep.join((str(jar), "."))]
    run([*java, "-Djava.awt.headless=true", "BridgeCheck", "."], cwd=work, timeout=60)
    if gui:
        flags = (
            ["-Dfile.encoding=GBK", "-Duser.language=zh", "-Duser.country=CN"]
            if os.name == "nt"
            else []
        )
        run([*java, *flags, "MenuCheck"], cwd=work, timeout=60)
        for language in ("zh", "en"):
            dest = f"measure-{language}.txt"
            run(
                [
                    jdk("java"),
                    "-Duser.home=.",
                    *flags,
                    "-Dimagej.english=" + ("true" if language == "en" else "false"),
                    "-jar",
                    jar,
                    "-batch",
                    tests / "Measure.ijm",
                    dest,
                ],
                cwd=work,
                timeout=60,
            )
            actual = (work / dest).read_text(encoding="ascii").splitlines()
            require(actual == ["area=120", "mean=255"], "English macro keys failed in " + language)
        print("PASS Set Measurements and Measure macros with both display languages")


def check_pixels(work, kit):
    import numpy as np
    import tifffile

    y, x = np.mgrid[:64, :84]
    mask = ((x - 15) ** 2 + (y - 24) ** 2 <= 49) | ((x - 65) ** 2 + (y - 37) ** 2 <= 36)
    expected = {
        "panck": np.where((x >= 12) & (x < 55) & (y >= 8) & (y < 48), 53001, 7).astype("uint16"),
        "cd8": np.where(mask, np.where(x < 40, 255, 17), 0).astype("uint8"),
        "dapi": np.where(mask, 65535, 0).astype("uint16"),
    }
    for role, plane in expected.items():
        for f in (work / "lab_bridge_input" / (role + ".tif"), kit / f"channel_{role}.tif"):
            got = tifffile.imread(f)
            np.testing.assert_array_equal(got, plane)
            require(got.dtype.name == plane.dtype.name, f"{role} bit depth changed")
            require(b"PRIVATE-" not in f.read_bytes(), "Private field in exported file")
    meta = json.loads((kit / "kit_meta.json").read_text(encoding="utf8"))
    require(meta["n_cells"] == 2 and meta["scale_status"] == "pixel_only", "Java handoff mismatch")
    print("PASS Java TIFF -> installed Python package: every channel and pixel verified")


def check_python(dist, work, java, browser):
    installed = work / "site"
    env = dict(os.environ, PYTHONPATH=str(installed), PIP_DISABLE_PIP_VERSION_CHECK="1")
    for key in ("TMP", "TEMP", "TMPDIR"):
        env[key] = str(work)
    run(
        [
            *PYTHON,
            "-m",
            "pip",
            "install",
            "--no-deps",
            "--no-compile",
            "--no-index",
            "--target",
            installed,
            dist / WHEEL,
        ],
        cwd=work,
        env=env,
    )
    run(
        [
            *PYTHON,
            "-c",
            "import lab_bridge, pathlib; "
            "assert pathlib.Path(lab_bridge.__file__).resolve().is_relative_to(pathlib.Path('site').resolve())",
        ],
        cwd=work,
        env=env,
    )

    def cli(*args):
        run([*PYTHON, "-m", "lab_bridge", *args], cwd=work, env=env, timeout=120)

    cli("demo", "--output-dir", "fixture")
    demo = work / "fixture/review/review_studio.html"
    cli("pack", "--kit", "fixture/review", "--output", "again.html")
    require(demo.read_bytes() == (work / "again.html").read_bytes(), "Repacked data changed")
    if java:
        for role in ROLES:
            require((dist / f"demo/lab_bridge_input/{role}.tif").is_file(), f"Missing {role} demo")
        # The bundled demo may have been built on a different NumPy/OpenCV version.
        demo = dist / "demo/review_studio.html"
        cli(
            "summarize",
            "--audits",
            dist / "examples/simulated",
            "--map",
            dist / "examples/animal_group_map.csv",
            "--simulated",
            "--output-dir",
            "example-report",
        )
        report = (work / "example-report/动物复核总结单.html").read_text(encoding="utf8")
        require(
            report == (dist / "demo/summary.html").read_text(encoding="utf8"),
            "Packaged report differs",
        )
    require("bridge-preload" in demo.read_text(encoding="utf8"), "No preloaded demo data")
    source = "lab_bridge_input" if java else "fixture/lab_bridge_input"
    cli(
        "prepare",
        "--input-dir",
        source,
        "--pixel-only-mode",
        "--fast-watershed",
        "--pack-html",
        "--field-id",
        "TEST-01",
        "--output-dir",
        "pixels",
    )
    if java:
        check_pixels(work, work / "pixels")
    if browser:
        if java:
            run(
                ["node", ROOT / "tests/test_release_browser.cjs", dist],
                cwd=work,
                # On POSIX, Chromium creates a length-limited socket under TMPDIR.
                # Use the system temp location instead of the nested pip work tree.
                env=env if os.name == "nt" else None,
                timeout=120,
            )
        for page, name, sample in (
            (demo, "physical", "DEMO-01"),
            (work / "pixels/review_studio.html", "pixels", "TEST-01"),
        ):
            out = work / f"browser-{name}"
            run(
                ["node", ROOT / "tests/test_studio_browser.cjs", page, out, sample],
                cwd=work,
                timeout=210,
            )
            mapping = work / f"{name}.csv"
            mapping.write_text(f"case_id,animal_id,group\n{sample},SIM-01,A\n", encoding="utf8")
            cli(
                "summarize",
                "--audits",
                out,
                "--map",
                mapping,
                "--simulated",
                "--output-dir",
                f"summary-{name}",
            )
            report = work / f"summary-{name}/动物复核总结单.html"
            require("模拟" in report.read_text(encoding="utf8"), "Missing simulated warning")
    print("PASS installed wheel, preloaded demo, repack and pixel-only preparation")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dist", type=Path, default=OUTPUT)
    only = parser.add_mutually_exclusive_group()
    only.add_argument("--java-only", action="store_true")
    only.add_argument("--bridge-only", action="store_true")
    parser.add_argument(
        "--gui", action="store_true", help="exercise the native AWT menu on a desktop"
    )
    parser.add_argument(
        "--browser", action="store_true", help="use Playwright for a full offline round trip"
    )
    opts = parser.parse_args()
    if (opts.java_only and opts.browser) or (opts.bridge_only and opts.gui):
        parser.error("Selected test needs the other component")
    dist = opts.dist.resolve()
    OUTPUT.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".test-", dir=OUTPUT) as tmp:
        work = Path(tmp)
        if not opts.bridge_only and not opts.java_only:
            dist = check_bundle(dist, work)
        if not opts.bridge_only:
            check_java(dist / "ij.jar", work, opts.gui)
        if not opts.java_only:
            check_python(dist, work, not opts.bridge_only, opts.browser)
    print("PASS all selected artifact checks")


if __name__ == "__main__":
    main()
