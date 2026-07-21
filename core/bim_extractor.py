# core/bim_extractor.py
"""
BIM (IFC) 解析器 — Demo 精简版.

职责:
    - 解析 IFC 文件，提取构件类型计数 / 楼层 / 材质 / 几何指标
    - 输出统一 BIMExtractionResult，供 CaseUnifier 展平为 CBRkit attribute_value

设计要点（与生产版差异）:
    - 不依赖 IfcOpenShell 几何渲染（避免 settings 复杂度）
    - 缺失 ifcopenshell 时退化为 mock 模式（用文件名生成确定性指标）
    - 不做 Pset 完整读取（仅取常用属性）
    - 适合 Demo 演示，<5MB IFC 文件秒级解析
"""

from __future__ import annotations

import hashlib
import logging
import os
from collections import Counter
from dataclasses import dataclass, field, asdict
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

# ifcopenshell 是可选依赖 — 缺失时退化为 mock 模式
try:
    import ifcopenshell  # type: ignore

    _HAS_IFCOSHELL = True
except ImportError:  # pragma: no cover - 环境依赖
    ifcopenshell = None  # type: ignore[assignment]
    _HAS_IFCOSHELL = False
    logger.warning(
        "ifcopenshell not installed — BIM 解析将退化为 mock 模式。"
        "安装方法: pip install ifcopenshell"
    )


# IFC 类型 → CBR 类别映射（与生产保持一致）
TYPE_MAPPING: Dict[str, str] = {
    "IfcWall": "wall",
    "IfcWallStandardCase": "wall",
    "IfcColumn": "column",
    "IfcBeam": "beam",
    "IfcSlab": "slab",
    "IfcRoof": "roof",
    "IfcWindow": "window",
    "IfcDoor": "door",
    "IfcStair": "stair",
    "IfcSpace": "room",
    "IfcFooting": "foundation",
    "IfcCurtainWall": "curtain_wall",
    "IfcRailing": "railing",
    "IfcMember": "structural_member",
}


