#!/usr/bin/env bash
# scripts/start.sh — 启动 CBRkit + BIM + CAD Demo
#
# 架构变更（2026-07-22）：
#   CBRkit + ifcopenshell 已封装进项目 .venv（Python 3.14），不再依赖系统多版本 Python。
#   所有依赖统一在项目 .venv 内，不与其他项目混用。
#
# 经验（来自 cbr-gis-demo）：
#   1. TRAE 会注入 PYTHONHOME，导致子进程 import 失败 — 必须清理
#   2. uvicorn 默认 0.0.0.0，国内浏览器访问 127.0.0.1 即可
#   3. 不用 --reload（重启会导致上传的临时文件丢失）
#
# 用法：
#   bash scripts/start.sh          # 默认 8000 端口
#   PORT=9000 bash scripts/start.sh
#   HOST=127.0.0.1 bash scripts/start.sh

set -e

# 切到项目根
cd "$(dirname "$0")/.."
PROJECT_DIR="$(pwd)"
echo "[INFO] Working dir: $PROJECT_DIR"

# 1. 清理 TRAE 注入的 PYTHONHOME / PYTHONPATH（防止污染 venv）
unset PYTHONHOME
unset PYTHONPATH
echo "[INFO] 清理 PYTHONHOME / PYTHONPATH"

# 2. 使用项目内 venv（封装原则：不依赖系统 Python）
VENV_PYTHON="$PROJECT_DIR/.venv/bin/python"
if [ ! -f "$VENV_PYTHON" ]; then
    echo "[ERROR] 项目 venv 不存在: $VENV_PYTHON"
    echo "        请先运行: python3.14 -m venv .venv && .venv/bin/pip install -r requirements.txt"
    exit 1
fi

PYTHON="$VENV_PYTHON"
PY_VER=$("$PYTHON" -c "import sys; print(f'{sys.version_info[0]}.{sys.version_info[1]}')")
echo "[INFO] Python: $PYTHON ($PY_VER)"

# 3. 检查核心依赖
if ! "$PYTHON" -c "import fastapi, uvicorn" 2>/dev/null; then
    echo "[ERROR] 缺少 fastapi/uvicorn，请运行："
    echo "        .venv/bin/pip install -r requirements.txt"
    exit 1
fi

# 4. 依赖检测（全部应在 venv 内可用 — 正常模式）
echo "[INFO] 依赖检测："
ALL_OK=true
for mod in cbrkit ifcopenshell ezdxf shapely numpy fastapi uvicorn pydantic; do
    if "$PYTHON" -c "import $mod" 2>/dev/null; then
        echo "        ✓ $mod"
    else
        echo "        ✗ $mod（缺失！请运行 .venv/bin/pip install $mod）"
        ALL_OK=false
    fi
done

if [ "$ALL_OK" = false ]; then
    echo ""
    echo "[WARN] 部分依赖缺失，将使用降级模式"
    echo "[WARN] 完整安装: .venv/bin/pip install -r requirements.txt"
fi

# 5. 启动
HOST="${HOST:-0.0.0.0}"
PORT="${PORT:-8000}"

echo ""
echo "================================================"
echo "  CBRkit + BIM + CAD Demo"
echo "  → http://localhost:$PORT"
echo "  → API 文档: http://localhost:$PORT/docs"
echo "  → 健康检查: http://localhost:$PORT/api/health"
echo "================================================"
echo ""

exec "$PYTHON" -m uvicorn api.main:app \
    --host "$HOST" \
    --port "$PORT" \
    --log-level info
