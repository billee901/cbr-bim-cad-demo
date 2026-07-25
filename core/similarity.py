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

# shapely 用于真实几何（WKT 建筑轮廓）IoU 计算；缺失时为可选降级
try:
    from shapely import wkt as shapely_wkt  # type: ignore
    from shapely.ops import unary_union  # type: ignore

    _HAS_SHAPELY = True
except ImportError:  # pragma: no cover - 环境依赖
    shapely_wkt = None  # type: ignore[assignment]
    unary_union = None  # type: ignore[assignment]
    _HAS_SHAPELY = False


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
# 案例指标建议项（系统提供，用户可在前端自行勾选指标并调整权重）
# ---------------------------------------------------------------------------
ATTRIBUTE_INDICATORS: List[Dict[str, Any]] = [
    {"key": "plot_ratio",         "label": "容积率",    "default_weight": 0.20, "min": 0.0, "max": 8.0},
    {"key": "building_density",    "label": "建筑密度",  "default_weight": 0.15, "min": 0.0, "max": 1.0},
    {"key": "green_ratio",         "label": "绿地率",    "default_weight": 0.10, "min": 0.0, "max": 1.0},
    {"key": "total_floor_area_m2", "label": "总建筑面积", "default_weight": 0.20, "min": 0.0, "max": 200_000.0},
    {"key": "height_m",            "label": "建筑高度",  "default_weight": 0.15, "min": 0.0, "max": 500.0},
    {"key": "storeys",             "label": "楼层数",    "default_weight": 0.10, "min": 1.0, "max": 100.0},
    {"key": "building_count",      "label": "建筑栋数",  "default_weight": 0.10, "min": 1.0, "max": 50.0},
]

# 三维（attr / bim / cad）建议权重
DIM_INDICATORS: List[Dict[str, Any]] = [
    {"key": "attr", "label": "属性相似度",    "default_weight": 0.30},
    {"key": "bim",  "label": "BIM 构件构成",  "default_weight": 0.40},
    {"key": "cad",  "label": "CAD 图层相似度", "default_weight": 0.30},
]

# 建议项默认全部启用；用户可取消勾选
DEFAULT_ENABLED_INDICATORS: List[str] = [i["key"] for i in ATTRIBUTE_INDICATORS]

# 增强维度（geo / struct / space）整体融合权重。
# 这些维度仅在对应数据存在时参与，否则基础三维分数保持不变，
# 避免把"无几何 / 无结构 / 无楼层"的案例强行压到中性值。
EXTRA_DIM_WEIGHT: float = 0.20


# ---------------------------------------------------------------------------
# 维度 1：属性相似度（数值字段）
# ---------------------------------------------------------------------------

def attribute_similarity(
    new_attr: Dict[str, Any],
    cand_attr: Dict[str, Any],
    indicator_weights: Optional[Dict[str, float]] = None,
) -> Tuple[float, Dict[str, Any]]:
    """计算数值属性相似度（指数衰减），支持用户自定义指标项与权重。

    indicator_weights: 用户自定义配置 {指标 key: 权重}。
        - 仅使用权重 > 0 的指标项（其余视为用户取消勾选）。
        - 权重在内部自动归一化（用户给相对值即可）。
        - 为 None 时回退到内置默认字段权重（全部 7 项）。
    Returns:
        (score in [0,1], detail dict)
    """
    # 内置默认字段权重（与 ATTRIBUTE_INDICATORS 建议值一致）
    default_field_weights = {
        "plot_ratio": 0.20,
        "building_density": 0.15,
        "green_ratio": 0.10,
        "total_floor_area_m2": 0.20,
        "height_m": 0.15,
        "storeys": 0.10,
        "building_count": 0.10,
    }

    if indicator_weights:
        # 仅保留权重 > 0 的指标项（即用户勾选的指标）
        active = {k: float(w) for k, w in indicator_weights.items() if w and w > 0}
        if not active:
            active = default_field_weights
    else:
        active = default_field_weights

    field_set = list(active.keys())
    total_weight = sum(active.values())

    details: Dict[str, Any] = {
        "fields": {},
        "weights": {k: round(v, 4) for k, v in active.items()},
        "active_count": len(field_set),
    }
    total = 0.0
    for f in field_set:
        w = active[f]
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
        total += w * score

    if total_weight > 0:
        total /= total_weight
    details["total_weight"] = round(total_weight, 4)
    if indicator_weights:
        disabled = [k for k in indicator_weights if k not in active]
        if disabled:
            details["disabled"] = disabled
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

