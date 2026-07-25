#!/usr/bin/env bash
# scripts/cbrkit_python.sh — 项目 venv Python 包装器
#
# 架构变更（2026-07-22）：
#   CBRkit 已封装进项目 .venv，此脚本改为指向 .venv/bin/python。
#   保留此文件用于向后兼容（如有外部脚本引用）。
#
# 用法：cbrkit_python.sh <args>

set -e

# 切到项目根
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_DIR="$(cd "$SCRIPT_DIR/.." && pwd)"

VENV_PYTHON="$PROJECT_DIR/.venv/bin/python"

if [ ! -f "$VENV_PYTHON" ]; then
    echo "[ERROR] 项目 venv 不存在: $VENV_PYTHON" >&2
    echo "        请先运行: python3.14 -m venv .venv && .venv/bin/pip install -r requirements.txt" >&2
    exit 1
fi

# 清理 PYTHONHOME（防止 TRAE/Conda 污染影响 venv）
unset PYTHONHOME
unset PYTHONPATH

# 执行
exec "$VENV_PYTHON" "$@"
