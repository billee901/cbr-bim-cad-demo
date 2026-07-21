#!/usr/bin/env bash
# scripts/start.sh — 启动 CBRkit + BIM + CAD Demo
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
echo "[INFO] Working dir: $(pwd)"

# 1. 清理 TRAE 注入的 PYTHONHOME / PYTHONPATH
unset PYTHONHOME
unset PYTHONPATH
echo "[INFO] 清理 PYTHONHOME / PYTHONPATH"

# 2. 检查 Python
PYTHON="${PYTHON:-python3}"
if ! command -v "$PYTHON" &>/dev/null; then
    echo "[ERROR] 找不到 $PYTHON"
    exit 1
fi
PY_VER=$("$PYTHON" -c "import sys; print(f'{sys.version_info[0]}.{sys.version_info[1]}')")
echo "[INFO] Python: $PYTHON ($PY_VER)"

# 3. 检查依赖
if ! "$PYTHON" -c "import fastapi, uvicorn" 2>/dev/null; then
    echo "[ERROR] 缺少 fastapi/uvicorn，请运行："
    echo "        pip install -r requirements.txt"
    exit 1
fi

# 4. 可选依赖检测
echo "[INFO] 可选依赖检测："
for mod in cbrkit ifcopenshell ezdxf shapely numpy; do
    if "$PYTHON" -c "import $mod" 2>/dev/null; then
        echo "        ✓ $mod"
    else
        echo "        ✗ $mod（降级模式）"
    fi
done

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
