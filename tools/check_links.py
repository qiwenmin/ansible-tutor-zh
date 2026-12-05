#!/usr/bin/env python3
"""校验教程内部链接与 lab 文件引用的一致性。
用法: python3 tools/check_links.py
规则:
  - README 中 (../unit-xx/...) 形式的相对链接必须存在
  - `lab/xxx` 反引号引用的文件必须存在（"新建文件"语境的除外，用人工判断）
"""
import glob
import os
import re
import sys

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
problems = 0

for f in sorted(glob.glob(os.path.join(root, "units/*/README.md"))):
    d = os.path.dirname(f)
    rel = os.path.relpath(f, root)
    text = open(f, encoding="utf-8").read()
    for m in re.findall(r"\]\((\.\.?/[^)]+)\)", text):
        target = os.path.normpath(os.path.join(d, m.split("#")[0]))
        if not os.path.exists(target):
            print(f"BROKEN LINK {rel}: {m}")
            problems += 1
    for m in re.findall(r"`(lab/[\w./-]+)`", text):
        # 练习中要求学员"新建"的文件允许不存在
        line_no = next(i for i, l in enumerate(text.splitlines(), 1) if f"`{m}`" in l)
        line = text.splitlines()[line_no - 1]
        if "新建" in line or "自己写" in line:
            continue
        if not os.path.exists(os.path.join(d, m)):
            print(f"MISSING LAB {rel}: {m}")
            problems += 1

print(f"\nlink check done, problems={problems}")
sys.exit(1 if problems else 0)