#!/usr/bin/env python3
"""用 pandoc 把教程 Markdown 构建成 EPUB 电子书。

设计原则（与 build_site.py 一致）：
- 不自己实现 Markdown 解析，交给成熟工具（pandoc）；
- 内容只存在于 Markdown，EPUB 是纯派生产物；
- 依赖 pandoc（系统安装：sudo pacman -S pandoc / apt install pandoc）。

章节结构：
- 正文：README 总览 + 15 个单元（unit-00 ~ unit-14），每单元一章；
- 附录：resources/ 下的三个页面（速查卡 / 报错速查 / 参考资料）。

用法：
    python3 tools/build_epub.py            # 生成 epub/ansible-tutor.epub
    python3 tools/build_epub.py --check    # 生成后用 epubcheck 校验（若已安装）
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EPUB_DIR = os.path.join(ROOT, "epub")
EPUB_FILE = os.path.join(EPUB_DIR, "ansible-tutor.epub")
CSS_FILE = os.path.join(ROOT, "tools", "epub_assets", "style.css")

# 章节顺序：(标题, 相对路径)。None 表示用文件内自己的 H1。
UNITS = [
    ("unit-00-setup", "units/unit-00-setup/README.md"),
    ("unit-01-what-is-ansible", "units/unit-01-what-is-ansible/README.md"),
    ("unit-02-inventory", "units/unit-02-inventory/README.md"),
    ("unit-03-adhoc", "units/unit-03-adhoc/README.md"),
    ("unit-04-first-playbook", "units/unit-04-first-playbook/README.md"),
    ("unit-05-variables", "units/unit-05-variables/README.md"),
    ("unit-06-facts", "units/unit-06-facts/README.md"),
    ("unit-07-when", "units/unit-07-when/README.md"),
    ("unit-08-loops", "units/unit-08-loops/README.md"),
    ("unit-09-handlers", "units/unit-09-handlers/README.md"),
    ("unit-10-templates", "units/unit-10-templates/README.md"),
    ("unit-11-roles", "units/unit-11-roles/README.md"),
    ("unit-12-vault", "units/unit-12-vault/README.md"),
    ("unit-13-idempotency", "units/unit-13-idempotency/README.md"),
    ("unit-14-final-project", "units/unit-14-final-project/README.md"),
]

APPENDICES = [
    ("cheatsheet", "resources/cheatsheet.md"),
    ("troubleshooting", "resources/troubleshooting.md"),
    ("references", "resources/references.md"),
]


def find_pandoc() -> str:
    """定位 pandoc；找不到时给出各平台的安装指引。"""
    exe = shutil.which("pandoc")
    if exe:
        return exe
    sys.stderr.write(
        "找不到 pandoc。请先安装：\n"
        "  Arch/CachyOS : sudo pacman -S pandoc\n"
        "  Debian/Ubuntu: sudo apt install pandoc\n"
        "  Fedora       : sudo dnf install pandoc\n"
        "  macOS        : brew install pandoc\n"
        "  Windows      : winget install JohnMacFarlane.Pandoc\n"
    )
    sys.exit(1)


def check_inputs() -> int:
    """确认所有输入文件存在，缺哪个报哪个。"""
    missing = []
    for _title, rel in [("README 总览", "README.md")] + UNITS + APPENDICES:
        p = os.path.join(ROOT, rel)
        if not os.path.exists(p):
            missing.append(rel)
    if not os.path.exists(CSS_FILE):
        missing.append(os.path.relpath(CSS_FILE, ROOT))
    if missing:
        print("缺少输入文件：", file=sys.stderr)
        for m in missing:
            print(f"  - {m}", file=sys.stderr)
        return 1
    return 0


def build(check: bool) -> int:
    pandoc = find_pandoc()
    if check_inputs() != 0:
        return 1

    os.makedirs(EPUB_DIR, exist_ok=True)

    # 输入文件列表：总览在最前，正文居中，附录在后
    inputs = [os.path.join(ROOT, "README.md")]
    inputs += [os.path.join(ROOT, rel) for _t, rel in UNITS]
    inputs += [os.path.join(ROOT, rel) for _t, rel in APPENDICES]

    cmd = [
        pandoc,
        *inputs,
        "-o", EPUB_FILE,
        "--css", CSS_FILE,          # 内联自定义样式
        "--metadata", "title=Ansible 自动化运维实战教程",
        "--metadata", "author=BG1REN",
        "--metadata", "description=在 Pi Agent 下用 qwen4:35b-a3b 模型制作",
        "--metadata", "lang=zh-CN",
        "--metadata", "rights=本教程可自由学习与分享",
        "--table-of-contents",      # 生成目录
        "--toc-depth=2",            # 目录只到二级标题，避免过长
        "--split-level=1",          # 每个 H1 拆成一章（天然匹配单元划分）
    ]

    print("$ " + " ".join(cmd[:3]) + f" ... ({len(inputs)} 个输入文件)")
    rc = subprocess.run(cmd, cwd=ROOT).returncode
    if rc != 0:
        print("pandoc 构建失败", file=sys.stderr)
        return rc

    size_kb = os.path.getsize(EPUB_FILE) // 1024
    print(f"已生成：{os.path.relpath(EPUB_FILE, ROOT)}（{size_kb} KB）")

    if check:
        epubcheck = shutil.which("epubcheck")
        if not epubcheck:
            print("提示：未安装 epubcheck，跳过校验。"
                  "安装后可用 `epubcheck` 验证 EPUB 合法性。")
        else:
            print("$ epubcheck " + EPUB_FILE)
            rc2 = subprocess.run([epubcheck, EPUB_FILE]).returncode
            if rc2 != 0:
                print("epubcheck 发现问题", file=sys.stderr)
                return rc2
            print("epubcheck 校验通过")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description="构建 EPUB 电子书")
    ap.add_argument("--check", action="store_true",
                    help="生成后用 epubcheck 校验（若已安装）")
    args = ap.parse_args()
    return build(args.check)


if __name__ == "__main__":
    sys.exit(main())