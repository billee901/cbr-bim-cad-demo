#!/usr/bin/env bash
# scripts/cbrkit_python.sh — Python 3.13+ 包装器
#
# 用于在主项目（Python 3.9）中调用 CBRkit（要求 Python ≥3.13）
# 寻找顺序：/usr/local/bin/python3.14 → /opt/homebrew/bin/python3.13 → python3.13
#
# 重要：清理 PYTHONHOME 污染（昨天 GIS Demo 经验：TRAE 会注入 PYTHONHOME）

set -e

# 1. 找 Python 3.13+
CANDIDATES=(
    "/usr/local/bin/python3.14"
    "/usr/local/bin/python3.13"
    "/opt/homebrew/bin/python3.14"
    "/opt/homebrew/bin/python3.13"
    "python3.14"
    "python3.13"
)

PYTHON_BIN=""
for p in "${CANDIDATES[@]}"; do
    if command -v "$p" &>/dev/null; then
        # 验证版本 ≥3.13
        ver=$("$p" -c "import sys; print(f'{sys.version_info[0]}.{sys.version_info[1]}')" 2>/dev/null || echo "0.0")
        major=$(echo "$ver" | cut -d. -f1)
        minor=$(echo "$ver" | cut -d. -f2)
        if [ "$major" -ge 3 ] && [ "$minor" -ge 13 ] 2>/dev/null; then
            PYTHON_BIN="$p"
            break
        fi
    fi
done

# 2. 找不到就回退到 python3（CBRkit 调用会失败，但保证脚本可运行）
if [ -z "$PYTHON_BIN" ]; then
    echo "[WARN] Python ≥3.13 not found — CBRkit retrieval will fail" >&2
    PYTHON_BIN="python3"
fi

# 3. 清理 PYTHONHOME（防止 TRAE/Conda 污染影响子进程）
unset PYTHONHOME
unset PYTHONPATH

# 4. 执行
exec "$PYTHON_BIN" "$@"
