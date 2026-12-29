"""Cross-platform release build. Run from any directory using Python 3.11+."""

import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import tomllib
import zipfile
from pathlib import Path

from check_repo import check_examples
from render_docs import PAGES, render

ROOT = Path(__file__).resolve().parents[1]
IMAGEJ = ROOT / "imagej"
VERSION = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]["version"]
OUTPUT = ROOT / "dist"
STAMP = (2020, 1, 1, 0, 0, 0)


def run(args, cwd=ROOT, **kwargs):
    print("+", " ".join(map(str, args)), flush=True)
    proc = subprocess.run(args, cwd=cwd, **kwargs)
    if proc.returncode:
        if proc.stdout:
            print(proc.stdout, file=sys.stderr)
        raise SystemExit(f"Command failed with exit status {proc.returncode}")


def jdk(tool):
    home = os.environ.get("JAVA_HOME")
    exe = tool + (".exe" if os.name == "nt" else "")
    binary = Path(home) / "bin" / exe if home else shutil.which(exe)
    if not binary or not Path(binary).is_file():
        raise SystemExit(f"Missing {tool}. Install JDK 11 and check JAVA_HOME or PATH.")
    return str(binary)


def write_zip(target, entries):
    """Sort, use fixed timestamps and never include the developer's working directory."""
    with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name, data in sorted(entries.items()):
            entry = zipfile.ZipInfo(name, STAMP)
            entry.create_system = 3
            entry.external_attr = (0o100755 if name.endswith(".sh") else 0o100644) << 16
            archive.writestr(entry, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)


def build_jar(work, output):
    classes = work / "classes"
    classes.mkdir()
    args = work / "java-sources.txt"
    source_files = sorted(p.relative_to(IMAGEJ).as_posix() for p in (IMAGEJ / "ij").rglob("*.java"))
    args.write_text("".join(f'"{name}"\n' for name in source_files), encoding="ascii")
    # JDK 11 may decode absolute command-line arguments with the Windows ANSI code page.
    # Pass only relative ASCII arguments, including when the checkout path is Chinese.
    classpath = os.path.relpath(classes, IMAGEJ)
    run(
        [
            jdk("javac"),
            "-J-Duser.language=en",
            "-J-Dfile.encoding=UTF-8",
            "-encoding",
            "UTF-8",
            "--release",
            "8",
            "-proc:none",
            "-classpath",
            classpath,
            "-d",
            classpath,
            "@" + os.path.relpath(args, IMAGEJ),
        ],
        cwd=IMAGEJ,
    )
    entries = {p.relative_to(classes).as_posix(): p.read_bytes() for p in classes.rglob("*.class")}
    entries["META-INF/MANIFEST.MF"] = b"Manifest-Version: 1.0\r\nMain-Class: ij.ImageJ\r\n\r\n"
    entries["META-INF/LICENSE"] = (ROOT / "LICENSE").read_bytes()
    for name in ("LICENSE.txt", "THIRD_PARTY_NOTICES.txt"):
        entries["META-INF/" + name] = (IMAGEJ / name).read_bytes()
    entries["IJ_Props.txt"] = (IMAGEJ / "IJ_Props.txt").read_bytes()
    for name in ("microscope.gif", "about.jpg"):
        entries[name] = (IMAGEJ / "images" / name).read_bytes()
    for name in ("MacAdapter.class", "MacAdapter9.class"):
        entries["ij/plugin/" + name] = (IMAGEJ / "plugins" / name).read_bytes()
    for path in (IMAGEJ / "macros").iterdir():
        if path.suffix in (".ijm", ".src", ".txt"):
            entries["macros/" + path.name] = path.read_bytes()
    jar = output / "ij.jar"
    write_zip(jar, entries)
    return jar


def build_wheel(work, output):
    # Build a fresh copy so stale egg-info, local models and experimental files can't leak in.
    src = work / "wheel-src"
    pkg = src / "lab_bridge"
    pkg.mkdir(parents=True)
    for name in ("pyproject.toml", "LICENSE"):
        shutil.copyfile(ROOT / name, src / name)
    for path in (ROOT / "lab_bridge").iterdir():
        if path.suffix == ".py" or path.name in ("README.md", "studio_template.tpl"):
            shutil.copyfile(path, pkg / path.name)
    # Call the local PEP 517 backend directly. Avoid deep pip cache paths on Windows.
    run(
        [
            sys.executable,
            "-B",
            "-X",
            "utf8",
            "-c",
            "import sys; from setuptools.build_meta import build_wheel; build_wheel(sys.argv[1])",
            output,
        ],
        cwd=src,
        env={**os.environ, "SOURCE_DATE_EPOCH": "1577836800"},
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        encoding="utf8",
        errors="replace",
    )
    (wheel,) = output.glob("*.whl")
    with zipfile.ZipFile(wheel) as archive:
        if "lab_bridge/studio_template.tpl" not in archive.namelist():
            raise RuntimeError("Missing browser template in wheel")
    return wheel


