#!/usr/bin/env python3
"""一键构建/校验静态站点。

为什么需要这个脚本而不是直接敲 `zensical build`：

1. **环境自检**：第三方依赖装在项目自带的 `.venv` 里。直接敲 `zensical`
   很可能用到系统里同名的其它程序，构建结果就不是本仓库期望的样子。
   这个脚本强制用 `.venv/bin/zensical`，并在缺失时给出可复制的修复命令。
2. **把"构建"纳入回归**：教程的两大质量保障是
   `tools/check_links.py`（讲义内部一致性）与 `tools/validate_lab.py`（lab 文件），
   站点是第三类产物——链接、锚点、代码块语言标签的问题应该在这里就被拦住，
   而不是发布之后才发现。`--all` 会一次跑完三套检查。
3. **确定性**：构建前清掉旧产物，避免上次构建的残留混进这次输出。

用法
----
    tools/build_site.py              # 构建到 site/
    tools/build_site.py --check      # 严格校验但不写产物（CI 用）
    tools/build_site.py --all        # 构建 + 跑全部回归检查
    tools/build_site.py --serve      # 构建并起本地预览服务器

注意：本脚本只是"正确的调用方式"的封装，站点生成本身完全交给 Zensical，
我们不重新实现任何 Markdown 解析或模板渲染逻辑。
"""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VENV_PY = os.path.join(ROOT, ".venv", "bin", "python")
ZENSICAL = os.path.join(ROOT, ".venv", "bin", "zensical")
CONFIG = os.path.join(ROOT, "zensical.toml")
SITE_DIR = os.path.join(ROOT, "site")

INSTALL_HINT = (
    "缺少项目虚拟环境或依赖。请先执行：\n"
    "    cd {root}\n"
    "    python3 -m venv .venv\n"
    "    .venv/bin/pip install -r requirements.txt\n"
    "然后重新运行本脚本。"
)


def die(msg: str, code: int = 1) -> None:
    print(msg, file=sys.stderr)
    sys.exit(code)


def ensure_env() -> None:
    """确认 .venv 与 zensical 可用，否则给出修复指引。"""
    if not os.path.exists(VENV_PY):
        die(INSTALL_HINT.format(root=ROOT))
    if not os.path.exists(ZENSICAL):
        die(
            INSTALL_HINT.format(root=ROOT)
            + "\n\n（.venv 存在但找不到 zensical，可能是依赖装了一半，"
            "请重跑 pip install -r requirements.txt）"
        )
    if not os.path.exists(CONFIG):
        die(f"找不到站点配置 {CONFIG}")


def run(cmd: list[str], timeout: int | None = None, **kw) -> int:
    """跑一条命令，实时透传输出，返回退出码。

    `timeout` 很重要：构建工具卡死时（比如扫描到一个非常规文件、或网络请求
     hanging），没有超时的话调用方只能干等。这里强制给一个上限，
    超时后明确报错而不是无限挂起。
    """
    print("$ " + " ".join(cmd))
    try:
        return subprocess.run(cmd, cwd=ROOT, timeout=timeout, **kw).returncode
    except subprocess.TimeoutExpired:
        print(
            f"命令超时（{timeout} 秒）：{' '.join(cmd)}\n"
            "常见原因：\n"
            "  1. 站点配置里 docs_dir 指向了含非常规文件（字符设备/套接字）的目录；\n"
            "  2. privacy 插件下载外部资源时网络不通；\n"
            "  3. 文件数量过大（检查是否误把 .venv/ 纳入了 docs_dir）。",
            file=sys.stderr,
        )
        return 124


def cmd_build(strict: bool) -> int:
    ensure_env()
    # 清掉旧产物：站点是派生产物，宁可不留也不要留半套
    if os.path.isdir(SITE_DIR):
        shutil.rmtree(SITE_DIR)
    args = [ZENSICAL, "build", "-f", CONFIG]
    if strict:
        args.append("--strict")
    # 首次构建要下载字体（privacy 插件），给足时间；
    # 有缓存时通常 1 秒内完成。600 秒是"肯定出问题了"的上限。
    rc = run(args, timeout=600)
    if rc == 0 and not strict:
        print(
            "\n提示：正式发布前请再跑一次严格模式（tools/build_site.py --check），"
            "它会让坏链接/坏锚点直接失败。"
        )
    return rc


def cmd_checks() -> int:
    """跑仓库的另外两套回归检查。"""
    rc = 0
    py = VENV_PY if os.path.exists(VENV_PY) else sys.executable
    for script in ("tools/check_links.py", "tools/validate_lab.py"):
        path = os.path.join(ROOT, script)
        if not os.path.exists(path):
            print(f"跳过（不存在）：{script}")
            continue
        rc |= run([py, path], timeout=120)
    return rc


def cmd_serve() -> int:
    ensure_env()
    rc = cmd_build(strict=False)
    if rc != 0:
        return rc
    print("\n预览地址 http://127.0.0.1:8000/ （Ctrl-C 停止）")
    # serve 是长驻进程，不设超时
    return run([ZENSICAL, "serve", "-f", CONFIG])


def main() -> None:
    ap = argparse.ArgumentParser(
        description="构建/校验本教程的静态站点（Zensical 封装）",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__.split("用法")[0] if __doc__ else None,
    )
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--check", action="store_true",
                   help="严格模式校验（坏链接即失败），不写产物")
    g.add_argument("--all", action="store_true",
                   help="严格构建 + 跑全部回归检查（check_links / validate_lab）")
    g.add_argument("--serve", action="store_true",
                   help="构建并启动本地预览服务器")
    args = ap.parse_args()

    if args.serve:
        sys.exit(cmd_serve())
    if args.check:
        sys.exit(cmd_build(strict=True))
    if args.all:
        rc = cmd_build(strict=True)
        rc |= cmd_checks()
        sys.exit(rc)
    sys.exit(cmd_build(strict=False))


if __name__ == "__main__":
    main()