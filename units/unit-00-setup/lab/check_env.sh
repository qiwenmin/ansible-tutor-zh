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

check "python3 >= 3.10 存在"        bash -c 'python3 -c "import sys; sys.exit(0 if sys.version_info>=(3,10) else 1)"'
check "ansible 已安装"               bash -c 'command -v ansible'
check "ansible-playbook 已安装"      bash -c 'command -v ansible-playbook'
check "ansible 能跑通 localhost"      bash -c 'ansible localhost -m ping -c local 2>/dev/null | grep -q pong'

echo
if [ "$FAIL" -eq 0 ]; then
  echo "🎉 全部通过（$PASS/$((PASS+FAIL))）—— 可以开始 Unit 01 了"
  exit 0
else
  echo "⚠️  $FAIL 项未通过。请先完成讲义中的『安装』小节。"
  exit 1
fi