def entity_type_similarity(
    new_cad: Optional[Dict[str, Any]],
    cand_cad: Optional[Dict[str, Any]],
) -> Tuple[float, Dict[str, Any]]:
    """计算 DWG 实体类型构成向量的余弦相似度.

    Fallback: 当 CAD 案例无图层数据时，用实体类型构成做相似度.
    """
    def _get_entity_types(cad) -> dict:
        dp = cad.get("dwg_parsed") or {}
        return dp.get("entity_types") or {} if dp else {}

    new_ets = _get_entity_types(new_cad)
    cand_ets = _get_entity_types(cand_cad)

    if not new_ets or not cand_ets:
        return 0.5, {"reason": "no_entity_types", "cad_enabled": False}

    all_keys = list(dict.fromkeys([*new_ets.keys(), *cand_ets.keys()]))
    a = np.array([float(new_ets.get(k, 0)) for k in all_keys])
    b = np.array([float(cand_ets.get(k, 0)) for k in all_keys])

    sim = _cosine(a, b)
    return round(sim, 6), {
        "cosine_similarity": round(sim, 6),
        "common_types": len(set(new_ets) & set(cand_ets)),
        "total_types_new": len(new_ets),
        "total_types_cand": len(cand_ets),
        "cad_enabled": True,
    }


def cad_similarity(
    new_cad: Optional[Dict[str, Any]],
    cand_cad: Optional[Dict[str, Any]],
) -> Tuple[float, Dict[str, Any]]:
    """计算 CAD 相似度（图层 Jaccard + 指标 + 实体类型构成）.

    Priority:
        1. 图层 Jaccard（如果有图层数据）
        2. 实体类型构成余弦相似度（作为 fallback）
        3. 指标相似度（always）
    Returns:
        (score in [0,1], detail dict)
        任一方无 CAD 数据时返回中性值 0.5
    """
    if not new_cad or not cand_cad:
        return 0.5, {"reason": "one_side_missing", "cad_enabled": False}

    new_layers = set((new_cad.get("layers") or {}).keys())
    cand_layers = set((cand_cad.get("layers") or {}).keys())

    # 指标相似度（always）
    new_ind = new_cad.get("raw_indicators") or {}
    cand_ind = cand_cad.get("raw_indicators") or {}
    indicator_sim = _indicator_similarity(new_ind, cand_ind)

    # 图层 Jaccard or 实体类型 fallback
    if new_layers and cand_layers:
        intersection = new_layers & cand_layers
        union = new_layers | cand_layers
        sim = len(intersection) / len(union) if union else 0.0
        detail = {
            "method": "layer_jaccard",
            "layer_jaccard": round(sim, 6),
            "common_layers": sorted(intersection),
            "common_layer_count": len(intersection),
            "total_layers_new": len(new_layers),
            "total_layers_cand": len(cand_layers),
        }
    else:
        et_score, et_detail = entity_type_similarity(new_cad, cand_cad)
        sim = et_score
        detail = {"method": "entity_type_cosine", **et_detail}

    detail["indicator_similarity"] = round(indicator_sim, 6)

    # 加权：图层/实体 0.5 + 指标 0.5
    total = 0.5 * sim + 0.5 * indicator_sim

    detail["cad_enabled"] = True
    return round(total, 6), detail


# ---------------------------------------------------------------------------
# 联合接口：六维加权相似度（降级模式专用，CBRkit 模式由 cbrkit_bridge 调用）
# ---------------------------------------------------------------------------

