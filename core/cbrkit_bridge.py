# core/cbrkit_bridge.py
"""
CBRkit 桥接层 — 直接 import + 降级检索.

架构变更（2026-07-22）：
    CBRkit + ifcopenshell 已封装进项目 .venv（Python 3.14），不再需要子进程桥接。
    所有依赖统一在项目 venv 内，不与其他项目混用。
    retrieve_with_cbrkit() 直接 import cbrkit 并调用 1.5.3 API。

设计要点:
    - 闭包捕获查询案例，绕过 CBRkit 函数式 API 的 (x, y) -> float 约束
    - CBRkit 不可用时降级为纯 Python similarity.py（相同权重公式）
    - 正常模式下 CBRkit + ifcopenshell 均在 venv 内可用

两层架构:
    Layer 1: CBRkit 直接调用（attribute_value + numbers.linear 检索）
    Layer 2: 降级检索（CBRkit 不可用时启用，纯 Python 实现）
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional, Tuple
from importlib.metadata import version as _pkg_version

from .similarity import (
    DEFAULT_WEIGHTS,
    FALLBACK_WEIGHTS,
    attribute_similarity,
    bim_similarity,
    cad_similarity,
    compute_combined_similarity,
)

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# 健康检查
# ---------------------------------------------------------------------------

def check_cbrkit_available() -> bool:
    """检测 CBRkit 是否可用（项目 .venv 内直接 import）."""
    try:
        import cbrkit  # noqa: F401
        return True
    except ImportError:
        return False


def get_cbrkit_version() -> Optional[str]:
    """获取 CBRkit 版本号."""
    try:
        return _pkg_version("cbrkit")
    except Exception:
        return None


# ---------------------------------------------------------------------------
# Layer 1: CBRkit 直接调用（正常模式）
# ---------------------------------------------------------------------------

def retrieve_with_cbrkit(
    new_case: Dict[str, Any],
    casebase: List[Dict[str, Any]],
    top_k: int = 5,
    weights: Optional[Dict[str, float]] = None,
    indicator_weights: Optional[Dict[str, float]] = None,
) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """通过 CBRkit 直接调用检索（正常模式）.

    使用 CBRkit 1.5.3 API:
        - cbrkit.retrieval.build() 构建检索器
        - cbrkit.sim.attribute_value() 属性相似度
        - cbrkit.sim.numbers.linear() 数值线性相似度
        - cbrkit.retrieval.apply_query() 执行检索

    三维度组合（与降级模式一致，确保结果可比）:
        - attr: CBRkit attribute_value 检索（7 个数值字段）
        - bim:  Python 余弦相似度（BIM 构件构成）
        - cad:  Python Jaccard 相似度（CAD 图层）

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
    import cbrkit
    from .similarity import _NORMALIZE_RANGES

    weights = weights or DEFAULT_WEIGHTS

    # 属性相似度：用户自定义了指标/权重时改用 Python 计算以尊重配置；
    # 否则用 CBRkit 原生 attribute_value 检索（默认 7 字段）。
    attr_scores: Dict[str, float] = {}
    if indicator_weights is None:
        # 1. 构建属性相似度函数（每个字段用 numbers.linear，max=归一化范围）
        attr_sim_funcs = {}
        for field, (vmin, vmax) in _NORMALIZE_RANGES.items():
            attr_sim_funcs[field] = cbrkit.sim.numbers.linear(
                max=vmax - vmin, min=0.0
            )

        # 2. 构建检索器
        retriever = cbrkit.retrieval.build(
            cbrkit.sim.attribute_value(
                attributes=attr_sim_funcs,
                aggregator=cbrkit.sim.aggregator(pooling="mean"),
                default=0.5,  # 缺失字段返回中性值
            )
        )

        # 3. 转换案例库为 CBRkit 格式（dict: case_id -> attribute_value）
        cbrkit_casebase: Dict[str, Dict[str, Any]] = {}
        for case in casebase:
            av = case.get("attribute_value") or {}
            cbrkit_casebase[case["case_id"]] = dict(av)

        query_av = dict(new_case.get("attribute_value") or {})

        # 4. 执行 CBRkit 检索
        result = cbrkit.retrieval.apply_query(
            casebase=cbrkit_casebase,
            query=query_av,
            retrievers=retriever,
        )

        # 5. 提取 CBRkit 属性相似度排名
        for step in result.steps:
            for _q_name, q_result in step.queries.items():
                for case_id, sim_obj in q_result.similarities.items():
                    score = sim_obj.value if hasattr(sim_obj, "value") else float(sim_obj)
                    attr_scores[case_id] = float(score)
    else:
        # 用户自定义指标/权重：直接由 Python 计算属性相似度（尊重勾选与权重）
        for cand in casebase:
            s, _ = attribute_similarity(
                new_case.get("attribute_value") or {},
                cand.get("attribute_value") or {},
                indicator_weights,
            )
            attr_scores[cand["case_id"]] = s

    # 6. 组合三维度（attr from CBRkit + bim/cad from Python）
    ranked = []
    for cand in casebase:
        if cand.get("case_id") == new_case.get("case_id"):
            continue  # 不检索自己

        case_id = cand["case_id"]
        attr_score = attr_scores.get(case_id, 0.5)

        bim_score, bim_detail = bim_similarity(
            new_case.get("bim_elements"),
            cand.get("bim_elements"),
        )
        cad_score, cad_detail = cad_similarity(
            new_case.get("cad_indicators"),
            cand.get("cad_indicators"),
        )

        total = (
            weights["attr"] * attr_score
            + weights["bim"] * bim_score
            + weights["cad"] * cad_score
        )

        ranked.append({
            **cand,
            "score": round(total, 6),
            "similarity_detail": {
                "attr": {"score": round(attr_score, 6), "weight": weights["attr"]},
                "bim": {"score": round(bim_score, 6), "weight": weights["bim"], "detail": bim_detail},
                "cad": {"score": round(cad_score, 6), "weight": weights["cad"], "detail": cad_detail},
                "total": round(total, 6),
                "mode": "cbrkit",
            },
        })

    ranked.sort(key=lambda x: x.get("score", 0.0), reverse=True)
    top = ranked[:top_k]

    meta = {
        "mode": "cbrkit",
        "cbrkit_version": get_cbrkit_version(),
        "weights": weights,
        "indicator_weights": indicator_weights,
        "total_candidates": len(casebase),
    }
    return top, meta


