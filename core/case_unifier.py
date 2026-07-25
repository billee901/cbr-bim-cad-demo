# core/case_unifier.py
"""
案例统一层 — 将 BIM/CAD 来源的解析结果展平为统一的 attribute_value 字典.

这是 CBRkit 与 CAD/BIM 数据共享应用的核心.
通过统一的字段名，CBRkit 可以同时检索 BIM 来源和 CAD 来源的案例.

设计要点:
    - 来源无关的字段统一为相同 key（plot_ratio/height_m 等）
    - 来源相关的字段保留为子字典（bim_elements/cad_indicators）
    - 缺失字段填中性值 0.5，避免拖低总分（参考生产方案阈值分类规则）
    - 输出可直接序列化为 JSON，存入 data/cases.json
"""

from __future__ import annotations

from typing import Any, Dict, Optional, Union

from .bim_extractor import BIMExtractionResult
from .cad_extractor import CADExtractionResult

# 统一 attribute_value 字段表（与生产方案对齐）
UNIFIED_FIELDS = {
    "plot_ratio": {"default": 0.5, "type": float, "weight": 0.15},
    "building_density": {"default": 0.5, "type": float, "weight": 0.10},
    "green_ratio": {"default": 0.5, "type": float, "weight": 0.08},
    "total_floor_area_m2": {"default": 0.5, "type": float, "weight": 0.12},
    "height_m": {"default": 0.5, "type": float, "weight": 0.10},
    "storeys": {"default": 0.5, "type": int, "weight": 0.05},
    "building_count": {"default": 0.5, "type": int, "weight": 0.05},
}

# 中性值：缺失字段统一填这个（避免 0 拖低相似度）
NEUTRAL_VALUE = 0.5


def unify_bim_result(
    result: BIMExtractionResult,
    case_id: str,
    case_name: str = "",
) -> Dict[str, Any]:
    """将 BIMExtractionResult 展平为统一案例字典.

    Returns:
        {
            "case_id": "case_bim_001",
            "case_name": "某商业综合体",
            "source": "bim",
            "attribute_value": {  # CBRkit 检索用的统一字段
                "plot_ratio": 2.5,
                "building_density": 0.35,
                ...
            },
            "bim_elements": {...},   # BIM 来源明细
            "cad_indicators": None,  # CAD 来源明细（None 表示无）
            "meta": {
                "ifc_schema": "IFC4",
                "authoring_tool": "Revit",
                "parse_mode": "real",
                ...
            }
        }
    """
    declared = result.declared_params or {}

    attr = {
        "plot_ratio": _safe_float(declared.get("plot_ratio"), NEUTRAL_VALUE),
        "building_density": _safe_float(
            declared.get("density") or declared.get("building_density"),
            NEUTRAL_VALUE,
        ),
        "green_ratio": NEUTRAL_VALUE,  # BIM 通常没有绿地率，填中性
        "total_floor_area_m2": _safe_float(
            declared.get("total_floor_area_m2"),
            NEUTRAL_VALUE,
        ),
        "height_m": _safe_float(
            declared.get("height") or declared.get("height_m"),
            NEUTRAL_VALUE,
        ),
        "storeys": int(declared.get("storeys") or result.storey_count or 0),
        "building_count": int(declared.get("building_count") or result.building_count or 1),
    }

    # 归一化到 [0, 1] 用于相似度计算（与 CAD 来源共享同一归一化标准）
    attr_normalized = _normalize_attributes(attr)

    return {
        "case_id": case_id,
        "case_name": case_name or result.project_name or case_id,
        "source": "bim",
        "attribute_value": attr,
        "attribute_value_normalized": attr_normalized,
        "bim_elements": {
            "element_type_counts": result.element_type_counts,
            "material_breakdown": result.material_breakdown,
            "storey_heights": result.storey_heights,
            "total_elements": sum(result.element_type_counts.values()),
            "space_count": result.space_count,
        },
        "cad_indicators": None,
        "meta": {
            "ifc_schema": result.ifc_schema,
            "authoring_tool": result.authoring_tool,
            "parse_mode": result.parse_mode,
            "file_hash": result.file_hash[:16] if result.file_hash else "",
            "warnings": result.warnings,
        },
    }