# ---------------------------------------------------------------------------
# 增强维度（可选，按需激活）
# ---------------------------------------------------------------------------

def _parse_wkt_polygons(wkt_list: Any) -> List[Any]:
    """将 WKT 字符串列表解析为 shapely 多边形；解析失败的跳过。"""
    if not _HAS_SHAPELY or not wkt_list:
        return []
    polys: List[Any] = []
    for w in wkt_list:
        if not isinstance(w, str):
            continue
        try:
            g = shapely_wkt.loads(w)
        except Exception:
            continue
        if g is not None and g.geom_type in ("Polygon", "MultiPolygon"):
            polys.append(g)
    return polys


def geometry_iou_similarity(
    new_case: Dict[str, Any],
    cand_case: Dict[str, Any],
) -> Tuple[float, bool]:
    """真实几何相似度：建筑轮廓 WKT 的 IoU +（可选）用地红线重叠度。

    仅当双方 cad_indicators 均含 building_outlines_wkt 时激活；
    shapely 缺失或任一无几何时返回 (0.5, False)，不参与融合。
    """
    if not _HAS_SHAPELY:
        return 0.5, False
    ncad = new_case.get("cad_indicators") or {}
    ccad = cand_case.get("cad_indicators") or {}
    n_out = _parse_wkt_polygons(ncad.get("building_outlines_wkt"))
    c_out = _parse_wkt_polygons(ccad.get("building_outlines_wkt"))
    if not n_out or not c_out:
        return 0.5, False
    try:
        n_union = unary_union(n_out)
        c_union = unary_union(c_out)
        inter = n_union.intersection(c_union).area
        union = n_union.union(c_union).area
        iou = (inter / union) if union > 1e-9 else 0.0
        n_site = _parse_wkt_polygons(ncad.get("site_boundary_wkt"))
        c_site = _parse_wkt_polygons(ccad.get("site_boundary_wkt"))
        if n_site and c_site:
            s_inter = unary_union(n_site).intersection(unary_union(c_site)).area
            s_union = unary_union(n_site).union(unary_union(c_site)).area
            site_iou = (s_inter / s_union) if s_union > 1e-9 else 0.0
            score = 0.7 * iou + 0.3 * site_iou
        else:
            score = iou
        return round(float(score), 6), True
    except Exception:
        return 0.5, False


def _layer_profile(cad: Dict[str, Any]) -> Dict[str, float]:
    """从 cad_indicators.layers 提取 {图层: 实体数} 结构画像。"""
    layers = cad.get("layers") or {}
    return {name: float(v.get("entity_count", 0)) for name, v in layers.items()}


def cad_structure_similarity(
    new_case: Dict[str, Any],
    cand_case: Dict[str, Any],
) -> Tuple[float, bool]:
    """CAD 图层实体数构成（绘图结构）相似度 — 对数压缩后余弦。

    基于 cad_indicators.layers[layer].entity_count，对双方均可用
    （档案入库与真实 DXF 解析都会产出 layers），因此该维度稳定激活。
    当任一案例无 layers 数据时返回 (0.5, False)，不参与融合。
    """
    new_cad = new_case.get("cad_indicators")
    cand_cad = cand_case.get("cad_indicators")
    if not new_cad or not cand_cad:
        return 0.5, False
    p_n = _layer_profile(new_cad)
    p_c = _layer_profile(cand_cad)
    if not p_n or not p_c:
        return 0.5, False
    keys = sorted(set(p_n) | set(p_c))
    a = np.log1p(np.array([p_n.get(k, 0.0) for k in keys], dtype=float))
    b = np.log1p(np.array([p_c.get(k, 0.0) for k in keys], dtype=float))
    score = _cosine(a, b)
    return round(float(score), 6), True


def _storey_vector(sh: Any) -> List[float]:
    """将 storey_heights（dict{floor: elevation} 或 list[elevation]）转为
    按楼层从低到高排列的标高向量。"""
    if not sh:
        return []
    try:
        if isinstance(sh, dict):
            items = sorted(sh.items(), key=lambda kv: float(kv[1]))
            return [float(v) for _, v in items]
        return [float(x) for x in sh]
    except (TypeError, ValueError):
        return []