# ---------------------------------------------------------------------------
# Layer 2: 降级检索 — 纯 Python 实现
# ---------------------------------------------------------------------------

def retrieve_with_fallback(
    new_case: Dict[str, Any],
    casebase: List[Dict[str, Any]],
    top_k: int = 5,
    weights: Optional[Dict[str, float]] = None,
    indicator_weights: Optional[Dict[str, float]] = None,
) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """降级检索：纯 Python 实现相同权重公式.

    与 cbrkit 模式使用相同的字段和权重，确保结果可比.
    """
    weights = weights or FALLBACK_WEIGHTS
    ranked = []

    for cand in casebase:
        if cand.get("case_id") == new_case.get("case_id"):
            continue  # 不检索自己
        score, detail = compute_combined_similarity(new_case, cand, weights, indicator_weights)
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
        "indicator_weights": indicator_weights,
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
    indicator_weights: Optional[Dict[str, float]] = None,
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
        return retrieve_with_fallback(new_case, casebase, top_k, weights, indicator_weights)

    if check_cbrkit_available():
        try:
            return retrieve_with_cbrkit(new_case, casebase, top_k, weights, indicator_weights)
        except Exception as e:
            logger.warning(f"CBRkit retrieval failed, falling back: {e}")
            results, meta = retrieve_with_fallback(new_case, casebase, top_k, weights, indicator_weights)
            meta["fallback_reason"] = str(e)
            return results, meta

    return retrieve_with_fallback(new_case, casebase, top_k, weights, indicator_weights)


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
