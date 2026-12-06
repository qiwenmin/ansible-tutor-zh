#!/usr/bin/env python3
"""校验教程内部链接与 lab 文件引用的一致性。
用法: python3 tools/check_links.py
规则:
  - README 中 (../unit-xx/...)、(resources/...)、(README.md) 等相对链接必须存在
  - `lab/xxx` 反引号引用的文件必须存在（"新建文件"语境的除外，见下方关键词列表）
  - units/*/README.md 的"下一站"链接必须指向真实存在的单元目录
  - Markdown 里 ```yaml 代码块的语法（v0.10.112 起，无 pyyaml 时自动跳过）
  - Markdown 里 ```bash 代码块：`bash -n` 语法校验（v0.10.116 起，只检查不执行），
    并单独报出"含 <占位符> 却标成 bash"的块（v0.10.153 起）
  - 讲义引用的 `ansible_*` facts 字段必须在 lab 里真实出现过（v0.10.148 起，
    连接类变量与少量白名单除外）——专治"字段名记错/编造"
  - 顶层 README 路线图的单元数、时长与单元 README 的"预计时长"一致（v0.10.150 起）
  - 各 README 练习/自测小节的题目编号必须 1..n 连续（v0.10.159 起）
  - playbook 的 hosts 必须能在本教程的清单里解析到（v0.10.166 起）
  - 交叉引用的 "unit-NN · 标题" 必须与真实单元目录/标题一致（v0.10.172 起）
  - 讲义里"练习 N / 自测 N"的编号不能超过该单元实际题目数（v0.10.179 起）
  - 代码围栏必须标注语言且正确配对（v0.10.186 起）
  - lab 产物目录命名约定（v0.10.169 起）：units/unit-NN-*/lab/** 里出现的
    /tmp/labX 必须满足 X == NN，避免学员照着 lab 跑时产物散落到别处。
  - 练习答案文件约定（v0.10.207 起）：讲义练习里提到"写 exercise.yml / 新文件"并说
    "见 lab/exercise-answer.yml"的单元，lab/ 下必须真的有这个文件。
  - lab YAML 里出现 Tab 缩进（v0.10.209 起）：直接报行号。
    （YAML 解析器也会报，但报错信息不含行号指向，这里补一条"可读版"。）
  - 单元必须有可运行的 lab（v0.10.222 起）：unit-01（纯概念）/unit-03（纯 ad-hoc）
    是有意例外，其余单元的 lab/ 必须存在且非空。
  - 单元结尾必须有"下一站"或结业提示（v0.10.223 起）——线性教程不能断链。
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
        lab_dir = os.path.join(os.path.dirname(f), "lab")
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
            body = m.group(1)
            has_placeholder = any(
                "<" in l and ">" in l and not l.strip().startswith("#")
                for l in body.splitlines())
            if r.returncode != 0:
                first = (r.stderr.strip().splitlines() or ["?"])[0]
                # 含 <占位符> 的块本来就不可能被 bash -n 通过，报成"占位符问题"更准确
                kind = "PLACEHOLDER IN BASH BLOCK" if has_placeholder else "BAD BASH BLOCK"
                extra = "" if has_placeholder else "（若是笔误请修语法；若本就不可执行请改用 ```text）"
                print(f"{kind} {rel}:{line_no}: {first}{extra}")
                sh_problems += 1
            elif has_placeholder:
                print(f"PLACEHOLDER IN BASH BLOCK {rel}:{line_no}: 含 <占位符> 的命令建议改用 ```text")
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
inv_text = ""
for f in glob.glob(os.path.join(root, "units", "**", "inventory*"), recursive=True):
    inv_text += open(f, encoding="utf-8").read()
field_problems = 0
for f in md_files:
    rel = os.path.relpath(f, root)
    text = open(f, encoding="utf-8").read()
    for name in sorted(set(re.findall(r"\bansible_([a-z0-9_]+)\b", text))):
        if name in CONN_VARS or name in ALLOWED_MENTIONS:
            continue
        if name not in lab_text:
            # 打印匹配到的原文片段，便于人工判断是"字段记错"还是"散文里提到"
            ctx = ""
            for line in text.splitlines():
                if re.search(r"\bansible_" + name + r"\b", line):
                    ctx = line.strip()[:70]
                    break
            print(f"UNKNOWN FACT {rel}: ansible_{name}  [{ctx}]")
            field_problems += 1
print(f"facts field check done, problems={field_problems}")

# 6) README 路线图与单元 README 的元信息一致性（v0.10.150 起）
#    检查两件事：① 每个单元 README 的"预计时长"与顶层 README 表格一致；
#    ② 顶层 README 的"目录约定"里提到的资源文件都真实存在。
meta_problems = 0
top = open(os.path.join(root, "README.md"), encoding="utf-8").read()
roadmap = {}
for m in re.finditer(r"^\|\s*[一二三]、[^|]+\|\s*(\d+)\s*\|([^|]+)\|\s*(\d+)\s*min\s*\|$",
                     top, re.M):
    roadmap[m.group(1).strip()] = (m.group(2).strip(), int(m.group(3)))
unit_dirs = sorted(glob.glob(os.path.join(root, "units", "unit-*")))
if len(roadmap) != len(unit_dirs):
    print(f"ROADMAP MISMATCH README: 表格 {len(roadmap)} 行 vs units/ {len(unit_dirs)} 个目录")
    meta_problems += 1
for d in unit_dirs:
    num = os.path.basename(d).split("-")[1]
    readme = os.path.join(d, "README.md")
    if not os.path.exists(readme):
        print(f"MISSING README {os.path.relpath(readme, root)}")
        meta_problems += 1
        continue
    text = open(readme, encoding="utf-8").read()
    m = re.search(r"\*\*预计时长\*\*：(\d+)\s*分钟", text)
    if num not in roadmap:
        print(f"ROADMAP MISSING {num}")
        meta_problems += 1
        continue
    if m and int(m.group(1)) != roadmap[num][1]:
        print(f"DURATION MISMATCH unit-{num}: README 说 {m.group(1)} 分钟，路线图说 {roadmap[num][1]} 分钟")
        meta_problems += 1
print(f"roadmap/meta check done, problems={meta_problems}")

# 7) 练习/思考题编号连续性（v0.10.159 起）
#    只检查 "## N. 练习" / "## N. 自测" 小节里"题目列表"的编号（1..n 连续），
#    <details> 内的参考答案不参与统计。
num_problems = 0
for f in md_files:
    rel = os.path.relpath(f, root)
    text = open(f, encoding="utf-8").read()
    for m in re.finditer(r"^##\s*\d+\.\s*(?:练习|自测|结业自测)(?:\n| )", text, re.M):
        sec = text[m.end():]
        sec = re.split(r"^---$", sec, maxsplit=1, flags=re.M)[0]
        sec = sec.split("<details>")[0]
        nums = [int(x) for x in re.findall(r"^(\d+)\.\s", sec, re.M)]
        if not nums:
            continue
        if nums != list(range(1, len(nums) + 1)):
            print(f"BAD NUMBERING {rel}: 题目编号 {nums}（应为 1..{len(nums)}）")
            num_problems += 1
print(f"exercise numbering check done, problems={num_problems}")

# 8) playbook 的 hosts 必须能在本单元清单里解析到（v0.10.166 起）
#    本教程全部使用本地回环清单，host/group 名字对不上是最常见的"跑不起来"原因。
#    清单里实际定义的名字（unit-02 的示例清单 + 各单元 lab 清单）：
KNOWN_GROUPS = {
    "all", "ungrouped", "workstations", "mybox", "localhost",
    # unit-02 的教学示例清单（inventory.yml / inventory.ini）里出现的名字
    "webservers", "dbservers", "production",
}
play_problems = 0
for f in sorted(glob.glob(os.path.join(root, "units", "**", "*.yml"), recursive=True)):
    rel = os.path.relpath(f, root)
    if yaml is None:
        print("playbook host check skipped: 需要 pyyaml")
        break
    try:
        docs = list(yaml.safe_load_all(open(f, encoding="utf-8")))
    except yaml.YAMLError:
        continue    # 语法问题交给 validate_lab 报
    if not docs:
        continue
    for doc in docs:
        if not isinstance(doc, list):
            continue
        for play in doc:
            if not isinstance(play, dict) or "hosts" not in play:
                continue
            for token in str(play["hosts"]).replace(":", " ").split():
                if token.startswith("!"):
                    continue    # 排除语法（:group、!all 等）不校验
                if token in KNOWN_GROUPS:
                    continue
                # 退一步：任何 lab/README 里出现过的组名/主机名也算认得
                if token in inv_text:
                    continue
                print(f"UNKNOWN HOST/GROUP {rel}: {token}（不在 KNOWN_GROUPS，也未在任何清单/讲义里出现）")
                play_problems += 1
print(f"playbook host check done, problems={play_problems}")

# 9) lab 产物目录命名约定（v0.10.169 起）
#    教程承诺"产物统一写在 /tmp/lab* 下"，但没规定编号规则；
#    约定 /tmp/lab<NN> 与单元号一致，既好清理又好排查。
path_problems = 0
for f in sorted(glob.glob(os.path.join(root, "units", "unit-*", "lab", "**", "*"),
                          recursive=True)):
    if not os.path.isfile(f):
        continue
    if not f.endswith((".yml", ".yaml", ".j2", ".sh")):
        continue
    rel = os.path.relpath(f, root)
    # 从路径里取 unit-NN 的 NN（lab 下可能有 roles/<name>/tasks 等更深的层级）
    mm = re.search(r"unit-(\d+)", rel)
    if not mm:
        continue
    num = mm.group(1)
    text = open(f, encoding="utf-8", errors="ignore").read()
    for m in sorted(set(re.findall(r"/tmp/lab(\d+)", text))):
        if m.lstrip("0") != num.lstrip("0"):   # lab4 与 lab04 视为同一个
            print(f"LAB PATH MISMATCH {rel}: 用了 /tmp/lab{m}，但本单元编号是 {num}"
                  f"（约定：lab 产物目录编号应与单元号一致）")
            path_problems += 1
print(f"lab path convention check done, problems={path_problems}")

# 10) 交叉引用必须指向真实单元，且"unit-NN 标题"形式必须与真实目录名一致（v0.10.172 起）
ref_problems = 0
unit_titles = {}
for d in unit_dirs:
    n = os.path.basename(d).split("-")[1]
    head = open(os.path.join(d, "README.md"), encoding="utf-8").readline().strip()
    m = re.match(r"#\s*Unit\s+(\d+)\s*·\s*(.+)$", head)
    unit_titles[n] = m.group(2).strip() if m else None
for f in md_files:
    rel = os.path.relpath(f, root)
    text = open(f, encoding="utf-8").read()
    # 只匹配紧跟在 "·" 之后、以中文/冒号收尾的标题片段（不含目录名里的连字符）
    for m in re.finditer(r"unit-(\d\d)\s*·\s*([^\n\]]+?)(?=·|：|，|。|\)|\]|$)", text):
        n, title = m.group(1), m.group(2).strip()
        if len(title) < 2:
            continue
        want = unit_titles.get(n)
        if want is None:
            print(f"BAD UNIT REF {rel}: unit-{n} 不存在")
            ref_problems += 1
        elif not want.startswith(title):
            print(f"BAD UNIT TITLE {rel}: 写成 [unit-{n} · {title}]，实际标题是 [{want}]")
            ref_problems += 1
print(f"unit reference check done, problems={ref_problems}")

# 11) 讲义里"练习 N"的编号必须存在（v0.10.179 起）
#     只认"练习/自测 N"这种明确指代，避免误伤"练习一下"这类散文。
xref_problems = 0
for f in md_files:
    rel = os.path.relpath(f, root)
    text = open(f, encoding="utf-8").read()
    counts = {}
    for m in re.finditer(r"^##\s*\d+\.\s*(?:练习|自测|结业自测)", text, re.M):
        sec = re.split(r"^---$", text[m.end():], maxsplit=1, flags=re.M)[0].split("<details>")[0]
        counts[rel] = len(re.findall(r"^\d+\.\s", sec, re.M))
    if not counts.get(rel):
        continue
    # 只检查本单元内的小节级指代（"unit-NN 练习 M" 这种跨单元引用不在这里管）
    for m in re.finditer(r"(?<![\d-])(?:练习|自测)\s*(\d+)\s*(?=[：:，。、）)]|\s|$)", text):
        n = int(m.group(1))
        if n > counts[rel]:
            print(f"BAD EXERCISE XREF {rel}: 提到\"练习 {n}\"，但该单元只有 {counts[rel]} 道题")
            xref_problems += 1
print(f"exercise xref check done, problems={xref_problems}")

# 12) 非 YAML 的代码块必须标注语言（v0.10.186 起）
#     本仓库的约定：yaml 块要过 safe_load、bash 块要过 bash -n、其余标 text。
#     无语言的围栏会静默逃过这两项检查，所以逐个配对统计。
fence_problems = 0
for f in md_files:
    rel = os.path.relpath(f, root)
    stack = []          # 已开启且未闭合的围栏语言
    for i, line in enumerate(open(f, encoding="utf-8"), 1):
        m = re.match(r"^\s*(`{3,})\s*(\S*)\s*$", line)
        if not m:
            continue
        if stack:
            # 闭合当前围栏
            if m.group(1)[0] != stack[-1][0]:
                print(f"MISMATCHED FENCE {rel}:{i}: 闭合标记与开启的 ``{stack[-1][0]} 不匹配")
                fence_problems += 1
            if m.group(2):
                print(f"CLOSE FENCE WITH LABEL {rel}:{i}: 闭合行不应带语言标记（{m.group(2)}）")
                fence_problems += 1
            stack.pop()
        else:
            if not m.group(2):
                print(f"UNLABELLED FENCE {rel}:{i}: 围栏没有标注语言（本仓库要求 yaml/bash/text 三选一）")
                fence_problems += 1
            stack.append((m.group(1)[0], i))
    for ch, i in stack:  # 文件结束仍未闭合
        print(f"UNCLOSED FENCE {rel}:{i}: 开启了 ``{ch} 但文件结束都没闭合")
        fence_problems += 1

# 12) 非 YAML 的代码块必须标注语言（v0.10.186 起）
#     本仓库的约定：yaml 块要过 safe_load、bash 块要过 bash -n、其余标 text。
#     无语言的围栏会静默逃过这两项检查，所以逐个配对统计。
fence_problems = 0
for f in md_files:
    rel = os.path.relpath(f, root)
    stack = []          # 已开启且未闭合的围栏语言
    for i, line in enumerate(open(f, encoding="utf-8"), 1):
        m = re.match(r"^\s*(`{3,})\s*(\S*)\s*$", line)
        if not m:
            continue
        if stack:
            # 闭合当前围栏
            if m.group(1)[0] != stack[-1][0]:
                print(f"MISMATCHED FENCE {rel}:{i}: 闭合标记与开启的 ``{stack[-1][0]} 不匹配")
                fence_problems += 1
            if m.group(2):
                print(f"CLOSE FENCE WITH LABEL {rel}:{i}: 闭合行不应带语言标记（{m.group(2)}）")
                fence_problems += 1
            stack.pop()
        else:
            if not m.group(2):
                print(f"UNLABELLED FENCE {rel}:{i}: 围栏没有标注语言（本仓库要求 yaml/bash/text 三选一）")
                fence_problems += 1
            stack.append((m.group(1)[0], i))
    for ch, i in stack:  # 文件结束仍未闭合
        print(f"UNCLOSED FENCE {rel}:{i}: 开启了 ``{ch} 但文件结束都没闭合")
        fence_problems += 1
print(f"fence label check done, problems={fence_problems}")

# 13) 围栏语言白名单（v0.10.187 起）
#     只有 yaml / bash / text 三种会被内容校验；其他语言标注等于"没校验"，
#     要么改成 text，要么真的补上对应的校验能力。
#   - ALLOWED_LANGS：会被内容校验的语言
#   - KNOWN_LANGS：允许出现但本仓库不做内容校验（语法高亮仍有意义），逐个写明为什么不校验
ALLOWED_LANGS = {"yaml", "bash", "text"}
KNOWN_LANGS = {
    # ini：ANSI 风格清单（ansible 专有方言，不是通用 INI 标准）；
    #      仓库里唯一的 ini 是教学对照用，内容靠人工核对
    "ini",
    # jinja：Jinja2 片段刻意留了 {{ x }} 占位，直接渲染不成合法文件
    "jinja",
    # makefile：本仓库没有 makefile，这条只是防止将来误加时没人注意
    "makefile",
}
lang_problems = 0
for f in md_files:
    rel = os.path.relpath(f, root)
    for i, line in enumerate(open(f, encoding="utf-8"), 1):
        m = re.match(r"^\s*```+\s*(\S*)\s*$", line)
        if m and m.group(1) and m.group(1) not in ALLOWED_LANGS | KNOWN_LANGS:
            print(f"UNCHECKED LANG {rel}:{i}: 围栏标了 {m.group(1)}，"
                  f"但本仓库只校验 {'/'.join(sorted(ALLOWED_LANGS))}；"
                  f"不是可执行内容就改标 text")
            lang_problems += 1
print(f"fence lang whitelist check done, problems={lang_problems}")

# 14) 常见坑小节：加粗序号条目必须从 1 开始连续（v0.10.191 起）
#     练习编号有第 7 项把关，但"常见坑"里的 **N.** 条目此前没有任何校验，
#     而它出现过重复编号（两个 2.），所以补上这条。
pit_problems = 0
for f in md_files:
    rel = os.path.relpath(f, root)
    lines = open(f, encoding="utf-8").read().split("\n")
    inside = False
    expect = 1
    for i, line in enumerate(lines, 1):
        if re.match(r"^#{2,3}\s", line):
            inside = bool(re.match(r"^#{2,3}\s*\d*[\.\s]*常见坑", line))
            expect = 1
            continue
        if not inside:
            continue
        m = re.match(r"^(\d+)\.\s+\*\*", line)
        if m:
            if int(m.group(1)) != expect:
                print(f"BAD PITFALL NUMBERING {rel}:{i}: 序号是 {m.group(1)}，应为 {expect}")
                pit_problems += 1
            expect = int(m.group(1)) + 1
print(f"pitfall numbering check done, problems={pit_problems}")

# 15) "N 项检查 / N 类问题"这类自指计数必须与表格里实际行数一致（v0.10.195 起）
#     v0.10.193/194 刚修过两处陈旧计数，说明它会反复发生，干脆自动校验。
count_problems = 0
root_readme = os.path.join(root, "README.md")
if os.path.isfile(root_readme):
    txt = open(root_readme, encoding="utf-8").read()
    # 只数检查表所在小节里的表格行，避免把路线图等其他表算进来。
    # 小节标题从"仓库自带的质量工具"改成了"工具链"，这里做兼容：
    # 两个标题都认，找不到再报错（而不是静默跳过检查）。
    for anchor in ("## 仓库自带的质量工具", "## 工具链"):
        if anchor in txt:
            sec = txt[txt.index(anchor):]
            break
    else:
        print("SELF-COUNT: 找不到检查表所在小节（## 工具链）")
        sys.exit(1)
    sec = sec.split("\n## ")[0]
    rows = len(re.findall(r"^\|\s*\d+\s*\|", sec, re.M))
    stated = re.findall(r"(\d+)\s*项一致性检查|这\s*(\d+)\s*类问题", txt)
    for a, b in stated:
        n = int(a or b)
        if n != rows:
            print(f"STALE COUNT README.md: 文中写了 {n} 项，但检查项表格实际有 {rows} 行")
            count_problems += 1
print(f"self-count check done, problems={count_problems}")

# 16) 练习答案文件必须存在（v0.10.207 起）
#     本仓库的约定：练习要求学员自己写文件时，lab/ 下要放一份 exercise-answer.yml，
#     并在讲义答案里指向它。"提到答案文件但文件不存在"是学员一定会撞上的死路。
ANSWER_MISSING = re.compile(r"exercise-answer\.yml")
ans_problems = 0
ans_scanned = 0
for f in sorted(glob.glob(os.path.join(root, "units/*/README.md"))):
    rel = os.path.relpath(f, root)
    ans_scanned += 1
    text = open(f, encoding="utf-8").read()
    m = ANSWER_MISSING.search(text)
    if not m:
        continue
    # 只有出现在"参考答案"折叠块里才算承诺；正文里的"新建 exercise.yml"不算
    ans_at = text.find("<summary>参考答案</summary>")
    if ans_at < 0 or m.start() < ans_at:
        continue
    if not os.path.exists(os.path.join(os.path.dirname(f), "lab", "exercise-answer.yml")):
        print(f"MISSING ANSWER FILE {rel}: 讲义答案指向 lab/exercise-answer.yml，但该文件不存在")
        ans_problems += 1
print(f"exercise answer file check done, problems={ans_problems} scanned={ans_scanned}")

# 17) lab YAML 的 Tab 缩进（v0.10.209 起）——给出可读的行号定位
tab_problems = 0
TAB = "\t"
for f in sorted(glob.glob(os.path.join(root, "units", "**", "*.yml"), recursive=True)):
    rel = os.path.relpath(f, root)
    for i, line in enumerate(open(f, encoding="utf-8").read().splitlines(), 1):
        if line.lstrip(" ").startswith(TAB):
            print(f"TAB INDENT {rel}:{i}: YAML 缩进用了 Tab（只允许空格）")
            tab_problems += 1
print(f"tab indent check done, problems={tab_problems}")

# 18) 单元必须有可运行的 lab（v0.10.222 起）
#     unit-01 是纯概念单元、unit-03 是纯 ad-hoc，这两个是有意例外（在 README 的
#     单元清单里标注了"无 lab"）。其余任何单元若 lab/ 目录不存在或为空，
#     说明"实践"小节没有可跑的东西——这是学员最先撞上的墙。
NO_LAB_UNITS = {"unit-01-what-is-ansible", "unit-03-adhoc"}
labdir_problems = 0
for d in sorted(glob.glob(os.path.join(root, "units", "unit-*"))):
    name = os.path.basename(d)
    if name in NO_LAB_UNITS:
        continue
    lab = os.path.join(d, "lab")
    if not os.path.isdir(lab) or not os.listdir(lab):
        print(f"NO LAB {name}: 缺少 lab/ 目录或目录为空（若属有意例外，加进 NO_LAB_UNITS）")
        labdir_problems += 1
print(f"lab presence check done, problems={labdir_problems}")

# 19) 每个单元 README 都必须有"下一站"或"结业"收尾（v0.10.223 起）
#     教程是线性路径，某个单元结尾断了链接，学员就会卡住不知道往哪走。
NEXT = re.compile(r"\*\*下一站\*\*|恭喜！完成本单元")
end_problems = 0
for f in sorted(glob.glob(os.path.join(root, "units", "unit-*/README.md"))):
    rel = os.path.relpath(f, root)
    tail = open(f, encoding="utf-8").read()[-600:]
    if not NEXT.search(tail):
        print(f"NO NEXT STOP {rel}: 结尾缺少下一站链接或结业提示")
        end_problems += 1
print(f"next-stop check done, problems={end_problems}")

# 20) 讲义引用的 lab 文件名必须真实存在（v0.10.224 起）
#     第 2 项只查 `lab/xxx` 这种带前缀的写法；但学员更常看到的是裸文件名
#     （"运行 handlers.yml"、"改 templates/app.conf.j2"）。这类引用写错时
#     学员要自己在目录里猜，且讲义看起来完全正常——是很隐蔽的一类腐化。
#     排除：学员被要求新建的文件（exercise.yml / exercise-answer.yml 等）。
# 学员被要求新建/自行创建的、或讲义里作为"通用示例名"出现的文件名
STUDENT_FILES = {
    "exercise.yml", "exercise-answer.yml", "secrets.yml", "site-local.yml",
    # unit-06 练习 3 要求学员自己写（答案在 exercise-answer.yml 里）
    "df-check.yml",
    # unit-12 讨论的是"生产项目里"的通用文件布局，不是本 lab 的文件
    "vault.yml", "vars.yml",
}
file_problems = 0
file_targets = sorted(glob.glob(os.path.join(root, "units", "unit-*/README.md")))
for f in file_targets:
    rel = os.path.relpath(f, root)
    d = os.path.dirname(f)
    lab = os.path.join(d, "lab")
    if not os.path.isdir(lab):
        continue
    # 本单元 lab 下所有真实文件名（含子目录里的）
    known = set()
    for rootdir, _dirs, files in os.walk(lab):
        for fn in files:
            known.add(fn)
    text = open(f, encoding="utf-8").read()
    for m in set(re.findall(r"`([\w.-]+\.(?:yml|yaml|j2|sh|ini|py))`", text)):
        if m in STUDENT_FILES or m in known:
            continue
        # 反例/教学用途：出现在"故意写错"语境里的允许不存在
        line = next((l for l in text.splitlines() if f"`{m}`" in l), "")
        if any(k in line for k in ("故意", "写错", "报错", "反例", "改成", "而不是")):
            continue
        # 跨单元引用：讲义里"unit-14 的 `app.conf.j2`"这类写法，
        # 指的是**那个单元**的 lab，本单元没有它是正常的。
        # 只在同一行里找单元号，且要求单元号出现在文件名之前。
        if re.search(r"unit-\d\d[^`\n]*`" + re.escape(m) + "`", line):
            continue
        print(f"UNKNOWN LAB FILE {rel}: `{m}` 在本单元 lab/ 下不存在")
        file_problems += 1
print(f"lab filename check done, problems={file_problems}")
# ===========================================================================
# 21. 参考答案的 details 必须能被解析成列表（用户视角验收）
# ===========================================================================
# 背景：v0.10.227 用户反馈"多题答案显示在一行"。根因是 Zensical 的
# markdown_extensions 配置会覆盖默认扩展列表，md_in_html 没显式声明时
# <details markdown="block"> 内部不解析。这类问题构建不报错、链接检查也全绿，
# 只有看渲染结果才发现——所以固化成检查：站点产物里每个单元的
# <details> 段必须含 <ol>/<ul>，且不得残留原样的 "N. " 行首文本。
# 注意：本检查针对**构建产物** site/，site/ 不存在时跳过（没构建就没得查）。
def _read(fp):
    try:
        with open(fp, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return ""

details_problems = 0
site_dir = os.path.join(root, "site")
if os.path.isdir(site_dir):
    for root_dir, _dirs, files in os.walk(site_dir):
        for fn in files:
            if not fn.endswith(".html"):
                continue
            fp = os.path.join(root_dir, fn)
            txt = _read(fp)
            i = txt.find("<details")
            if i < 0:
                continue
            j = txt.find("</details>", i)
            seg = txt[i:j] if j > 0 else txt[i:]
            has_list = "<ol>" in seg or "<ul>" in seg
            raw = re.search(r"\n\d+\.\s", seg)
            if not has_list or raw:
                details_problems += 1
                print(f"DETAILS: {os.path.relpath(fp, root)} 的参考答案未解析成列表"
                      f"（list={has_list} raw={bool(raw)}）——检查 zensical.toml 的 "
                      f"markdown_extensions 是否显式声明了 md_in_html")
else:
    print("DETAILS: skipped（site/ 不存在，先跑 tools/build_site.py）")
print(f"details render check done, problems={details_problems}")

# ===========================================================================
# 22. 站点里不允许出现纯目录链接（file:// 打开要能一次点到页面）
# ===========================================================================
# 背景：v0.10.227 用户反馈 file:// 打开时点链接只进目录、要再点一次
# index.html。根因是 use_directory_urls 默认为 true。设为 false 后
# 链接显式指向 index.html。本检查防止有人改回 true 或新页面引入目录链接。
dirlink_problems = 0
if os.path.isdir(site_dir):
    for root_dir, _dirs, files in os.walk(site_dir):
        for fn in files:
            if not fn.endswith(".html"):
                continue
            fp = os.path.join(root_dir, fn)
            txt = _read(fp)
            for m in re.finditer(r'(?:href|src)="(\.\.?/[^"#]*)"', txt):
                if m.group(1).endswith("/"):
                    dirlink_problems += 1
                    print(f"DIRLINK: {os.path.relpath(fp, root)} 含纯目录链接 "
                          f"{m.group(1)}——检查 zensical.toml 的 use_directory_urls")
print(f"directory link check done, problems={dirlink_problems}")

sys.exit(1 if (problems or yaml_problems or sh_problems or field_problems
               or meta_problems or num_problems or play_problems
               or path_problems or ref_problems or xref_problems
               or fence_problems or lang_problems or pit_problems
               or count_problems or ans_problems or tab_problems
               or labdir_problems or end_problems or file_problems
               or details_problems or dirlink_problems) else 0)
