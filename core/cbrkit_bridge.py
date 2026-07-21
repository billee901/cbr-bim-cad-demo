# core/cbrkit_bridge.py
"""
CBRkit 桥接层 — 闭包适配器 + 子进程调用 + 降级检索.

设计要点（复用 cbr-gis-demo 验证模式）:
    - 闭包捕获查询案例，绕过 CBRkit 函数式 API 的 (x, y) -> float 约束
    - Python 3.9 主项目通过 subprocess 调用 Python 3.14 中的 CBRkit
    - CBRkit 不可用时降级为纯 Python similarity.py（相同权重公式）

三层架构:
    Layer 1: 适配器层（闭包包装 BIM/CAD/attr 相似度函数）
    Layer 2: 子进程桥接（执行 CBRkit 检索脚本，JSON 序列化）
    Layer 3: 降级检索（CBRkit 不可用时启用）
"""

from __future__ import annotations

import json
import logging
import os
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from .similarity import (
    DEFAULT_WEIGHTS,
    FALLBACK_WEIGHTS,
    attribute_similarity,
    bim_similarity,
    cad_similarity,
    compute_combined_similarity,
)

logger = logging.getLogger(__name__)

# CBRkit Python 包装器路径（与昨天 GIS Demo 一致）
_SCRIPT_DIR = Path(__file__).resolve().parent.parent / "scripts"
_CBRRKIT_WRAPPER = _SCRIPT_DIR / "cbrkit_python.sh"

# 子进程超时（秒）
_CBRRKIT_TIMEOUT = 30


# ---------------------------------------------------------------------------
# 健康检查
# ---------------------------------------------------------------------------

def check_cbrkit_available() -> bool:
    """检测 CBRkit 是否可用（Python 3.13+ 环境）.

    检测顺序:
        1. 直接 import cbrkit（如果主环境已是 3.13+）
        2. 通过 cbrkit_python.sh 子进程尝试 import
    """
    # 1. 直接尝试
    try:
        import cbrkit  # type: ignore
        return True
    except ImportError:
        pass

    # 2. 子进程尝试
    if not _CBRRKIT_WRAPPER.exists():
        return False
    try:
        result = subprocess.run(
            [str(_CBRRKIT_WRAPPER), "-c", "import cbrkit; print('ok')"],
            capture_output=True, text=True, timeout=5,
        )
        return result.returncode == 0 and "ok" in result.stdout
    except Exception:
        return False


# ---------------------------------------------------------------------------
# Layer 1: 闭包适配器
# ---------------------------------------------------------------------------

def make_attr_similarity_func(new_case: Dict[str, Any]):
    """属性相似度闭包.

    CBRkit 调用时签名: f(x, y) -> float
    new_case 通过闭包捕获.
    """

    def attr_sim(x: Dict[str, Any], y: Dict[str, Any]) -> float:
        score, _ = attribute_similarity(
            new_case.get("attribute_value") or {},
            y or {},
        )
        return score

    return attr_sim


def make_bim_similarity_func(new_case: Dict[str, Any]):
    """BIM 相似度闭包."""

    def bim_sim(x: Any, y: Any) -> float:
        score, _ = bim_similarity(
            new_case.get("bim_elements"),
            y,
        )
        return score

    return bim_sim


def make_cad_similarity_func(new_case: Dict[str, Any]):
    """CAD 相似度闭包."""

    def cad_sim(x: Any, y: Any) -> float:
        score, _ = cad_similarity(
            new_case.get("cad_indicators"),
            y,
        )
        return score

    return cad_sim


# ---------------------------------------------------------------------------
# Layer 2: 子进程桥接 — 调用 Python 3.14 中的 CBRkit
# ---------------------------------------------------------------------------