@dataclass
class BIMExtractionResult:
    """IFC 解析结果（Demo 精简版）"""

    source: str = "bim"  # 固定标识
    project_name: str = ""
    ifc_schema: str = ""
    authoring_tool: Optional[str] = None
    file_hash: str = ""
    file_path: str = ""
    building_count: int = 0
    storey_count: int = 0
    space_count: int = 0
    # IFC 类型计数: {"IfcWall": 120, "IfcSlab": 45, ...}
    element_type_counts: Dict[str, int] = field(default_factory=dict)
    # 材质分布: {"C30混凝土": {"volume_m3": 2400, "elements": 120}, ...}
    material_breakdown: Dict[str, Dict[str, Any]] = field(default_factory=dict)
    # 楼层高度: {"F1": 4.5, "F2": 3.6, ...}
    storey_heights: Dict[str, float] = field(default_factory=dict)
    # 经济技术指标（自动映射）
    declared_params: Dict[str, Any] = field(default_factory=dict)
    # 解析模式：real / mock
    parse_mode: str = "real"
    warnings: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class IFCExtractor:
    """IFC 文件解析器（Demo 精简版）.

    使用:
        >>> extractor = IFCExtractor("/path/to/model.ifc")
        >>> result = extractor.extract()
        >>> payload = result.to_dict()
    """

    AUTHORING_TOOL_KEYS = (
        "Revit", "ArchiCAD", "Allplan", "Vectorworks",
        "Bentley", "Tekla", "FreeCAD", "BlenderBIM", "Bonsai",
    )

    def __init__(self, file_path: str):
        if not os.path.isfile(file_path):
            raise FileNotFoundError(f"IFC file not found: {file_path}")
        self.file_path = file_path
        self.file_hash = self._compute_hash(file_path)

    def extract(self) -> BIMExtractionResult:
        """主解析入口。ifcopenshell 缺失时退化为 mock 模式。"""
        if not _HAS_IFCOSHELL:
            return self._extract_mock()

        try:
            return self._extract_real()
        except Exception as e:
            logger.warning(f"IFC 解析失败，退化为 mock 模式: {e}")
            result = self._extract_mock()
            result.warnings.append(f"real_parse_failed: {e}")
            return result

    # ------------------------------------------------------------------
    # 真实解析
    # ------------------------------------------------------------------

    def _extract_real(self) -> BIMExtractionResult:
        model = ifcopenshell.open(self.file_path)
        result = BIMExtractionResult(
            file_hash=self.file_hash,
            file_path=self.file_path,
            parse_mode="real",
        )

        # Schema 与创作工具
        result.ifc_schema = getattr(model, "schema", "IFC2X3") or "IFC2X3"
        result.authoring_tool = self._detect_authoring_tool(model)

        # 项目元信息
        try:
            projects = model.by_type("IfcProject")
            if projects:
                p = projects[0]
                result.project_name = p.Name or os.path.basename(self.file_path)
        except Exception as e:
            result.warnings.append(f"project_meta_missing: {e}")
            result.project_name = os.path.basename(self.file_path)

        # 建筑与楼层
        result.building_count = len(model.by_type("IfcBuilding"))
        storeys = model.by_type("IfcBuildingStorey")
        storeys_sorted = sorted(
            storeys, key=lambda s: getattr(s, "Elevation", 0) or 0
        )
        result.storey_count = len(storeys_sorted)
        result.space_count = len(model.by_type("IfcSpace"))

        # 楼层高度
        for s in storeys_sorted:
            name = s.Name or f"Storey_{getattr(s, 'Elevation', 0)}"
            elevation = getattr(s, "Elevation", 0) or 0
            result.storey_heights[name] = float(elevation)

        # 构件类型计数（核心）
        type_counter: Counter = Counter()
        material_map: Dict[str, Dict[str, Any]] = {}

        for ifc_type in TYPE_MAPPING:
            try:
                elems = model.by_type(ifc_type)
            except Exception:
                continue
            if not elems:
                continue
            type_counter[ifc_type] = len(elems)

            # 材质收集
            for elem in elems:
                mat_name = self._read_material(elem)
                if not mat_name:
                    continue
                entry = material_map.setdefault(
                    mat_name,
                    {"elements": 0, "volume_m3": 0.0, "area_m2": 0.0},
                )
                entry["elements"] += 1
                # 尝试读取 Volume/Area 属性
                vol = self._read_property(elem, "Volume")
                area = self._read_property(elem, "Area")
                if vol:
                    entry["volume_m3"] += float(vol)
                if area:
                    entry["area_m2"] += float(area)

        result.element_type_counts = dict(type_counter)
        result.material_breakdown = material_map

        # 经济技术指标映射
        result.declared_params = self._map_to_declared_params(result)

        return result

    # ------------------------------------------------------------------
    # Mock 模式（无 ifcopenshell 时使用）
    # ------------------------------------------------------------------

    def _extract_mock(self) -> BIMExtractionResult:
        """基于文件名的确定性 mock — 同一文件总是产生相同结果。"""
        filename = os.path.basename(self.file_path)
        # 用文件哈希做种子，保证确定性
        seed = int(self.file_hash[:8], 16) if self.file_hash else 0

        result = BIMExtractionResult(
            source="bim",
            project_name=filename,
            ifc_schema="IFC4 (mock)",
            authoring_tool="MockGenerator",
            file_hash=self.file_hash,
            file_path=self.file_path,
            building_count=1,
            storey_count=max(1, (seed % 6) + 3),  # 3-8 层
            space_count=(seed % 30) + 10,
            element_type_counts={
                "IfcWall": (seed % 200) + 50,
                "IfcSlab": (seed % 80) + 20,
                "IfcColumn": (seed % 100) + 30,
                "IfcDoor": (seed % 50) + 10,
                "IfcWindow": (seed % 60) + 15,
                "IfcSpace": (seed % 30) + 10,
            },
            material_breakdown={
                "C30混凝土": {
                    "elements": (seed % 200) + 50,
                    "volume_m3": float((seed % 2000) + 500),
                },
                "Q345钢": {
                    "elements": (seed % 50) + 10,
                    "volume_m3": float((seed % 300) + 50),
                },
            },
            storey_heights={
                f"F{i}": 3.6 for i in range(1, max(1, (seed % 6) + 3) + 1)
            },
            parse_mode="mock",
        )
        result.warnings.append("ifcopenshell_not_installed: using mock data")
        result.declared_params = self._map_to_declared_params(result)
        return result

    # ------------------------------------------------------------------
    # 内部辅助
    # ------------------------------------------------------------------

    def _detect_authoring_tool(self, model) -> Optional[str]:
        try:
            apps = model.by_type("IfcApplication")
        except Exception:
            return None
        for app in apps:
            name = (
                getattr(app, "ApplicationFullName", "") or ""
            ) + " " + (
                getattr(app, "ApplicationIdentifier", "") or ""
            )
            for key in self.AUTHORING_TOOL_KEYS:
                if key.lower() in name.lower():
                    return key
        return None

    def _read_material(self, product) -> Optional[str]:
        for rel in getattr(product, "HasAssociations", []) or []:
            if not rel.is_a("IfcRelAssociatesMaterial"):
                continue
            mat = rel.RelatingMaterial
            if mat is None:
                continue
            if hasattr(mat, "Name") and mat.Name:
                return mat.Name
            for attr in ("Materials", "MaterialLayers"):
                sub = getattr(mat, attr, None)
                if sub and hasattr(sub, "__iter__"):
                    names = [
                        getattr(s, "Name", "")
                        for s in sub
                        if getattr(s, "Name", None)
                    ]
                    if names:
                        return "/".join(names)
        return None

    def _read_property(self, product, prop_name: str) -> Optional[Any]:
        for defset in getattr(product, "IsDefinedBy", []) or []:
            pdef = getattr(defset, "RelatingPropertyDefinition", None)
            if pdef is None or not hasattr(pdef, "HasProperties"):
                continue
            for prop in pdef.HasProperties:
                name = getattr(prop, "Name", None)
                if name == prop_name:
                    nominal = getattr(prop, "NominalValue", None)
                    if nominal is not None and hasattr(nominal, "wrappedValue"):
                        return nominal.wrappedValue
        return None

    def _map_to_declared_params(self, result: BIMExtractionResult) -> Dict[str, Any]:
        """将 BIM 指标映射为 CBR 申报参数（与 CAD 来源字段对齐）"""
        type_counts = result.element_type_counts
        total_elements = sum(type_counts.values())
        wall_count = type_counts.get("IfcWall", 0) + type_counts.get(
            "IfcWallStandardCase", 0
        )
        slab_count = type_counts.get("IfcSlab", 0)
        door_count = type_counts.get("IfcDoor", 0)
        window_count = type_counts.get("IfcWindow", 0)
        column_count = type_counts.get("IfcColumn", 0)

        # 估算建筑面积：墙长度 × 楼层（粗略）
        est_floor_area = (wall_count * 6.0 + slab_count * 25.0) * max(
            result.storey_count, 1
        )
        est_height = result.storey_count * 3.6  # 平均层高 3.6m

        return {
            "total_floor_area_m2": round(est_floor_area, 2),
            "height": round(est_height, 2),
            "height_m": round(est_height, 2),
            "storeys": result.storey_count,
            "building_type": "bim_ifc",
            "wall_count": wall_count,
            "slab_count": slab_count,
            "column_count": column_count,
            "door_count": door_count,
            "window_count": window_count,
            "total_elements": total_elements,
            "building_count": result.building_count,
            "data_source": "bim",
        }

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

def is_ifc_file(path: str) -> bool:
    """基于扩展名的轻量检测，用于路由分发（CAD vs BIM）"""
    return path.lower().endswith((".ifc", ".ifczip", ".ifcxml"))


def has_ifcopenshell() -> bool:
    """运行时检测，供前端/API 显示当前 BIM 解析能力"""
    return _HAS_IFCOSHELL
