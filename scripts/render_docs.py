"""Render trusted repository Markdown as portable local pages for the release ZIP."""

import html
import posixpath
import re

PAGES = (
    "README.md",
    "CONTRIBUTING.md",
    "CHANGELOG.md",
    "docs/guide.md",
    "docs/build.md",
    "docs/provenance.md",
)
STYLE = """
*{box-sizing:border-box}
html{scroll-padding-top:20px}
body{margin:0;color:#162f35;background:#f4f7f6;font:16px/1.8 "Microsoft YaHei UI","PingFang SC",sans-serif}
main,header{width:min(1060px,95vw);margin:auto}
header{display:flex;flex-wrap:wrap;justify-content:space-between;gap:12px;padding:18px 12px}
header a{font-size:15px;text-decoration:none}
main{padding:clamp(16px,4vw,54px);background:white;border-top:4px solid #087965;margin-bottom:28px;
  border-radius:9px;overflow-wrap:anywhere}
h1,h2,h3{line-height:1.42;color:#113c40}h1{margin-top:0;font-size:clamp(26px,4vw,36px)}
h2{padding-bottom:8px;border-bottom:1px solid #d4dfdc;margin-top:36px;font-size:24px}
h3{margin-top:25px;font-size:18px}a{color:#00665b;text-underline-offset:3px}
a:hover{text-decoration:underline}a:focus-visible{outline:3px solid #d78a22;outline-offset:3px}
img{max-width:100%;height:auto;display:block;margin:22px auto;border-radius:7px}
pre,code{font:14px/1.7 Consolas,"SFMono-Regular",monospace}
code{background:#ecf3f0;padding:2px 4px;border-radius:4px}
pre{background:#102e35;color:#edfaf7;border-radius:8px;padding:17px 19px;white-space:pre-wrap}
pre code{background:transparent;padding:0;overflow-wrap:anywhere}
li{margin:7px 0}ol,ul{padding-left:1.6em}
table{width:100%;border-collapse:collapse;font-size:15px;display:block;overflow:auto}
th,td{padding:9px 14px;text-align:left;vertical-align:top;border:1px solid #d4dfdc}
th{background:#eaf3f0}
.toc{background:#f2f7f5;padding:10px 18px;border-radius:7px;margin:12px 0 24px}
.toc ul{margin:0;display:flex;flex-wrap:wrap;gap:2px 20px;padding:0;list-style:none}
.toc li{margin:4px 0;font-size:14px}.toc a{text-decoration:none}
@media(max-width:600px){body{font-size:15px}pre,code{font-size:13px}th,td{padding:6px;min-width:92px}}
@media print{body{background:white}main{border:0;width:100%;padding:0}header,.toc{display:none}}
"""


def slug(text, separator):
    return re.sub(r"[^\w -]", "", text.lower()).replace(" ", separator)


def render(entries, version):
    try:
        from markdown import Markdown
    except ImportError as exc:
        raise SystemExit(
            'Install the build dependencies with python -m pip install ".[dev]"'
        ) from exc
    for path in PAGES:
        md = Markdown(
            extensions=["tables", "fenced_code", "toc", "sane_lists"],
            extension_configs={"toc": {"slugify": slug, "toc_depth": "2-2"}},
        )
        text = entries[path].decode("utf8")
        body = md.convert(text)
        # Only rewrite links, leaving Markdown filenames in code examples intact.
        body = re.sub(r'href="((?![a-z]+:)[^"#]+)\.md(?=["#])', r'href="\1.html', body)
        prefix = "../" if posixpath.dirname(path) else ""
        title = html.escape(text.splitlines()[0].strip("# "))
        nav = (
            f'<header><a href="{prefix}START.html">← 返回离线入口</a>'
            f"<strong>ImageJ 中文版 ＋ lab_bridge &nbsp; v{version}</strong></header>"
        )
        body = body.replace("</h1>", "</h1>\n" + md.toc, 1)
        page = (
            f'<!doctype html><html lang="zh-CN"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">'
            f"<title>{title}</title><style>{STYLE}</style></head><body>{nav}"
            f"<main>{body}</main></body></html>\n"
        )
        entries[path[:-3] + ".html"] = page.encode("utf8")