def retrieve_with_cbrkit(
    new_case: Dict[str, Any],
    casebase: List[Dict[str, Any]],
    top_k: int = 5,
    weights: Optional[Dict[str, float]] = None,
) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """通过子进程调用 CBRkit 检索.

    Args:
        new_case: 查询案例（统一展平后的字典）
        casebase: 案例库列表
        top_k: 返回前 K 个
        weights: 可选权重覆盖

    Returns:
        (ranked_results, meta)
        ranked_results: [{case_id, score, source, ...}, ...]
        meta: {mode, cbrkit_version, weights, ...}
    """
    weights = weights or DEFAULT_WEIGHTS

    # 准备子进程输入
    payload = {
        "new_case": new_case,
        "casebase": casebase,
        "top_k": top_k,
        "weights": weights,
    }

    # 调用 CBRkit 子进程脚本
    script = _build_cbrkit_script()
    try:
        result = subprocess.run(
            [str(_CBRRKIT_WRAPPER), "-c", script],
            input=json.dumps(payload),
            capture_output=True, text=True, timeout=_CBRRKIT_TIMEOUT,
            cwd=str(_SCRIPT_DIR.parent),
        )
    except subprocess.TimeoutExpired:
        raise RuntimeError("CBRkit retrieval timed out")
    except FileNotFoundError:
        raise RuntimeError(f"cbrkit_python.sh not found: {_CBRRKIT_WRAPPER}")

    if result.returncode != 0:
        raise RuntimeError(
            f"CBRkit subprocess failed: {result.stderr[:500]}"
        )

    output = json.loads(result.stdout)
    if not output.get("success"):
        raise RuntimeError(
            f"CBRkit returned error: {output.get('error', 'unknown')}"
        )

    return output["results"], output["meta"]


def _build_cbrkit_script() -> str:
    """构建 CBRkit 子进程执行脚本（字符串形式）"""
    return '''
import json, sys
try:
    import cbrkit
    from cbrkit.retrieval import linear
    from cbrkit.sim import attribute_value, global_sim
    CBRRKIT_VERSION = cbrkit.__version__
except ImportError as e:
    print(json.dumps({"success": False, "error": f"cbrkit import failed: {e}"}))
    sys.exit(0)

payload = json.loads(sys.stdin.read())
new_case = payload["new_case"]
casebase = payload["casebase"]
top_k = payload["top_k"]
weights = payload["weights"]

# 展平案例库为 CBRkit attribute_value 字典
def to_attr_value(case):
    av = dict(case.get("attribute_value") or {})
    # 添加 BIM/CAD 复合字段（闭包函数会读取这些）
    if case.get("bim_elements"):
        av["__bim__"] = case["bim_elements"]
    if case.get("cad_indicators"):
        av["__cad__"] = case["cad_indicators"]
    return av

cbrkit_casebase = [
    {"case_id": c["case_id"], "attribute_value": to_attr_value(c)}
    for c in casebase
]

new_attr = to_attr_value(new_case)

# 使用 attribute_value.linear 作为简单实现（Demo 级别，不调用复杂适配器）
# 生产场景会注册 gis_similarity_func/cad_similarity_func 等自定义函数
attr_funcs = {
    k: attribute_value.linear()
    for k in new_attr.keys()
    if not k.startswith("__")
}
retriever = global_sim(attr_funcs, weights=weights.get("attr", 1.0))

try:
    result = linear(
        casebase=cbrkit_casebase,
        query=new_attr,
        global_sim_func=retriever,
        top_k=top_k,
    )
    ranked = []
    for r in result:
        case_id = r.get("case_id") if isinstance(r, dict) else getattr(r, "case_id", "")
        score = r.get("score", 0.0) if isinstance(r, dict) else getattr(r, "score", 0.0)
        # 找到原案例（保留来源/明细）
        original = next((c for c in casebase if c["case_id"] == case_id), {})
        ranked.append({
            **original,
            "score": float(score),
            "case_id": case_id,
        })
    print(json.dumps({
        "success": True,
        "results": ranked,
        "meta": {"mode": "cbrkit", "cbrkit_version": CBRRKIT_VERSION, "weights": weights}
    }, ensure_ascii=False, default=str))
except Exception as e:
    print(json.dumps({"success": False, "error": f"cbrkit retrieval failed: {e}"}))
'''


# ---------------------------------------------------------------------------
# Layer 3: 降级检索 — 纯 Python 实现
# ---------------------------------------------------------------------------

