"""Check tracked source files for accidental data inclusion and broken local links."""

import json
import re
import subprocess
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

from render_docs import PAGES

ROOT = Path(__file__).resolve().parents[1]
DEMO_FILES = {f"examples/simulated/DEMO-{i:02}.json" for i in range(1, 5)}
APPROVED = DEMO_FILES | {
    "package.json",
    "package-lock.json",
    "examples/animal_group_map.csv",
    "scripts/START.html",
    "imagej/images/about.jpg",
    "imagej/images/microscope.gif",
    "imagej/plugins/MacAdapter.class",
    "imagej/plugins/MacAdapter9.class",
    "docs/media/imagej.png",
    "docs/media/measurement.png",
    "docs/media/review.png",
    "docs/media/review.gif",
    "docs/media/summary.png",
}
SENSITIVE = set(
    "tif tiff ndpi czi dcm svs jpg png gif jpeg webp csv tsv xls xlsx xlsm json jsonl npz npy db "
    "h5 hdf5 gz tar zip jar whl dll class exe pyd log html pt pth onnx ckpt pem key".split()
)
PRIVATE_DIRS = {
    "weights",
    "_vendor_win312",
    "node_modules",
    ".venv",
    "out",
    "dist",
    "build",
    "audits",
    "data",
}
LOCAL_PATH = re.compile(
    r"(?i)(?:[a-z]:[\\/](?:users|documents and settings|home)[\\/]|"
    r"/(?:home|Users)/[A-Za-z_0-9.-]+/|file:///[a-z]:/)"
)


class StartPage(HTMLParser):
    def __init__(self):
        super().__init__()
        self.targets = []
        self.anchors = set()

    def handle_starttag(self, tag, attrs):
        for k, v in attrs:
            if k == "id":
                self.anchors.add(v)
            if k in ("href", "src"):
                self.targets.append(v)


def check_docs(root, files=None):
    """Check links in both the source distribution and the extracted runtime."""
    for file in [root / n for n in ("README.md", "CONTRIBUTING.md", "CHANGELOG.md")] + sorted(
        (root / "docs").glob("*.md")
    ):
        content = file.read_text(encoding="utf8")
        for link in re.findall(r"!?\[[^\]\n]*\]\(([^)\n]+)\)", content):
            url = urlsplit(link)
            if url.scheme in ("http", "https", "mailto"):
                continue
            target = (file.parent / unquote(url.path)).resolve() if url.path else file
            if not (target.is_relative_to(root) and target.is_file()):
                raise ValueError(f"Broken relative link in {file.name}: {link}")
            if files is not None and target.relative_to(root).as_posix() not in files:
                raise ValueError(f"Untracked link target: {link}")
            if url.fragment:
                headings = re.findall(r"^#+ (.+)$", target.read_text(encoding="utf8"), re.M)
                anchors = {re.sub(r"[^\w -]", "", x.lower()).replace(" ", "-") for x in headings}
                if unquote(url.fragment) not in anchors:
                    raise ValueError(f"Unknown anchor: {link}")
    if (root / "START.html").exists():
        home = (root / "START.html").read_text(encoding="utf8")
        if "@@VERSION@@" in home:
            raise ValueError("Version placeholder in start page")
        docs = {}
        for name in ["START.html", *(x[:-3] + ".html" for x in PAGES)]:
            path = (root / name).resolve()
            docs[path] = StartPage()
            docs[path].feed(path.read_text(encoding="utf8"))
        for source, page in docs.items():
            for link in page.targets:
                url = urlsplit(link)
                if url.scheme in ("http", "https") and source.name != "START.html":
                    continue
                target = (source.parent / unquote(url.path)).resolve() if url.path else source
                if not (target.is_relative_to(root) and target.is_file()):
                    raise ValueError(f"Invalid offline link in {source.name}: {link}")
                if (
                    url.fragment
                    and target in docs
                    and unquote(url.fragment) not in docs[target].anchors
                ):
                    raise ValueError(f"Broken HTML anchor in {source.name}: {link}")


def check_examples(root):
    for name in DEMO_FILES:
        doc = json.loads((root / name).read_text(encoding="utf8"))
        if not (
            doc["case_id"] == doc["kit_case_id"] == Path(name).stem
            and doc["scale"]["source"] == "合成演示，非实验标尺"
            and doc["reviewer"] == "自动化模拟复核"
            and doc["overlay"] is None
            and set(doc["sources"]) == {"panck", "dapi", "cd8"}
            and all(
                v["name"] == k and v["width"] == 544 and v["height"] == 320
                for k, v in doc["sources"].items()
            )
        ):
            raise ValueError(f"Expected an automated synthetic demo in {name}")


def main():
    tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode("utf8")
    files = set(filter(None, tracked.split("\0")))
    for name in sorted(files):
        f = ROOT / name
        suffix = f.suffix.lower().lstrip(".")
        if (
            f.is_symlink()
            or not f.is_file()
            or PRIVATE_DIRS.intersection(Path(name).parts)
            or f.name.startswith(".env")
            or (name not in APPROVED and suffix in SENSITIVE)
        ):
            raise ValueError(f"Check before sharing: {name}")
        if name.startswith("imagej/") or suffix in ("jpg", "png", "gif", "class"):
            continue
        if LOCAL_PATH.search(f.read_text(encoding="utf8")):
            raise ValueError(f"Possible personal path in {name}")
    if not APPROVED.issubset(files):
        raise ValueError(f"Missing files: {APPROVED - files}")
    check_examples(ROOT)
    check_docs(ROOT, files)
    print(f"PASS {len(files)} tracked files, documentation links and simulated fixtures")


if __name__ == "__main__":
    main()
