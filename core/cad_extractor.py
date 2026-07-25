# core/cad_extractor.py
"""
CAD (DXF) 解析器 — Demo 精简版.

职责:
    - 解析 DXF 文件，提取图层列表 / 经济技术指标 / 建筑轮廓
    - 输出统一 CADExtractionResult，供 CaseUnifier 展平为 CBRkit attribute_value

设计要点（与生产版 16 步管道差异）:
    - 不做 DWG→DXF 转换（生产需 ODA File Converter）
    - 不做天正自定义实体分解（生产需 COM/SDK）
    - 不做 XREF 递归展开（生产场景才需要）
    - 仅做 ezdxf 安全加载 + 图层规范化 + 指标提取 + 轮廓计算
    - 适合 Demo 演示，<5MB DXF 文件秒级解析
"""

from __future__ import annotations

import hashlib
import logging
import math
import os
import re
from dataclasses import dataclass, field, asdict
from typing import Any, Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)

# ezdxf 是核心依赖
try:
    import ezdxf  # type: ignore
    from ezdxf.entities import DXFGraphic

    _HAS_EZDXF = True
except ImportError:  # pragma: no cover - 环境依赖
    ezdxf = None  # type: ignore[assignment]
    DXFGraphic = None  # type: ignore[assignment]
    _HAS_EZDXF = False
    logger.warning(
        "ezdxf not installed — CAD 解析将退化为 mock 模式。"
        "安装方法: pip install ezdxf"
    )

try:
    from shapely.geometry import Polygon, LineString, MultiPolygon
    from shapely.ops import unary_union
    _HAS_SHAPELY = True
except ImportError:
    Polygon = None  # type: ignore
    LineString = None  # type: ignore
    MultiPolygon = None  # type: ignore
    unary_union = None  # type: ignore
    _HAS_SHAPELY = False


# 中国设计院常用图层命名 → 标准图层（精简版，详见生产版 LAYER_MAPPING）
LAYER_MAPPING: Dict[str, str] = {
    # 建筑专业
    "A-WALL": "A-WALL", "WALL": "A-WALL", "墙体": "A-WALL", "墙": "A-WALL",
    "A-COLS": "A-COLS", "COLUMN": "A-COLS", "柱": "A-COLS",
    "A-DOOR": "A-DOOR", "DOOR": "A-DOOR", "门": "A-DOOR",
    "A-WIND": "A-WIND", "WINDOW": "A-WIND", "窗": "A-WIND",
    "A-AXIS": "A-AXIS", "AXIS": "A-AXIS", "轴线": "A-AXIS",
    "A-ROOF": "A-ROOF", "ROOF": "A-ROOF", "屋顶": "A-ROOF",
    # 红线
    "A-SITE-REDL": "SITE-REDLINE", "REDLINE": "SITE-REDLINE",
    "A-BUILD-REDL": "BUILD-REDLINE", "用地红线": "SITE-REDLINE",
    "A-ROAD-REDL": "ROAD-REDLINE", "道路红线": "ROAD-REDLINE",
    # 经济技术指标
    "A-TEXT-ECON": "A-ECON-TEXT", "经济技术指标": "A-ECON-TEXT",
}

# 经济技术指标正则模板（从 TEXT/MTEXT 抽取）
INDICATOR_PATTERNS: Dict[str, re.Pattern] = {
    "plot_ratio": re.compile(
        r"容积率[：:\s]*([0-9]+\.?[0-9]*)"
    ),
    "building_density": re.compile(
        r"建筑密度[：:\s]*([0-9]+\.?[0-9]*)\s*%?"
    ),
    "green_ratio": re.compile(
        r"绿地率[：:\s]*([0-9]+\.?[0-9]*)\s*%?"
    ),
    "total_floor_area": re.compile(
        r"总建筑面积[：:\s]*([0-9]+\.?[0-9]*)"
    ),
    "land_area": re.compile(
        r"用地面积[：:\s]*([0-9]+\.?[0-9]*)"
    ),
    "height": re.compile(
        r"建筑高度[：:\s]*([0-9]+\.?[0-9]*)\s*m?"
    ),
    "building_count": re.compile(
        r"建筑栋数[：:\s]*([0-9]+)"
    ),
}