def make_bundle(work, output, jar, wheel):
    check_examples(ROOT)
    name = f"imagej-zh-lab-bridge-{VERSION}"
    demo = work / "demo"
    run([sys.executable, "-B", "-X", "utf8", "-m", "lab_bridge", "demo", "--output-dir", demo])
    entries = {"ij.jar": jar.read_bytes(), wheel.name: wheel.read_bytes()}
    for key in (
        "LICENSE",
        *PAGES,
        "imagej/LICENSE.txt",
        "imagej/THIRD_PARTY_NOTICES.txt",
        "examples/animal_group_map.csv",
    ):
        entries[key] = (ROOT / key).read_bytes()
    render(entries, VERSION)
    for i in range(1, 5):
        key = f"examples/simulated/DEMO-{i:02}.json"
        entries[key] = (ROOT / key).read_bytes()
    report = work / "summary"
    run(
        [
            sys.executable,
            "-B",
            "-X",
            "utf8",
            "-m",
            "lab_bridge",
            "summarize",
            "--audits",
            ROOT / "examples/simulated",
            "--map",
            ROOT / "examples/animal_group_map.csv",
            "--simulated",
            "--output-dir",
            report,
        ]
    )
    entries["demo/summary.html"] = (
        (report / "动物复核总结单.html").read_bytes().replace(b"\r\n", b"\n")
    )
    for key in ("start-imagej.sh", "Start-ImageJ.bat", "START.html"):
        text = (ROOT / "scripts" / key).read_text(encoding="utf8").replace("@@VERSION@@", VERSION)
        entries[key] = (text.replace("\n", "\r\n") if key.endswith(".bat") else text).encode()
    for key in ("imagej.png", "measurement.png", "review.png", "review.gif", "summary.png"):
        entries["docs/media/" + key] = (ROOT / "docs/media" / key).read_bytes()
    entries["demo/review_studio.html"] = (demo / "review/review_studio.html").read_bytes()
    for role in ("panck", "cd8", "dapi"):
        key = f"lab_bridge_input/{role}.tif"
        entries["demo/" + key] = (demo / key).read_bytes()
    with zipfile.ZipFile(jar) as archive:
        for key in archive.namelist():
            if key.startswith("macros/"):
                entries[key] = archive.read(key)
    entries["plugins/README.txt"] = b"Place your ImageJ 1.x plugins here.\r\n"
    write_zip(output / (name + ".zip"), {f"{name}/{k}": v for k, v in entries.items()})


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--target", choices=("all", "imagej", "bridge"), default="all")
    cli.add_argument("--test", action="store_true", help="run Python and Java integration checks")
    opts = cli.parse_args()
    OUTPUT.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".build-", dir=OUTPUT) as temp:
        work = Path(temp)
        out = work / "artifacts"
        out.mkdir()
        if opts.target != "bridge":
            jar = build_jar(work, out)
        if opts.target != "imagej":
            wheel = build_wheel(work, out)
        if opts.target == "all":
            make_bundle(work, out, jar, wheel)
            sums = [
                hashlib.sha256(p.read_bytes()).hexdigest() + "  " + p.name
                for p in sorted(out.iterdir())
            ]
            (out / "SHA256SUMS").write_text("\n".join(sums) + "\n", encoding="ascii", newline="\n")
        if opts.test:
            python = [sys.executable, "-B", "-X", "utf8"]
            if opts.target != "imagej":
                run([*python, "-m", "unittest", "discover", "-s", "tests"])
            flags = {"all": [], "imagej": ["--java-only"], "bridge": ["--bridge-only"]}
            run([*python, ROOT / "scripts/verify.py", "--dist", out, *flags[opts.target]])
        for artifact in sorted(out.iterdir()):
            artifact.replace(OUTPUT / artifact.name)
            print(OUTPUT / artifact.name)


if __name__ == "__main__":
    main()
