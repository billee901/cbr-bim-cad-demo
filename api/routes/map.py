# api/routes/map.py
"""地图可视化路由 — 将案例坐标数据发布为 GeoJSON / 聚合统计."""

from __future__ import annotations

import json
import logging
import math
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

from fastapi import APIRouter, HTTPException, Query

from ..schemas import StatusResponse

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/map", tags=["map"])

# 项目根路径
_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
_COORDS_FILE = _PROJECT_ROOT / "data" / "case_coords.json"
_CASES_FILE = _PROJECT_ROOT / "data" / "cases.json"

# 坐标变换器（lazy import）
_coord_transformer = None
_calibrator = None

# CAD 离群顶点过滤阈值：距稳健中心超过该距离（米）的顶点视为杂点丢弃
_OUTLIER_MAX_DIST_M = 50000.0

# 广州市各行政区中心点（GCJ-02 / 火星坐标系，匹配高德中文底图）。
# 因案例缺少 CAD 坐标校准参数，无法精确还原楼栋真实坐标，故按「所属行政区」
# 落到行政区中心做粗略落点。坐标为 GCJ-02，可直接用于高德底图。
_DISTRICT_CENTERS_GCJ02 = {
    "越秀": (113.2655, 23.1291),
    "海珠": (113.3223, 23.0833),
    "荔湾": (113.2447, 23.1267),
    "天河": (113.3307, 23.1372),
    "白云": (113.2734, 23.1631),
    "黄埔": (113.4534, 23.1056),
    "番禺": (113.3845, 22.9371),
    "花都": (113.2206, 23.4048),
    "南沙": (113.5257, 22.8003),
    "从化": (113.5927, 23.5458),
    "增城": (113.8103, 23.2757),
    "市局": (113.2655, 23.1291),    # 市局 -> 越秀（市政府所在地）
    "空港委": (113.2980, 23.3920),  # 白云空港经济区
}
# 无行政区信息时的回退中心点（广州市中心）
_DEFAULT_CENTER_GCJ02 = (113.2644, 23.1291)


def _get_transformer():
    global _coord_transformer
    if _coord_transformer is None:
        from core.coordinate import CoordinateTransformer
        _coord_transformer = CoordinateTransformer()
    return _coord_transformer


def _get_calibrator():
    global _calibrator
    if _calibrator is None:
        from core.calibration import GZCoordinateCalibrator
        _calibrator = GZCoordinateCalibrator()
    return _calibrator


