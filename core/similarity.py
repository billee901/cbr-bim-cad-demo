# core/similarity.py
"""
多维度相似度计算 — Demo 精简版.

设计要点（与生产方案差异）:
    - 不依赖 BGE 嵌入（生产方案用语义嵌入）
    - 不依赖 PostGIS（生产方案用六因子空间分析）
    - 仅做 attribute 数值相似度 + BIM 构件构成相似度 + CAD 图层相似度
    - 中性值 0.5 处理缺失字段（参考生产方案阈值分类规则）

支持两种模式:
    1. CBRkit 模式（Python ≥3.13 环境）：通过闭包适配器调用 cbrkit.retrieval
    2. 降级模式（Python 3.9 主环境）：纯 Python 实现，相同权重公式
"""

from __future__ import annotations

import math
from typing import Any, Dict, List, Optional, Tuple

import numpy as np


# 默认权重（与生产方案对齐，6 维混合相似度）
DEFAULT_WEIGHTS: Dict[str, float] = {
    "attr": 0.30,       # 属性相似度（数值字段）
    "bim": 0.40,        # BIM 构件构成相似度（仅 BIM 来源）
    "cad": 0.30,        # CAD 图层相似度（仅 CAD 来源）
}

# 降级模式权重（无 CBRkit 时）
FALLBACK_WEIGHTS: Dict[str, float] = {
    "attr": 0.50,
    "bim": 0.30,
    "cad": 0.20,
}


# ---------------------------------------------------------------------------
# 维度 1：属性相似度（数值字段）
# ---------------------------------------------------------------------------

def attribute_similarity(
    new_attr: Dict[str, Any],
    cand_attr: Dict[str, Any],
) -> Tuple[float, Dict[str, Any]]:
    """计算 7 个数值属性的相似度.

    使用 Z-score 自适应归一化 + 指数衰减（与生产方案对齐）.
    Returns:
        (score in [0,1], detail dict)
    """
    fields = ["plot_ratio", "building_density", "green_ratio",
              "total_floor_area_m2", "height_m", "storeys", "building_count"]
    details: Dict[str, Any] = {"fields": {}, "weights": {}}
    total = 0.0
    total_weight = 0.0

    # 字段权重（与生产方案 INDICATOR_CONFIG 对齐）
    field_weights = {
        "plot_ratio": 0.20,
        "building_density": 0.15,
        "green_ratio": 0.10,
        "total_floor_area_m2": 0.20,
        "height_m": 0.15,
        "storeys": 0.10,
        "building_count": 0.10,
    }

    for f in fields:
        w = field_weights[f]
        nv = _safe_float(new_attr.get(f), 0.5)
        cv = _safe_float(cand_attr.get(f), 0.5)

        # 归一化到 [0, 1]（使用 _NORMALIZE_RANGES，与 case_unifier 一致）
        nv_norm = _normalize_value(f, nv)
        cv_norm = _normalize_value(f, cv)

        # 指数衰减相似度
        diff = abs(nv_norm - cv_norm)
        score = math.exp(-3.0 * diff)  # 与生产方案 _DECAY_K 一致

        details["fields"][f] = {
            "new": nv,
            "cand": cv,
            "new_norm": round(nv_norm, 4),
            "cand_norm": round(cv_norm, 4),
            "score": round(score, 4),
        }
        details["weights"][f] = w

        total += w * score
        total_weight += w

    if total_weight > 0:
        total /= total_weight
    details["total_weight"] = round(total_weight, 4)
    return round(total, 6), details


# ---------------------------------------------------------------------------
# 维度 2：BIM 构件构成相似度（余弦相似度）
# ---------------------------------------------------------------------------

def bim_similarity(
    new_bim: Optional[Dict[str, Any]],
    cand_bim: Optional[Dict[str, Any]],
) -> Tuple[float, Dict[str, Any]]:
    """计算 BIM 构件类型计数向量的余弦相似度.

    Returns:
        (score in [0,1], detail dict)
        任一方无 BIM 数据时返回中性值 0.5
    """
    if not new_bim or not cand_bim:
        return 0.5, {"reason": "one_side_missing", "bim_enabled": False}

    new_counts = new_bim.get("element_type_counts") or {}
    cand_counts = cand_bim.get("element_type_counts") or {}

    if not new_counts or not cand_counts:
        return 0.5, {"reason": "no_elements", "bim_enabled": False}

    # 构造联合键
    all_keys = list(dict.fromkeys([*new_counts.keys(), *cand_counts.keys()]))
    a = np.array([float(new_counts.get(k, 0)) for k in all_keys])
    b = np.array([float(cand_counts.get(k, 0)) for k in all_keys])

    sim = _cosine(a, b)
    return round(sim, 6), {
        "cosine_similarity": round(sim, 6),
        "common_types": len(set(new_counts) & set(cand_counts)),
        "total_types_new": len(new_counts),
        "total_types_cand": len(cand_counts),
        "bim_enabled": True,
    }


# ---------------------------------------------------------------------------
# 维度 3：CAD 图层相似度（Jaccard）
# ---------------------------------------------------------------------------

