#!/usr/bin/env python3
"""校验教程中所有 lab YAML 文件的语法。
用法: python3 tools/validate_lab.py
需要 pyyaml: pip install pyyaml
"""
import glob
import os
import sys

try:
    import yaml
except ImportError:
    print("需要 pyyaml：pip install pyyaml")
    sys.exit(2)

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
files = sorted(glob.glob(os.path.join(root, "units", "**", "*.yml"), recursive=True))
# 只扫 units/ 下的 yml，避免把工具/配置类文件误计入

TAB = "\t"
errors = 0
for f in files:
    rel = os.path.relpath(f, root)
    raw = open(f, encoding="utf-8").read()
    for i, line in enumerate(raw.splitlines(), 1):
        stripped = line.lstrip(" ")
        if stripped.startswith(TAB):
            print(f"FAIL {rel}:{i}: 缩进用了 Tab（YAML 只允许空格）")
            errors += 1
    try:
        docs = list(yaml.safe_load_all(open(f, encoding="utf-8")))
        if not any(d is not None for d in docs):
            print(f"WARN {rel}: 空文件")
    except yaml.YAMLError as e:
        errors += 1
        print(f"FAIL {rel}: {e}")

print(f"\nchecked {len(files)} files, errors={errors}")
sys.exit(1 if errors else 0)