def unify_cad_result(
    result: CADExtractionResult,
    case_id: str,
    case_name: str = "",
) -> Dict[str, Any]:
    """将 CADExtractionResult 展平为统一案例字典."""
    ind = result.indicators or {}

    attr = {
        "plot_ratio": _safe_float(ind.get("plot_ratio"), NEUTRAL_VALUE),
        "building_density": _safe_float(
            ind.get("building_density"),
            NEUTRAL_VALUE,
        ) / 100.0 if ind.get("building_density") else NEUTRAL_VALUE,  # 百分比 → 比例
        "green_ratio": _safe_float(ind.get("green_ratio"), NEUTRAL_VALUE)
        / 100.0 if ind.get("green_ratio") else NEUTRAL_VALUE,
        "total_floor_area_m2": _safe_float(
            ind.get("total_floor_area"), NEUTRAL_VALUE
        ),
        "height_m": _safe_float(ind.get("height"), NEUTRAL_VALUE),
        "storeys": max(1, int(_safe_float(ind.get("height"), 12) / 3.6)),
        "building_count": int(ind.get("building_count") or 1),
    }

    attr_normalized = _normalize_attributes(attr)

    return {
        "case_id": case_id,
        "case_name": case_name or case_id,
        "source": "cad",
        "attribute_value": attr,
        "attribute_value_normalized": attr_normalized,
        "bim_elements": None,
        "cad_indicators": {
            "raw_indicators": ind,
            "layers": result.layers,
            "building_outlines_count": len(result.building_outlines_wkt),
            "building_outlines_wkt": result.building_outlines_wkt,
            "site_boundary": result.site_boundary_wkt or "no",
            "data_completeness": result.data_completeness,
            "tarch_version": result.tarch_version,
            "crs": result.crs or "guangzhou",
            "crs_confidence": result.crs_confidence,
        },
        "meta": {
            "dxf_version": result.dxf_version,
            "parse_mode": result.parse_mode,
            "file_hash": result.file_hash[:16] if result.file_hash else "",
            "warnings": result.warnings,
        },
    }


def unify_manual_case(
    case_id: str,
    case_name: str,
    plot_ratio: float,
    building_density: float,
    green_ratio: float,
    total_floor_area_m2: float,
    height_m: float,
    storeys: int,
    building_count: int,
    source: str = "manual",
) -> Dict[str, Any]:
    """手工录入案例（无文件上传，直接填表）."""
    attr = {
        "plot_ratio": _safe_float(plot_ratio, NEUTRAL_VALUE),
        "building_density": _safe_float(building_density, NEUTRAL_VALUE),
        "green_ratio": _safe_float(green_ratio, NEUTRAL_VALUE),
        "total_floor_area_m2": _safe_float(total_floor_area_m2, NEUTRAL_VALUE),
        "height_m": _safe_float(height_m, NEUTRAL_VALUE),
        "storeys": int(storeys or 1),
        "building_count": int(building_count or 1),
    }
    return {
        "case_id": case_id,
        "case_name": case_name,
        "source": source,
        "attribute_value": attr,
        "attribute_value_normalized": _normalize_attributes(attr),
        "bim_elements": None,
        "cad_indicators": None,
        "meta": {
            "parse_mode": "manual",
            "warnings": [],
        },
    }


# ---------------------------------------------------------------------------
# 内部辅助
# ---------------------------------------------------------------------------

# 归一化范围（与生产方案 INDICATOR_CONFIG 对齐）
_NORMALIZE_RANGES = {
    "plot_ratio": (0.0, 8.0),
    "building_density": (0.0, 1.0),
    "green_ratio": (0.0, 1.0),
    "total_floor_area_m2": (0.0, 200_000.0),
    "height_m": (0.0, 500.0),
    "storeys": (1.0, 100.0),
    "building_count": (1.0, 50.0),
}


def _normalize_attributes(attr: Dict[str, Any]) -> Dict[str, float]:
    """归一化到 [0, 1] 区间（min-max scaling）"""
    out = {}
    for key, (vmin, vmax) in _NORMALIZE_RANGES.items():
        val = _safe_float(attr.get(key), NEUTRAL_VALUE)
        if vmax != vmin:
            norm = max(0.0, min(1.0, (val - vmin) / (vmax - vmin)))
        else:
            norm = 0.5
        out[key] = round(norm, 6)
    return out


def _safe_float(v: Any, default: float = 0.0) -> float:
    """安全转 float，失败返回默认值"""
    if v is None:
        return default
    try:
        return float(v)
    except (TypeError, ValueError):
        return default


# ---------------------------------------------------------------------------
# 案例合并：将不同来源的案例合并到一个查询案例中
# ---------------------------------------------------------------------------

def merge_query_case(
    bim_result: Optional[BIMExtractionResult] = None,
    cad_result: Optional[CADExtractionResult] = None,
    manual_overrides: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """合并多源查询案例（Demo 演示用，生产场景少见）.

    场景：用户同时上传 IFC 和 DXF，需要合并为一个查询案例.
    """
    case = None
    if bim_result:
        case = unify_bim_result(bim_result, "query_case", "查询案例")
    elif cad_result:
        case = unify_cad_result(cad_result, "query_case", "查询案例")

    if case is None:
        # 全空时返回中性查询
        case = unify_manual_case(
            "query_case", "查询案例",
            plot_ratio=NEUTRAL_VALUE, building_density=NEUTRAL_VALUE,
            green_ratio=NEUTRAL_VALUE, total_floor_area_m2=NEUTRAL_VALUE,
            height_m=NEUTRAL_VALUE, storeys=1, building_count=1,
            source="empty",
        )

    if manual_overrides:
        for k, v in manual_overrides.items():
            if k in case["attribute_value"]:
                case["attribute_value"][k] = _safe_float(v, NEUTRAL_VALUE)
        case["attribute_value_normalized"] = _normalize_attributes(
            case["attribute_value"]
        )

    return case
