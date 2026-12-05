#!/usr/bin/env python3
"""校验教程内部链接与 lab 文件引用的一致性。
用法: python3 tools/check_links.py
规则:
  - README 中 (../unit-xx/...)、(resources/...)、(README.md) 等相对链接必须存在
  - `lab/xxx` 反引号引用的文件必须存在（"新建文件"语境的除外，见下方关键词列表）
  - units/*/README.md 的"下一站"链接必须指向真实存在的单元目录
  - Markdown 里 ```yaml 代码块的语法（v0.10.112 起，无 pyyaml 时自动跳过）
  - Markdown 里 ```bash 代码块的语法（v0.10.116 起，`bash -n` 只检查不执行）
  - 讲义引用的 `ansible_*` facts 字段必须在 lab 里真实出现过（v0.10.148 起，
    连接类变量与少量白名单除外）——专治"字段名记错/编造"
"""
import glob
import os
import re
import shutil
import subprocess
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
            # "新建/自己写/创建 exercise"语境的练习文件允许不存在
            if any(k in line for k in ("新建", "自己写", "创建 `exercise", "写 `exercise")):
                continue
            if not os.path.exists(os.path.join(d, m)):
                print(f"MISSING LAB {rel}: {m}")
                problems += 1

print(f"\nlink check done, problems={problems}")

# 3) Markdown 代码块里的 YAML 语法：讲义示例也必须是合法 YAML
yaml_problems = 0
try:
    import yaml
except ImportError:
    yaml = None
    print("yaml block check skipped: 需要 pyyaml")

if yaml is not None:
    for f in md_files:
        rel = os.path.relpath(f, root)
        text = open(f, encoding="utf-8").read()
        for m in re.finditer(r"^```(yaml|yml)[^\n]*\n(.*?)^```", text, re.S | re.M):
            try:
                yaml.safe_load(m.group(2))
            except yaml.YAMLError as e:
                line_no = text[: m.start()].count("\n") + 1
                print(f"BAD YAML BLOCK {rel}:{line_no}: {str(e).splitlines()[0]}")
                yaml_problems += 1
    print(f"yaml block check done, problems={yaml_problems}")

# 4) Markdown 代码块里的 shell 语法：bash -n 只解析不执行，零风险
sh_problems = 0
bash = shutil.which("bash")
if bash is None:
    print("bash block check skipped: 未找到 bash")
else:
    for f in md_files:
        rel = os.path.relpath(f, root)
        text = open(f, encoding="utf-8").read()
        for m in re.finditer(r"^```bash[^\n]*\n(.*?)^```", text, re.S | re.M):
            line_no = text[: m.start()].count("\n") + 1
            r = subprocess.run([bash, "-n"], input=m.group(1),
                               text=True, capture_output=True)
            if r.returncode != 0:
                first = (r.stderr.strip().splitlines() or ["?"])[0]
                print(f"BAD BASH BLOCK {rel}:{line_no}: {first}")
                sh_problems += 1
    print(f"bash block check done, problems={sh_problems}")

# 5) 讲义里引用的 facts 字段必须在 lab 中真实出现过（v0.10.148 起）
#    防止"字段名记错/编造"这类最难被读者发现的错误。
#    排除两类：① inventory 连接变量（ansible_host/user/...）；② 讲稿里的占位/概念名。
CONN_VARS = {
    "connection", "host", "user", "port", "shell", "python_interpreter",
    "python_path", "become", "sudo_user", "vault_id", "transport",
}
ALLOWED_MENTIONS = {
    "core",          # ansible_core 是软件包名，不是 facts 字段
    "local_facts",   # 旧写法，unit-06 特意提及
    "distribution_major_version",  # 字段表里列出的常见字段（本 lab 未用到）
    "xxx",           # 占位符
}
lab_text = ""
for f in glob.glob(os.path.join(root, "units", "**", "*.yml"), recursive=True):
    lab_text += open(f, encoding="utf-8").read()
field_problems = 0
for f in md_files:
    rel = os.path.relpath(f, root)
    text = open(f, encoding="utf-8").read()
    for name in sorted(set(re.findall(r"\bansible_([a-z0-9_]+)\b", text))):
        if name in CONN_VARS or name in ALLOWED_MENTIONS:
            continue
        if name not in lab_text:
            print(f"UNKNOWN FACT {rel}: ansible_{name}（讲义引用但任何 lab 都没出现过）")
            field_problems += 1
print(f"facts field check done, problems={field_problems}")

sys.exit(1 if problems or yaml_problems or sh_problems or field_problems else 0)