def retrieve_with_fallback(
    new_case: Dict[str, Any],
    casebase: List[Dict[str, Any]],
    top_k: int = 5,
    weights: Optional[Dict[str, float]] = None,
) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """降级检索：纯 Python 实现相同权重公式.

    与 cbrkit 模式使用相同的字段和权重，确保结果可比.
    """
    weights = weights or FALLBACK_WEIGHTS
    ranked = []

    for cand in casebase:
        if cand.get("case_id") == new_case.get("case_id"):
            continue  # 不检索自己
        score, detail = compute_combined_similarity(new_case, cand, weights)
        ranked.append({
            **cand,
            "score": score,
            "similarity_detail": detail,
        })

    ranked.sort(key=lambda x: x.get("score", 0.0), reverse=True)
    top = ranked[:top_k]

    meta = {
        "mode": "fallback",
        "cbrkit_version": None,
        "weights": weights,
        "total_candidates": len(casebase),
    }
    return top, meta


# ---------------------------------------------------------------------------
# 联合接口 — 自动选择 CBRkit 或降级模式
# ---------------------------------------------------------------------------

def retrieve(
    new_case: Dict[str, Any],
    casebase: List[Dict[str, Any]],
    top_k: int = 5,
    weights: Optional[Dict[str, float]] = None,
    force_fallback: bool = False,
) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """统一检索入口 — 自动选择 CBRkit 或降级模式.

    Args:
        new_case: 查询案例
        casebase: 案例库
        top_k: 返回前 K 个
        weights: 可选权重覆盖
        force_fallback: 强制使用降级模式（用于演示对比）

    Returns:
        (ranked_results, meta)
    """
    if force_fallback:
        return retrieve_with_fallback(new_case, casebase, top_k, weights)

    if check_cbrkit_available():
        try:
            return retrieve_with_cbrkit(new_case, casebase, top_k, weights)
        except Exception as e:
            logger.warning(f"CBRkit retrieval failed, falling back: {e}")
            results, meta = retrieve_with_fallback(new_case, casebase, top_k, weights)
            meta["fallback_reason"] = str(e)
            return results, meta

    return retrieve_with_fallback(new_case, casebase, top_k, weights)


# ---------------------------------------------------------------------------
# A/B 对比模式 — 同时运行两种模式对比结果
# ---------------------------------------------------------------------------

def retrieve_ab_comparison(
    new_case: Dict[str, Any],
    casebase: List[Dict[str, Any]],
    top_k: int = 5,
) -> Dict[str, Any]:
    """A/B 对比检索：同时运行 CBRkit 和降级模式.

    用于演示 CBRkit 与纯 Python 实现的差异.
    """
    cbrkit_results = []
    fallback_results = []
    cbrkit_error = None

    if check_cbrkit_available():
        try:
            cbrkit_results, _ = retrieve_with_cbrkit(
                new_case, casebase, top_k, DEFAULT_WEIGHTS
            )
        except Exception as e:
            cbrkit_error = str(e)

    fallback_results, _ = retrieve_with_fallback(
        new_case, casebase, top_k, FALLBACK_WEIGHTS
    )

    return {
        "cbrkit_results": cbrkit_results,
        "fallback_results": fallback_results,
        "cbrkit_available": check_cbrkit_available(),
        "cbrkit_error": cbrkit_error,
        "rank_correlation": _rank_correlation(cbrkit_results, fallback_results),
    }


def _rank_correlation(a: List[Dict], b: List[Dict]) -> Optional[float]:
    """计算两个排名列表的 Spearman 等级相关系数."""
    if len(a) < 2 or len(b) < 2:
        return None
    try:
        import statistics
        a_ranks = {r["case_id"]: i for i, r in enumerate(a)}
        b_ranks = {r["case_id"]: i for i, r in enumerate(b)}
        common = set(a_ranks) & set(b_ranks)
        if len(common) < 2:
            return None
        x = [a_ranks[c] for c in common]
        y = [b_ranks[c] for c in common]
        n = len(common)
        d_sq = sum((xi - yi) ** 2 for xi, yi in zip(x, y))
        return round(1 - 6 * d_sq / (n * (n * n - 1)), 4)
    except Exception:
        return None
