#!/usr/bin/env python3
"""校验教程内部链接与 lab 文件引用的一致性。
用法: python3 tools/check_links.py
规则:
  - README 中 (../unit-xx/...)、(resources/...)、(README.md) 等相对链接必须存在
  - `lab/xxx` 反引号引用的文件必须存在（"新建文件"语境的除外，用人工判断）
  - units/*/README.md 的"下一站"链接必须指向真实存在的单元目录
"""
import glob
import os
import re
import sys

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
problems = 0

md_files = sorted(glob.glob(os.path.join(root, "units/*/README.md")))
md_files += sorted(glob.glob(os.path.join(root, "resources/*.md")))
md_files += [os.path.join(root, "README.md")]

for f in md_files:
    d = os.path.dirname(f)
    rel = os.path.relpath(f, root)
    text = open(f, encoding="utf-8").read()
    lines = text.splitlines()

    # 1) 相对链接（跳过 http(s):// 与 mailto:）
    for m in re.findall(r"\]\(([^)]+)\)", text):
        if m.startswith(("http://", "https://", "mailto:", "#")):
            continue
        target = m.split("#")[0]
        if not target:
            continue
        full = os.path.normpath(os.path.join(d, target))
        if not os.path.exists(full):
            print(f"BROKEN LINK {rel}: {m}")
            problems += 1

    # 2) lab/ 反引号引用（仅对 units 下的 README 有意义）
    if "/units/" in rel.replace(os.sep, "/"):
        for m in re.findall(r"`(lab/[\w./-]+)`", text):
            # 练习中要求学员"新建"的文件允许不存在
            line_no = next(i for i, l in enumerate(lines, 1) if f"`{m}`" in l)
            line = lines[line_no - 1]
            if "新建" in line or "自己写" in line:
                continue
            if not os.path.exists(os.path.join(d, m)):
                print(f"MISSING LAB {rel}: {m}")
                problems += 1

print(f"\nlink check done, problems={problems}")
sys.exit(1 if problems else 0)