def cad_similarity(
    new_cad: Optional[Dict[str, Any]],
    cand_cad: Optional[Dict[str, Any]],
) -> Tuple[float, Dict[str, Any]]:
    """计算 CAD 图层集合的 Jaccard 相似度.

    Returns:
        (score in [0,1], detail dict)
        任一方无 CAD 数据时返回中性值 0.5
    """
    if not new_cad or not cand_cad:
        return 0.5, {"reason": "one_side_missing", "cad_enabled": False}

    new_layers = set((new_cad.get("layers") or {}).keys())
    cand_layers = set((cand_cad.get("layers") or {}).keys())

    if not new_layers or not cand_layers:
        return 0.5, {"reason": "no_layers", "cad_enabled": False}

    # Jaccard
    intersection = new_layers & cand_layers
    union = new_layers | cand_layers
    sim = len(intersection) / len(union) if union else 0.0

    # 加入指标相似度（容积率/密度/绿地率）
    new_ind = new_cad.get("raw_indicators") or {}
    cand_ind = cand_cad.get("raw_indicators") or {}
    indicator_sim = _indicator_similarity(new_ind, cand_ind)

    # 加权：图层 Jaccard 0.5 + 指标相似度 0.5
    total = 0.5 * sim + 0.5 * indicator_sim

    return round(total, 6), {
        "layer_jaccard": round(sim, 6),
        "indicator_similarity": round(indicator_sim, 6),
        "common_layers": sorted(intersection),
        "common_layer_count": len(intersection),
        "total_layers_new": len(new_layers),
        "total_layers_cand": len(cand_layers),
        "cad_enabled": True,
    }


# ---------------------------------------------------------------------------
# 联合接口：六维加权相似度（降级模式专用，CBRkit 模式由 cbrkit_bridge 调用）
# ---------------------------------------------------------------------------

def compute_combined_similarity(
    new_case: Dict[str, Any],
    cand_case: Dict[str, Any],
    weights: Optional[Dict[str, float]] = None,
) -> Tuple[float, Dict[str, Any]]:
    """计算降级模式下的三维度加权相似度.

    weights: 默认 FALLBACK_WEIGHTS，可覆盖.
    """
    weights = weights or FALLBACK_WEIGHTS

    attr_score, attr_detail = attribute_similarity(
        new_case.get("attribute_value") or {},
        cand_case.get("attribute_value") or {},
    )
    bim_score, bim_detail = bim_similarity(
        new_case.get("bim_elements"),
        cand_case.get("bim_elements"),
    )
    cad_score, cad_detail = cad_similarity(
        new_case.get("cad_indicators"),
        cand_case.get("cad_indicators"),
    )

    total = (
        weights["attr"] * attr_score
        + weights["bim"] * bim_score
        + weights["cad"] * cad_score
    )

    return round(total, 6), {
        "attr": {"score": attr_score, "weight": weights["attr"], "detail": attr_detail},
        "bim": {"score": bim_score, "weight": weights["bim"], "detail": bim_detail},
        "cad": {"score": cad_score, "weight": weights["cad"], "detail": cad_detail},
        "total": round(total, 6),
        "mode": "fallback",
    }


# ---------------------------------------------------------------------------
# 内部辅助
# ---------------------------------------------------------------------------

_NORMALIZE_RANGES = {
    "plot_ratio": (0.0, 8.0),
    "building_density": (0.0, 1.0),
    "green_ratio": (0.0, 1.0),
    "total_floor_area_m2": (0.0, 200_000.0),
    "height_m": (0.0, 500.0),
    "storeys": (1.0, 100.0),
    "building_count": (1.0, 50.0),
}


def _normalize_value(field: str, val: float) -> float:
    vmin, vmax = _NORMALIZE_RANGES.get(field, (0.0, 1.0))
    if vmax == vmin:
        return 0.5
    return max(0.0, min(1.0, (val - vmin) / (vmax - vmin)))


def _cosine(a: np.ndarray, b: np.ndarray) -> float:
    norm = float(np.linalg.norm(a) * np.linalg.norm(b))
    if norm < 1e-12:
        return 0.0
    return float(np.dot(a, b) / norm)


def _indicator_similarity(
    a: Dict[str, Any], b: Dict[str, Any]
) -> float:
    """CAD 经济技术指标相似度（指数衰减）"""
    fields = ["plot_ratio", "building_density", "green_ratio", "height"]
    total = 0.0
    count = 0
    for f in fields:
        av = _safe_float(a.get(f), None)
        bv = _safe_float(b.get(f), None)
        if av is None or bv is None:
            continue
        # 归一化差值
        vmin, vmax = _NORMALIZE_RANGES.get(f, (0.0, 1.0))
        if vmax == vmin:
            continue
        an = max(0.0, min(1.0, (av - vmin) / (vmax - vmin)))
        bn = max(0.0, min(1.0, (bv - vmin) / (vmax - vmin)))
        diff = abs(an - bn)
        total += math.exp(-3.0 * diff)
        count += 1
    return total / count if count > 0 else 0.5


def _safe_float(v: Any, default: Optional[float] = 0.0) -> Optional[float]:
    if v is None:
        return default
    try:
        return float(v)
    except (TypeError, ValueError):
        return default