def bim_spatial_similarity(
    new_case: Dict[str, Any],
    cand_case: Dict[str, Any],
) -> Tuple[float, bool]:
    """BIM 楼层竖向分布相似度 — 基于 storey_heights 向量余弦 + 楼层数惩罚。

    仅当双方 bim_elements 均含 storey_heights 时激活。
    storey_heights 可能是 dict（{楼层名: 标高}）或 list（标高序列），均兼容。
    """
    new_bim = new_case.get("bim_elements")
    cand_bim = cand_case.get("bim_elements")
    if not new_bim or not cand_bim:
        return 0.5, False
    v_n = _storey_vector(new_bim.get("storey_heights"))
    v_c = _storey_vector(cand_bim.get("storey_heights"))
    if not v_n or not v_c:
        return 0.5, False
    n = max(len(v_n), len(v_c))
    a = np.array([v_n[i] if i < len(v_n) else 0.0 for i in range(n)])
    b = np.array([v_c[i] if i < len(v_c) else 0.0 for i in range(n)])
    sim = _cosine(a, b)
    cov_n, cov_c = len(v_n), len(v_c)
    cov_sim = 1.0 - abs(cov_n - cov_c) / max(cov_n, cov_c, 1)
    score = 0.7 * sim + 0.3 * cov_sim
    return round(float(score), 6), True


def compute_combined_similarity(
    new_case: Dict[str, Any],
    cand_case: Dict[str, Any],
    weights: Optional[Dict[str, float]] = None,
    indicator_weights: Optional[Dict[str, float]] = None,
) -> Tuple[float, Dict[str, Any]]:
    """计算多维度加权相似度（基础三维 + 可选增强维度）。

    weights: 默认 FALLBACK_WEIGHTS，可覆盖。
    增强维度（geo / struct / space）仅在对应数据存在时参与融合，
    否则基础三维分数保持不变。
    """
    weights = weights or FALLBACK_WEIGHTS

    attr_score, _ = attribute_similarity(
        new_case.get("attribute_value") or {},
        cand_case.get("attribute_value") or {},
        indicator_weights,
    )
    bim_score, _ = bim_similarity(
        new_case.get("bim_elements"),
        cand_case.get("bim_elements"),
    )
    cad_score, _ = cad_similarity(
        new_case.get("cad_indicators"),
        cand_case.get("cad_indicators"),
    )

    base = (
        weights["attr"] * attr_score
        + weights["bim"] * bim_score
        + weights["cad"] * cad_score
    )

    # 增强维度（按需激活）
    geo_score, geo_active = geometry_iou_similarity(new_case, cand_case)
    struct_score, struct_active = cad_structure_similarity(new_case, cand_case)
    space_score, space_active = bim_spatial_similarity(new_case, cand_case)

    detail: Dict[str, Any] = {
        "attr": {"score": attr_score, "weight": weights["attr"], "active": True},
        "bim": {"score": bim_score, "weight": weights["bim"], "active": True},
        "cad": {"score": cad_score, "weight": weights["cad"], "active": True},
        "geo": {"score": geo_score, "active": geo_active},
        "struct": {"score": struct_score, "active": struct_active},
        "space": {"score": space_score, "active": space_active},
        "extra_weight": EXTRA_DIM_WEIGHT,
        "mode": "fallback",
    }

    extra_scores: List[float] = []
    if geo_active:
        extra_scores.append(geo_score)
    if struct_active:
        extra_scores.append(struct_score)
    if space_active:
        extra_scores.append(space_score)

    if extra_scores:
        extra_avg = sum(extra_scores) / len(extra_scores)
        combined = (1 - EXTRA_DIM_WEIGHT) * base + EXTRA_DIM_WEIGHT * extra_avg
    else:
        combined = base

    detail["total"] = round(combined, 6)
    detail["extra_active"] = bool(extra_scores)
    return round(combined, 6), detail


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