def _load_case_coords() -> Dict[str, Any]:
    """加载 case_coords.json"""
    if not _COORDS_FILE.exists():
        return {"cases": {}}
    with open(_COORDS_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def _load_cases_lookup() -> Dict[str, dict]:
    """加载 case metadata 查找表"""
    if not _CASES_FILE.exists():
        return {}
    with open(_CASES_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    return {c["case_id"]: c for c in data.get("cases", [])}


def _clean_polygon(points: List[Tuple[float, float]]) -> List[Tuple[float, float]]:
    """丢弃离群顶点（CAD 文本/块原点等杂点，如 x≈35、y≈282636）。

    以坐标中位数作稳健中心，距其超过阈值者视为杂点移除；若过滤后不足 3 点则原样返回。
    """
    if len(points) < 4:
        return points
    xs = sorted(p[0] for p in points)
    ys = sorted(p[1] for p in points)
    n = len(xs)
    mid = n // 2
    cx = xs[mid] if n % 2 else (xs[mid - 1] + xs[mid]) / 2
    cy = ys[mid] if n % 2 else (ys[mid - 1] + ys[mid]) / 2
    cleaned = [p for p in points if math.hypot(p[0] - cx, p[1] - cy) <= _OUTLIER_MAX_DIST_M]
    return cleaned if len(cleaned) >= 3 else points


def _transform_coords_to_wgs84(
    points: List[Tuple[float, float]],
) -> List[Tuple[float, float]]:
    """将（老）广州坐标系坐标转换为 WGS84 经纬度。

    已较准时走四参数相似变换（老广州 -> 广州2000 -> WGS84）；
    未较准则回退到原 EPSG:4547 直接转换（即旧行为）。
    """
    cal = _get_calibrator()
    if cal.is_calibrated:
        try:
            return cal.transform_points(points)
        except Exception as e:
            logger.warning(f"较准转换失败，回退: {e}")
    try:
        transformer = _get_transformer()
        return transformer.transform_points(points, "guangzhou", "wgs84")
    except Exception as e:
        logger.warning(f"坐标转换失败: {e}")
        return points


@router.get("/cases", response_model=StatusResponse)
async def get_map_cases(
    limit: int = Query(200, ge=1, le=500),
    offset: int = Query(0, ge=0),
    has_coords_only: bool = Query(True),
):
    """获取地图可视化所需的案例坐标数据（GeoJSON FeatureCollection）.

    由于案例 CAD 坐标缺少可用的校准参数（真实坐标无法精确还原到正确位置），
    本接口改为按案例「所属行政区」落到广州市行政区中心点（GCJ-02，匹配高德
    中文底图），使全部案例都能在地图上正确落点。
    """
    cases_lookup = _load_cases_lookup()
    features: List[dict] = []
    unmapped = 0

    for cid, c in cases_lookup.items():
        meta = c.get("meta", {})
        attr = c.get("attribute_value", {})
        district = meta.get("所属行政区", "")
        center = _DISTRICT_CENTERS_GCJ02.get(district)
        if center is None:
            center = _DEFAULT_CENTER_GCJ02
            unmapped += 1
        lon, lat = center
        features.append({
            "type": "Feature",
            "properties": {
                "case_id": cid,
                "approval_id": meta.get("电子报批号", ""),
                "case_name": c.get("case_name", cid),
                "source": c.get("source", "cad"),
                "plot_ratio": attr.get("plot_ratio"),
                "building_density": attr.get("building_density"),
                "green_ratio": attr.get("green_ratio"),
                "total_floor_area_m2": attr.get("total_floor_area_m2"),
                "height_m": attr.get("height_m"),
                "building_count": attr.get("building_count"),
                "coord_source": "district_center",
                "行政区": district or "（缺省）",
                "建设单位": meta.get("建设单位", ""),
                "受理时间": meta.get("受理时间", ""),
            },
            "geometry": {
                "type": "Point",
                "coordinates": [lon, lat],
            },
        })

    total = len(features)
    page = features[offset: offset + limit]
    return StatusResponse(
        status="ok",
        data={
            "type": "FeatureCollection",
            "features": page,
            "total_count": total,
            "returned_count": len(page),
            "district_point_count": total - unmapped,
            "unmapped_district_count": unmapped,
            "crs": "GCJ-02 (高德地图)",
            "note": "按所属行政区中心点粗略落点（案例 CAD 坐标缺少校准参数，无法精确还原）。",
        },
    )


@router.get("/cases/{case_id}", response_model=StatusResponse)
async def get_map_case_detail(case_id: str):
    """获取单个案例的详细地图数据（含所有多边形轮廓，已转 WGS84）"""
    coords_data = _load_case_coords()
    all_cases = coords_data.get("cases", {})

    # case_id → approval_id
    approval_id = case_id.replace("case_cad_", "")
    case_data = all_cases.get(approval_id)
    if not case_data or "error" in case_data:
        raise HTTPException(status_code=404, detail=f"未找到 {case_id} 的坐标数据")

    cases_lookup = _load_cases_lookup()
    case_meta = cases_lookup.get(case_id, {})

    # 转换所有多边形
    polygons_wgs84 = []
    for poly in case_data.get("polygons", []):
        pts_xy = [(p[0], p[1]) for p in poly["points"]]
        transformed = _transform_coords_to_wgs84(pts_xy)
        if transformed:
            ring = [[t[0], t[1]] for t in transformed]
            if ring[0] != ring[-1]:
                ring.append(ring[0])
            polygons_wgs84.append({
                "area": poly["area"],
                "count": poly["count"],
                "points_wgs84": ring,
            })

    centroid = case_data.get("centroid")
    centroid_wgs84 = None
    if centroid:
        transformed = _transform_coords_to_wgs84([(centroid[0], centroid[1])])
        if transformed:
            centroid_wgs84 = {"lon": transformed[0][0], "lat": transformed[0][1]}

    return StatusResponse(
        status="ok",
        data={
            "case_id": case_id,
            "case_name": case_meta.get("case_name", approval_id),
            "approval_id": approval_id,
            "attribute_value": case_meta.get("attribute_value", {}),
            "meta": case_meta.get("meta", {}),
            "centroid_guangzhou": centroid,
            "centroid_wgs84": centroid_wgs84,
            "bbox_guangzhou": case_data.get("bbox"),
            "polygons_wgs84": polygons_wgs84,
            "total_polygons": len(polygons_wgs84),
        },
    )


@router.get("/statistics", response_model=StatusResponse)
async def get_map_statistics():
    """地图数据统计摘要"""
    coords_data = _load_case_coords()
    all_cases = coords_data.get("cases", {})
    cases_lookup = _load_cases_lookup()

    total = 0
    with_coords = 0
    total_polygons = 0
    bbox_summary = {"xmin": float("inf"), "xmax": float("-inf"),
                    "ymin": float("inf"), "ymax": float("-inf")}

    for approval_id, case_data in all_cases.items():
        if "error" in case_data:
            continue
        total += 1
        polygons = case_data.get("polygons", [])
        if polygons:
            with_coords += 1
            total_polygons += len(polygons)
            b = case_data.get("bbox", {})
            if b.get("xmin") is not None:
                bbox_summary["xmin"] = min(bbox_summary["xmin"], b["xmin"])
                bbox_summary["xmax"] = max(bbox_summary["xmax"], b["xmax"])
                bbox_summary["ymin"] = min(bbox_summary["ymin"], b["ymin"])
                bbox_summary["ymax"] = max(bbox_summary["ymax"], b["ymax"])

    # 转换 bbox 中心到 WGS84
    center_wgs84 = None
    if bbox_summary["xmin"] != float("inf"):
        cx = (bbox_summary["xmin"] + bbox_summary["xmax"]) / 2
        cy = (bbox_summary["ymin"] + bbox_summary["ymax"]) / 2
        try:
            transformed = _get_transformer().transform_points(
                [(cx, cy)], "guangzhou", "wgs84"
            )
            if transformed:
                center_wgs84 = {"lon": transformed[0][0], "lat": transformed[0][1]}
        except Exception:
            pass

    district_counts = {}
    for case_id, case_meta in cases_lookup.items():
        district = case_meta.get("meta", {}).get("所属行政区", "未知")
        district_counts[district] = district_counts.get(district, 0) + 1

    return StatusResponse(
        status="ok",
        data={
            "total_cases": total,
            "cases_with_coords": with_coords,
            "cases_without_coords": total - with_coords,
            "total_polygons": total_polygons,
            "bbox_guangzhou": bbox_summary if bbox_summary["xmin"] != float("inf") else None,
            "center_wgs84": center_wgs84,
            "district_distribution": district_counts,
        },
    )
