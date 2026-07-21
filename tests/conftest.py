# tests/conftest.py — pytest 配置
"""Pytest 配置文件."""

import sys
from pathlib import Path

# 添加项目根到 sys.path
_PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))
