#!/usr/bin/env bash
# Unit 00 环境检查脚本 —— 逐项验证学习 Ansible 的前提条件
set -u
PASS=0; FAIL=0

check() {
  local name="$1"; shift
  if "$@" >/dev/null 2>&1; then
    echo "✅ $name"; PASS=$((PASS+1))
  else
    echo "❌ $name"; FAIL=$((FAIL+1))
  fi
}

# 注意：下面用 bash -c 是为了把多条 shell 语句作为一个检查项跑；
# 单条命令也可以直接写，如 check "名字" command -v ansible
check "python3 >= 3.10 存在"         bash -c 'python3 -c "import sys; sys.exit(0 if sys.version_info>=(3,10) else 1)"'
check "ansible 已安装"               bash -c 'command -v ansible'
check "ansible-playbook 已安装"      bash -c 'command -v ansible-playbook'
check "ansible 能跑通 localhost"     bash -c 'ansible localhost -m ping -c local 2>/dev/null | grep -q pong'
check "pyyaml 可用（跑仓库校验工具用）" bash -c 'python3 -c "import yaml"'

echo
if [ "$FAIL" -eq 0 ]; then
  echo "🎉 全部通过（$PASS/$((PASS+FAIL))）—— 可以开始 Unit 01 了"
  exit 0
else
  echo "⚠️  $FAIL 项未通过。请先完成讲义中的『安装』小节。"
  # 把未通过项归类提示，避免读者在“哪些是必修”上纠结
  echo "   （pyyaml 一项是选修：只影响仓库自带的校验工具，不影响学习）"
  exit 1
fi
