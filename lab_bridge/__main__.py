"""从配准图像到离线复核、导出和动物级汇总。"""

import argparse
import sys
from importlib import import_module

COMMANDS = {
    "demo": ("demo", "生成合成三通道示例和可直接打开的复核工作台"),
    "prepare": ("auto_prepare_kit", "由已配准通道准备视野包，可同时生成 HTML"),
    "pack": ("pack_review_html", "用现有视野包重新制作单文件 HTML"),
    "summarize": ("summarize_animal_audits", "按动物归并已完成的 JSON 审计单"),
}


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    parser = argparse.ArgumentParser(prog="lab-bridge", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True, metavar="COMMAND")
    for key, (_, help_text) in COMMANDS.items():
        sub.add_parser(key, help=help_text, add_help=False)
    choice = parser.parse_args(args[:1]).command
    module = import_module(f"lab_bridge.{COMMANDS[choice][0]}")
    return module.main(args[1:])


if __name__ == "__main__":
    main()
