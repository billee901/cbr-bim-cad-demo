# core/coordinate.py
"""
坐标系统核心模块 — CRS 定义与 pyproj 坐标转换.

设计要点:
    - 广州2000坐标系（CGCS2000 / 3° GK CM 114°E, EPSG:4547）为默认坐标系
    - 西安80坐标系用自定义 PROJ 字符串（标准 x_0=500000, CM=114°E），保证投影参数与广州坐标系对齐
    - Transformer 实例按 (src, dst) 对缓存，转换路经复用
    - 支持单点、批量点、多边形、WKT 坐标转换
    - 支持坐标系统自动检测（基于坐标数值范围）
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional, Tuple, Union

import numpy as np
from pyproj import CRS, Transformer

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# 预定义坐标系
# ---------------------------------------------------------------------------

#: 广州坐标系（默认）：CGCS2000 / 3-degree Gauss-Kruger CM 114°E
CRS_GUANGZHOU = CRS.from_epsg(4547)

#: 西安80坐标系（自定义，标准 x_0=500000, CM=114°E — 与广州坐标系对齐）
CRS_XIAN80 = CRS.from_proj4(
    "+proj=tmerc +lat_0=0 +lon_0=114 +k=1 +x_0=500000 +y_0=0 "
    "+ellps=IAU76 +units=m +no_defs"
)

#: 国家2000坐标系（地理坐标）
CRS_CGCS2000 = CRS.from_epsg(4490)

#: WGS84 坐标系（地理坐标）
CRS_WGS84 = CRS.from_epsg(4326)


#: 坐标系注册表（ID → 描述信息）
CRS_REGISTRY: Dict[str, Dict[str, Any]] = {
    "guangzhou": {
        "id": "guangzhou",
        "name": "广州2000坐标系",
        "description": "基于CGCS2000的广州地方坐标系（3°带，中央子午线114°E）",
        "crs": CRS_GUANGZHOU,
        "epsg": 4547,
        "is_default": True,
        "type": "projected",
        "ellipsoid": "CGCS2000 (GRS80)",
        "unit": "meter",
    },
    "xian80": {
        "id": "xian80",
        "name": "西安80坐标系",
        "description": "西安1980坐标系（3°带，中央子午线114°E，标准x₀=500000）",
        "crs": CRS_XIAN80,
        "epsg": None,  # 自定义 PROJ 字符串
        "is_default": False,
        "type": "projected",
        "ellipsoid": "IAG 1975 (IAU76)",
        "unit": "meter",
    },
    "cgcs2000": {
        "id": "cgcs2000",
        "name": "国家2000坐标系（地理）",
        "description": "CGCS2000 国家大地坐标系（经纬度）",
        "crs": CRS_CGCS2000,
        "epsg": 4490,
        "is_default": False,
        "type": "geographic",
        "ellipsoid": "CGCS2000 (GRS80)",
        "unit": "degree",
    },
    "wgs84": {
        "id": "wgs84",
        "name": "WGS84坐标系（地理）",
        "description": "世界大地坐标系 WGS84（经纬度）",
        "crs": CRS_WGS84,
        "epsg": 4326,
        "is_default": False,
        "type": "geographic",
        "ellipsoid": "WGS84",
        "unit": "degree",
    },
}


def get_crs(crs_id: str) -> CRS:
    """按 ID 获取 CRS 对象，找不到时抛出 KeyError"""
    if crs_id not in CRS_REGISTRY:
        raise KeyError(f"不支持的坐标系: {crs_id}，可选: {list(CRS_REGISTRY.keys())}")
    return CRS_REGISTRY[crs_id]["crs"]


def get_default_crs_id() -> str:
    """获取默认坐标系 ID（广州坐标系）"""
    for cid, info in CRS_REGISTRY.items():
        if info.get("is_default"):
            return cid
    return "guangzhou"


# 验证默认坐标系
assert CRS_GUANGZHOU.is_projected
assert get_default_crs_id() == "guangzhou"


# ---------------------------------------------------------------------------
# 坐标转换器（带缓存）
# ---------------------------------------------------------------------------

class CoordinateTransformer:
    """坐标转换工具类.

    所有 Transformer 实例按 (src_id, dst_id) 对缓存，避免重复构造.
    支持单点、批量点、多边形、WKT 坐标转换.
    """

    def __init__(self):
        self._transformers: Dict[Tuple[str, str], Transformer] = {}
        # 用于批量坐标转换的 numpy 优化
        self._use_numpy = True

    def _get_transformer(self, src_id: str, dst_id: str) -> Transformer:
        key = (src_id, dst_id)
        if key not in self._transformers:
            src_crs = get_crs(src_id)
            dst_crs = get_crs(dst_id)
            # always_xy=True 保证输入输出都是 (x, y) / (lon, lat) 顺序
            self._transformers[key] = Transformer.from_crs(
                src_crs, dst_crs, always_xy=True
            )
        return self._transformers[key]

    # -- 单点 --

    def transform_point(
        self, x: float, y: float,
        src_id: str = "guangzhou",
        dst_id: str = "xian80",
    ) -> Tuple[float, float]:
        """转换单个点坐标."""
        transformer = self._get_transformer(src_id, dst_id)
        return transformer.transform(x, y)

    # -- 批量点 --

    def transform_points(
        self,
        points: List[Tuple[float, float]],
        src_id: str = "guangzhou",
        dst_id: str = "xian80",
    ) -> List[Tuple[float, float]]:
        """批量转换点坐标."""
        if not points:
            return []
        transformer = self._get_transformer(src_id, dst_id)
        if self._use_numpy and len(points) > 10:
            arr = np.array(points)
            xs, ys = transformer.transform(arr[:, 0], arr[:, 1])
            return list(zip(xs.tolist(), ys.tolist()))
        return [transformer.transform(x, y) for x, y in points]

    # -- 单个多边形（闭合环） --

    def transform_polygon(
        self,
        polygon: List[Tuple[float, float]],
        src_id: str = "guangzhou",
        dst_id: str = "xian80",
    ) -> List[Tuple[float, float]]:
        """转换多边形坐标."""
        return self.transform_points(polygon, src_id, dst_id)

    # -- 建筑列表转换（n 个多边形） --

    def transform_building_outlines(
        self,
        outlines_wkt: List[str],
        src_id: str = "guangzhou",
        dst_id: str = "xian80",
    ) -> List[str]:
        """转换建筑轮廓 WKT 列表到目标坐标系."""
        if not outlines_wkt:
            return []
        transformed = []
        for wkt in outlines_wkt:
            try:
                new_wkt = self._transform_wkt_polygon(wkt, src_id, dst_id)
                transformed.append(new_wkt)
            except Exception as e:
                logger.warning(f"WKT 坐标转换失败: {e}")
                transformed.append(wkt)  # 失败时保留原始 WKT
        return transformed

    @staticmethod
    def _parse_wkt_polygon(wkt: str) -> List[Tuple[float, float]]:
        """从 POLYGON WKT 解析坐标点列表."""
        # 简单的 WKT 解析，支持 POLYGON((...)) 格式
        wkt = wkt.strip()
        if not wkt.startswith("POLYGON"):
            raise ValueError(f"不支持的 WKT 类型: {wkt[:30]}")
        # 提取括号内的坐标
        coords_str = wkt[wkt.index("((") + 2 : wkt.rindex("))")]
        points = []
        for pair in coords_str.split(","):
            parts = pair.strip().split()
            if len(parts) >= 2:
                points.append((float(parts[0]), float(parts[1])))
        return points

    @staticmethod
    def _make_wkt_polygon(points: List[Tuple[float, float]]) -> str:
        """从坐标点列表构建 POLYGON WKT."""
        coords = ", ".join(f"{x:.3f} {y:.3f}" for x, y in points)
        return f"POLYGON(({coords}))"

    def _transform_wkt_polygon(
        self, wkt: str, src_id: str, dst_id: str
    ) -> str:
        """转换单个 WKT 多边形到目标坐标系."""
        points = self._parse_wkt_polygon(wkt)
        transformed = self.transform_points(points, src_id, dst_id)
        return self._make_wkt_polygon(transformed)

    # -- 综合案例坐标转换 --

    def transform_case_coordinates(
        self,
        case: Dict[str, Any],
        dst_id: str = "xian80",
    ) -> Dict[str, Any]:
        """转换案例中所有坐标数据到目标坐标系.

        转换以下内容:
            - cad_indicators.building_outlines_wkt
            - cad_indicators.site_boundary_wkt
            - dwg_parsed 中的坐标（如果有）
        """
        src_id = self._determine_case_crs(case)
        if src_id == dst_id:
            return case  # 无需转换

        result = dict(case)  # 浅拷贝

        # 转换 CAD 指示器中的 WKT
        cad = result.get("cad_indicators")
        if cad and isinstance(cad, dict):
            cad = dict(cad)
            # 建筑轮廓
            outlines = cad.get("building_outlines_wkt")
            if outlines:
                cad["building_outlines_wkt"] = self.transform_building_outlines(
                    outlines, src_id, dst_id
                )
                cad[f"_crs_{dst_id}"] = True
            # 用地红线
            boundary = cad.get("site_boundary")
            if boundary and isinstance(boundary, str):
                try:
                    points = self._parse_wkt_polygon(boundary)
                    transformed = self.transform_points(points, src_id, dst_id)
                    cad["site_boundary"] = self._make_wkt_polygon(transformed)
                except Exception as e:
                    logger.warning(f"用地红线 WKT 转换失败: {e}")
            result["cad_indicators"] = cad

        # 标记当前坐标系
        result["_crs"] = dst_id

        return result

    @staticmethod
    def _determine_case_crs(case: Dict[str, Any]) -> str:
        """判断案例当前使用的坐标系."""
        return case.get("_crs", get_default_crs_id())


# ---------------------------------------------------------------------------
# 坐标系统检测
# ---------------------------------------------------------------------------

# 坐标范围 → 坐标系映射（用于自动检测）
_CRS_RANGE_MAP: List[Tuple[str, Tuple[float, float, float, float], float]] = [
    # (crs_id, (x_min, x_max, y_min, y_max), 置信度)
    ("guangzhou", (250000, 500000, 2400000, 2700000), 0.7),
    ("xian80",    (250000, 500000, 2400000, 2700000), 0.6),
    ("guangzhou", (100000, 800000, 2420000, 2600000), 0.5),
    ("xian80",    (100000, 800000, 3400000, 3800000), 0.5),
]


def detect_crs_from_coordinates(
    points: List[Tuple[float, float]],
) -> Tuple[str, float]:
    """根据坐标数值范围检测可能的坐标系.

    Returns:
        (crs_id, confidence) — 置信度 0.0-1.0
    """
    if not points:
        return (get_default_crs_id(), 0.0)

    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    x_min, x_max = min(xs), max(xs)
    y_min, y_max = min(ys), max(ys)

    best_id = get_default_crs_id()
    best_conf = 0.0

    for crs_id, (rx_min, rx_max, ry_min, ry_max), conf in _CRS_RANGE_MAP:
        if rx_min <= x_min <= rx_max and ry_min <= y_min <= ry_max:
            if conf > best_conf:
                best_conf = conf
                best_id = crs_id

    return (best_id, best_conf)


# ---------------------------------------------------------------------------
# 便利函数
# ---------------------------------------------------------------------------

def list_supported_crs() -> List[Dict[str, Any]]:
    """列出所有支持的坐标系（不含 CRS 对象，适合 JSON 序列化）."""
    return [
        {
            "id": info["id"],
            "name": info["name"],
            "description": info["description"],
            "epsg": info["epsg"],
            "is_default": info["is_default"],
            "type": info["type"],
            "ellipsoid": info["ellipsoid"],
            "unit": info["unit"],
        }
        for info in CRS_REGISTRY.values()
    ]


# ---------------------------------------------------------------------------
# 单例
# ---------------------------------------------------------------------------

_default_transformer = CoordinateTransformer()


def get_default_transformer() -> CoordinateTransformer:
    """获取默认转换器单例."""
    return _default_transformer