@dataclass
class CADExtractionResult:
    """DXF 解析结果（Demo 精简版）"""

    source: str = "cad"
    file_hash: str = ""
    file_path: str = ""
    dxf_version: str = ""
    tarch_version: Optional[str] = None  # 天正版本（检测到自定义实体时填）
    # 规范化后的图层列表: {"A-WALL": {"entity_count": 240, "original_names": [...]}, ...}
    layers: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    # 经济技术指标（从 TEXT/MTEXT 抽取）
    indicators: Dict[str, Any] = field(default_factory=dict)
    # 建筑轮廓（Shapely Polygon 列表，序列化为 WKT）
    building_outlines_wkt: List[str] = field(default_factory=list)
    # 用地红线 WKT
    site_boundary_wkt: Optional[str] = None
    # 坐标系
    crs: Optional[str] = "guangzhou"  # 默认广州坐标系
    crs_confidence: float = 1.0  # 坐标系确定度 0.0-1.0
    # 数据完整度 0.0-1.0
    data_completeness: float = 0.0
    # 解析模式：real / mock
    parse_mode: str = "real"
    warnings: List[str] = field(default_factory=list)
    extraction_errors: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class CADExtractor:
    """DXF 文件解析器（Demo 精简版）.

    使用:
        >>> extractor = CADExtractor("/path/to/drawing.dxf")
        >>> result = extractor.extract()
        >>> payload = result.to_dict()
    """

    def __init__(self, file_path: str):
        if not os.path.isfile(file_path):
            raise FileNotFoundError(f"DXF file not found: {file_path}")
        self.file_path = file_path
        self.file_hash = self._compute_hash(file_path)

    def extract(self) -> CADExtractionResult:
        if not _HAS_EZDXF:
            return self._extract_mock()

        try:
            return self._extract_real()
        except Exception as e:
            logger.warning(f"DXF 解析失败，退化为 mock 模式: {e}")
            result = self._extract_mock()
            result.warnings.append(f"real_parse_failed: {e}")
            return result

    # ------------------------------------------------------------------
    # 真实解析
    # ------------------------------------------------------------------

    def _extract_real(self) -> CADExtractionResult:
        # ezdxf.recover 容错加载（损坏文件也能读）
        try:
            doc = ezdxf.recover.readfile(self.file_path)
        except Exception:
            doc = ezdxf.readfile(self.file_path)

        msp = doc.modelspace()
        result = CADExtractionResult(
            file_hash=self.file_hash,
            file_path=self.file_path,
            dxf_version=doc.dxfversion or "AC1009",
            parse_mode="real",
        )

        # 1. 检测天正版本（看是否有 TCH_ 实体）
        tarch_entities = []
        for entity in msp:
            try:
                dxftype = entity.dxftype()
            except Exception:
                continue
            if dxftype.startswith("TCH_"):
                tarch_entities.append(dxftype)
        if tarch_entities:
            counter = {}
            for t in tarch_entities:
                counter[t] = counter.get(t, 0) + 1
            result.tarch_version = "TArch (detected)"
            result.warnings.append(
                f"tarch_entities_found: {counter}（Demo 不分解，仅记录）"
            )

        # 2. 图层规范化与计数
        layer_counter: Dict[str, Dict[str, Any]] = {}
        for entity in msp:
            try:
                raw_layer = entity.dxf.layer
            except Exception:
                continue
            std_layer = self._normalize_layer(raw_layer)
            entry = layer_counter.setdefault(
                std_layer,
                {
                    "entity_count": 0,
                    "original_names": set(),
                    "entity_types": {},
                },
            )
            entry["entity_count"] += 1
            entry["original_names"].add(raw_layer)
            try:
                dxftype = entity.dxftype()
                entry["entity_types"][dxftype] = (
                    entry["entity_types"].get(dxftype, 0) + 1
                )
            except Exception:
                pass

        # set → list 便于 JSON 序列化
        for layer_data in layer_counter.values():
            layer_data["original_names"] = sorted(layer_data["original_names"])
        result.layers = layer_counter

        # 3. 经济技术指标抽取（从所有 TEXT/MTEXT）
        all_text = self._collect_all_text(msp)
        for key, pattern in INDICATOR_PATTERNS.items():
            for text in all_text:
                m = pattern.search(text)
                if m:
                    try:
                        val = float(m.group(1))
                        result.indicators[key] = val
                        break
                    except (ValueError, IndexError):
                        continue

        # 4. 建筑轮廓（从 A-ROOF / A-WALL 图层提取 POLYLINE/LWPOLYLINE）
        if _HAS_SHAPELY:
            result.building_outlines_wkt = self._extract_building_outlines(msp)
            result.site_boundary_wkt = self._extract_site_boundary(msp)

        # 5. 坐标系检测（基于轮廓坐标范围）
        points = self._collect_coordinate_points(result)
        if points:
            try:
                from .coordinate import detect_crs_from_coordinates
                crs_id, conf = detect_crs_from_coordinates(points)
                result.crs = crs_id
                result.crs_confidence = conf
            except Exception as e:
                logger.debug(f"坐标系检测跳过: {e}")

        # 6. 数据完整度
        result.data_completeness = self._compute_completeness(result)

        return result

    def _extract_mock(self) -> CADExtractionResult:
        """基于文件名的确定性 mock"""
        filename = os.path.basename(self.file_path)
        seed = int(self.file_hash[:8], 16) if self.file_hash else 0

        result = CADExtractionResult(
            source="cad",
            file_hash=self.file_hash,
            file_path=self.file_path,
            dxf_version="AC1024 (mock)",
            layers={
                "A-WALL": {
                    "entity_count": (seed % 200) + 50,
                    "original_names": ["WALL", "墙体"],
                    "entity_types": {"LWPOLYLINE": (seed % 100) + 30, "LINE": (seed % 100) + 20},
                },
                "A-DOOR": {
                    "entity_count": (seed % 50) + 10,
                    "original_names": ["DOOR", "门"],
                    "entity_types": {"INSERT": (seed % 30) + 5},
                },
                "A-WIND": {
                    "entity_count": (seed % 60) + 15,
                    "original_names": ["WINDOW", "窗"],
                    "entity_types": {"INSERT": (seed % 40) + 10},
                },
                "A-AXIS": {
                    "entity_count": (seed % 40) + 10,
                    "original_names": ["AXIS", "轴线"],
                    "entity_types": {"LINE": (seed % 30) + 5},
                },
                "A-ECON-TEXT": {
                    "entity_count": 25,
                    "original_names": ["经济技术指标"],
                    "entity_types": {"MTEXT": 15, "TEXT": 10},
                },
            },
            indicators={
                "plot_ratio": round(((seed % 50) / 10.0) + 1.0, 2),  # 1.0-6.0
                "building_density": round(((seed % 40) / 100.0) + 0.1, 4),
                "green_ratio": round(((seed % 35) / 100.0) + 0.1, 4),
                "total_floor_area": float((seed % 50000) + 5000),
                "land_area": float((seed % 20000) + 2000),
                "height": float((seed % 100) + 12),
                "building_count": (seed % 5) + 1,
            },
            building_outlines_wkt=[],
            site_boundary_wkt=None,
            data_completeness=0.75,
            parse_mode="mock",
        )
        result.warnings.append("ezdxf_not_installed: using mock data")
        return result

    # ------------------------------------------------------------------
    # 内部辅助
    # ------------------------------------------------------------------

    @staticmethod
    def _normalize_layer(raw: str) -> str:
        """三级匹配：精确 → 模糊 → 前缀"""
        if raw in LAYER_MAPPING:
            return LAYER_MAPPING[raw]
        # 大小写不敏感
        lower_map = {k.lower(): v for k, v in LAYER_MAPPING.items()}
        if raw.lower() in lower_map:
            return lower_map[raw.lower()]
        # 前缀匹配（A- 建筑、S- 结构等）
        if raw.startswith(("A-", "WALL", "墙")):
            return "A-UNKNOWN"
        if raw.startswith(("S-",)):
            return "S-UNKNOWN"
        if raw.startswith(("P-",)):
            return "P-UNKNOWN"
        if raw.startswith(("E-",)):
            return "E-UNKNOWN"
        if raw.startswith(("M-",)):
            return "M-UNKNOWN"
        return f"OTHER-{raw[:20]}"

    @staticmethod
    def _collect_all_text(msp) -> List[str]:
        """收集所有 TEXT/MTEXT 内容用于正则指标抽取"""
        texts: List[str] = []
        try:
            for entity in msp.query("TEXT MTEXT"):
                try:
                    txt = entity.dxf.text if entity.dxftype() == "TEXT" else entity.text
                    if txt:
                        texts.append(txt)
                except Exception:
                    continue
        except Exception:
            pass
        return texts

    @staticmethod
    def _extract_building_outlines(msp) -> List[str]:
        """从 A-ROOF / A-WALL 图层提取闭合 LWPOLYLINE → Shapely Polygon"""
        if not _HAS_SHAPELY:
            return []
        outlines: List[str] = []
        try:
            for entity in msp.query("LWPOLYLINE"):
                try:
                    layer = entity.dxf.layer
                    if not any(
                        key in layer.upper()
                        for key in ("ROOF", "WALL", "BUILD")
                    ):
                        continue
                    points = list(entity.get_points())
                    if len(points) < 3:
                        continue
                    # (x, y, _, _, _) → (x, y)
                    pts_xy = [(p[0], p[1]) for p in points]
                    if not entity.closed:
                        pts_xy.append(pts_xy[0])
                    poly = Polygon(pts_xy)
                    if not poly.is_valid:
                        poly = poly.buffer(0)
                    if poly.area > 1.0:  # 过滤噪声
                        outlines.append(poly.wkt)
                except Exception:
                    continue
        except Exception as e:
            logger.debug(f"building_outlines extract failed: {e}")
        return outlines[:50]  # 限制数量

    @staticmethod
    def _extract_site_boundary(msp) -> Optional[str]:
        """从 SITE-REDLINE / 用地红线 提取多边形"""
        if not _HAS_SHAPELY:
            return None
        try:
            for entity in msp.query("LWPOLYLINE POLYLINE"):
                try:
                    layer = entity.dxf.layer
                    if not any(
                        key in layer.upper()
                        for key in ("REDLINE", "SITE", "用地")
                    ):
                        continue
                    points = list(entity.get_points()) if entity.dxftype() == "LWPOLYLINE" else [
                        (v.dxf.location.x, v.dxf.location.y) for v in entity.vertices
                    ]
                    if len(points) < 3:
                        continue
                    pts_xy = [(p[0], p[1]) for p in points]
                    if not entity.closed:
                        pts_xy.append(pts_xy[0])
                    poly = Polygon(pts_xy)
                    if not poly.is_valid:
                        poly = poly.buffer(0)
                    if poly.area > 10.0:
                        return poly.wkt
                except Exception:
                    continue
        except Exception as e:
            logger.debug(f"site_boundary extract failed: {e}")
        return None

    @staticmethod
    def _collect_coordinate_points(result: CADExtractionResult) -> List[Tuple[float, float]]:
        """从提取结果中收集坐标点用于坐标系检测"""
        points: List[Tuple[float, float]] = []
        # 从建筑轮廓 WKT 解析
        for wkt in result.building_outlines_wkt:
            try:
                wkt = wkt.strip()
                if wkt.startswith("POLYGON"):
                    coords_str = wkt[wkt.index("((") + 2 : wkt.rindex("))")]
                    for pair in coords_str.split(","):
                        parts = pair.strip().split()
                        if len(parts) >= 2:
                            points.append((float(parts[0]), float(parts[1])))
            except Exception:
                continue
        # 从用地红线 WKT 解析
        if result.site_boundary_wkt:
            try:
                wkt = result.site_boundary_wkt.strip()
                if wkt.startswith("POLYGON"):
                    coords_str = wkt[wkt.index("((") + 2 : wkt.rindex("))")]
                    for pair in coords_str.split(","):
                        parts = pair.strip().split()
                        if len(parts) >= 2:
                            points.append((float(parts[0]), float(parts[1])))
            except Exception:
                pass
        return points

    @staticmethod
    def _compute_completeness(result: CADExtractionResult) -> float:
        """数据完整度 0.0-1.0（与生产版公式对齐）"""
        score = 0.0
        if result.indicators.get("plot_ratio"):
            score += 0.20
        if result.indicators.get("building_density"):
            score += 0.15
        if result.indicators.get("green_ratio"):
            score += 0.10
        if result.indicators.get("total_floor_area"):
            score += 0.15
        if result.indicators.get("height"):
            score += 0.10
        if result.indicators.get("land_area"):
            score += 0.10
        if result.building_outlines_wkt:
            score += 0.10
        if result.site_boundary_wkt:
            score += 0.10
        return round(min(1.0, score), 2)

    @staticmethod
    def _compute_hash(file_path: str) -> str:
        h = hashlib.sha256()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                h.update(chunk)
        return h.hexdigest()


# ---------------------------------------------------------------------------
# 工具函数
# ---------------------------------------------------------------------------

def is_dxf_file(path: str) -> bool:
    """基于扩展名的轻量检测"""
    return path.lower().endswith((".dxf", ".dwg"))


def is_dwg_file(path: str) -> bool:
    return path.lower().endswith(".dwg")


def has_ezdxf() -> bool:
    """运行时检测，供前端/API 显示当前 CAD 解析能力"""
    return _HAS_EZDXF
