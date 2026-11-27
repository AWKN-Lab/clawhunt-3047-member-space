#!/usr/bin/env bash
# #3047 最小样品一键自测（setup.sh）
#
# 解释器选择分两条线，互不干扰：
#   PY      —— 按版本选：第一个 Python >= 3.11 的候选解释器（跑脚本用）。
#   TEST_PY —— 按 pytest+playwright 选：遍历候选解释器，第一个两者都能 import
#              的就是测试解释器；找不到时先建本地 .venv 装依赖再重找，
#              仍找不到就报错退出，绝不跳过自测。
# 步骤：1/3 生成静态页；2/3 pytest（生成器测试 + 端到端测试）；
#       3/3 MANIFEST 核验。任何一步失败都退出非零。
set -u
cd "$(dirname "$0")"

CANDIDATES=".venv/bin/python python3.12 python3.11 python3 python"

exists() { [ -x "$1" ] || command -v "$1" >/dev/null 2>&1; }

pick_py() {
  for c in $CANDIDATES; do
    if exists "$c"; then
      if "$c" -c "import sys; raise SystemExit(0 if sys.version_info >= (3, 11) else 1)" 2>/dev/null; then
        echo "$c"
        return 0
      fi
    fi
  done
  return 1
}

pick_test_py() {
  for c in $CANDIDATES; do
    if exists "$c"; then
      if "$c" -c "import pytest, playwright" 2>/dev/null; then
        echo "$c"
        return 0
      fi
    fi
  done
  return 1
}

PY="$(pick_py)" || { echo "SELFTEST: FAIL (no Python >= 3.11)"; exit 1; }
TEST_PY="$(pick_test_py || true)"
if [ -z "$TEST_PY" ]; then
  echo "no interpreter with pytest+playwright; creating .venv and installing..."
  # /tmp 可能是小 tmpfs 且已满：pip 构建目录改到仓内 .tmp-pip，避免 Errno 28。
  mkdir -p .tmp-pip
  export TMPDIR="$PWD/.tmp-pip"
  "$PY" -m venv .venv || { echo "SELFTEST: FAIL (venv create failed)"; exit 1; }
  .venv/bin/pip install -q --no-cache-dir pytest playwright || { echo "SELFTEST: FAIL (pip install failed)"; exit 1; }
  TEST_PY="$(pick_test_py || true)"
fi
[ -n "$TEST_PY" ] || { echo "SELFTEST: FAIL (no test interpreter with pytest+playwright)"; exit 1; }

echo "== 1/3 generate pages =="
"$PY" scripts/generate_pages.py || { echo "SELFTEST: FAIL (generate)"; exit 1; }

echo "== 2/3 pytest =="
"$TEST_PY" -m pytest -q tests/ || { echo "SELFTEST: FAIL (pytest)"; exit 1; }

echo "== 3/3 MANIFEST check =="
[ -f MANIFEST ] || { echo "SELFTEST: FAIL (MANIFEST missing)"; exit 1; }
(cd "$(pwd)" && sha256sum -c MANIFEST) || { echo "SELFTEST: FAIL (MANIFEST mismatch)"; exit 1; }

echo "SELFTEST: PASS"
