# core/archive_parser.py
"""
档案解析器 — 从 OCR markdown 文本抽取结构化属性.

职责:
    - 输入：OCRExtractionResult.markdown_text（Unlimited-OCR 输出的 markdown）
    - 输出：结构化属性字典（attribute_value + bim_elements + cad_indicators）
    - 用正则抽取经济技术指标（容积率、建筑密度等）
    - 用关键词匹配抽取 BIM 构件信息（IfcWall/IfcSlab 等）
    - 用关键词匹配抽取 CAD 图层信息（A-WALL/A-DOOR 等）

设计要点:
    - 纯规则抽取，不依赖 LLM API（避免引入新的密钥依赖）
    - Unlimited-OCR 输出的 markdown 已含表格结构，规则抽取足够
    - 与 cad_extractor 的 INDICATOR_PATTERNS 对齐（复用正则）
    - 输出格式与 case_unifier 的 unify_*_result 对齐（可直接入库）
"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional, Tuple

from .bim_extractor import TYPE_MAPPING  # IFC 类型映射


# ---------------------------------------------------------------------------
# 正则模板（与 cad_extractor.INDICATOR_PATTERNS 对齐，扩展了表格格式）
# ---------------------------------------------------------------------------

# 经济技术指标正则（支持 markdown 表格和纯文本两种格式）
# 用 [^\d]* 替代 [\s|：:]* 以跳过表格分隔符（如 "| - |"）
INDICATOR_PATTERNS: Dict[str, re.Pattern] = {
    "plot_ratio": re.compile(
        r"容积率[^\d]*([0-9]+\.?[0-9]*)"
    ),
    "building_density": re.compile(
        r"建筑密度[^\d]*([0-9]+\.?[0-9]*)"
    ),
    "green_ratio": re.compile(
        r"绿地率[^\d]*([0-9]+\.?[0-9]*)"
    ),
    "total_floor_area": re.compile(
        r"总建筑面积[^\d]*([0-9]+\.?[0-9]*)"
    ),
    "land_area": re.compile(
        r"用地面积[^\d]*([0-9]+\.?[0-9]*)"
    ),
    "height": re.compile(
        r"建筑高度[^\d]*([0-9]+\.?[0-9]*)"
    ),
    "building_count": re.compile(
        r"建筑栋数[^\d]*([0-9]+)"
    ),
    "storeys": re.compile(
        r"楼层数[^\d]*([0-9]+)"
    ),
}

# BIM 构件类型正则（匹配 markdown 中的 "- IfcWall（墙）：120 个" 格式）
BIM_ELEMENT_PATTERN = re.compile(
    r"(Ifc\w+)\s*[（(]([^)）]+)[)）]\s*[：:]\s*([0-9]+)\s*个?"
)

# CAD 图层正则（匹配 markdown 中的 "- A-WALL（墙体图层）：240 个实体" 格式）
CAD_LAYER_PATTERN = re.compile(
    r"(A-[A-Z]+)\s*[（(]([^)）]+)[)）]\s*[：:]\s*([0-9]+)\s*个?\s*实体?"
)

# 标题正则（提取项目名称）
PROJECT_NAME_PATTERN = re.compile(
    r"项目名称[：:\s]*([^\n]+)"
)

# 档案编号正则
ARCHIVE_ID_PATTERN = re.compile(
    r"档案编号[：:\s]*([A-Z0-9\-]+)"
)


class ArchiveParseResult:
    """档案解析结果（聚合属性 + BIM 构件 + CAD 图层）."""

    def __init__(self):
        self.attribute_value: Dict[str, Any] = {}
        self.bim_elements: Optional[Dict[str, Any]] = None
        self.cad_indicators: Optional[Dict[str, Any]] = None
        self.project_name: str = ""
        self.archive_id: str = ""
        self.raw_indicators: Dict[str, Any] = {}
        self.element_type_counts: Dict[str, int] = {}
        self.layer_counts: Dict[str, Dict[str, Any]] = {}
        self.warnings: List[str] = []

    def to_dict(self) -> Dict[str, Any]:
        return {
            "attribute_value": self.attribute_value,
            "bim_elements": self.bim_elements,
            "cad_indicators": self.cad_indicators,
            "project_name": self.project_name,
            "archive_id": self.archive_id,
            "raw_indicators": self.raw_indicators,
            "element_type_counts": self.element_type_counts,
            "layer_counts": self.layer_counts,
            "warnings": self.warnings,
        }


class ArchiveParser:
    """档案解析器（从 OCR markdown 抽取结构化属性）.

    使用:
        >>> parser = ArchiveParser(markdown_text)
        >>> result = parser.parse()
        >>> attrs = result.attribute_value
    """

    def __init__(self, markdown_text: str):
        if not markdown_text:
            raise ValueError("markdown_text 不能为空")
        self.markdown = markdown_text

    def parse(self) -> ArchiveParseResult:
        """主解析入口。"""
        result = ArchiveParseResult()

        # 1. 抽取经济技术指标
        result.raw_indicators = self._extract_indicators()
        result.attribute_value = self._normalize_indicators(result.raw_indicators)

        # 2. 抽取项目名称和档案编号
        result.project_name = self._extract_project_name()
        result.archive_id = self._extract_archive_id()

        # 3. 抽取 BIM 构件信息
        result.element_type_counts = self._extract_bim_elements()
        if result.element_type_counts:
            result.bim_elements = self._build_bim_elements(result.element_type_counts)

        # 4. 抽取 CAD 图层信息
        result.layer_counts = self._extract_cad_layers()
        if result.layer_counts:
            result.cad_indicators = self._build_cad_indicators(
                result.layer_counts, result.raw_indicators
            )

        return result

    # ------------------------------------------------------------------
    # 经济技术指标抽取
    # ------------------------------------------------------------------

    def _extract_indicators(self) -> Dict[str, Any]:
        """从 markdown 抽取经济技术指标（支持表格和纯文本）."""
        indicators: Dict[str, Any] = {}

        for key, pattern in INDICATOR_PATTERNS.items():
            # 在整个 markdown 中搜索
            match = pattern.search(self.markdown)
            if match:
                try:
                    val = float(match.group(1))
                    indicators[key] = val
                except (ValueError, IndexError):
                    continue

        return indicators

    def _normalize_indicators(
        self, ind: Dict[str, Any]
    ) -> Dict[str, Any]:
        """将原始指标归一化为 attribute_value 字段（与 case_unifier 对齐）."""
        # 百分比 → 比例（与 unify_cad_result 一致）
        building_density = ind.get("building_density")
        if building_density is not None:
            # 如果值 > 1，说明是百分比格式
            if building_density > 1:
                building_density = building_density / 100.0
        else:
            building_density = 0.5  # 中性值

        green_ratio = ind.get("green_ratio")
        if green_ratio is not None:
            if green_ratio > 1:
                green_ratio = green_ratio / 100.0
        else:
            green_ratio = 0.5

        height = ind.get("height", 0.5)
        storeys = ind.get("storeys")
        if storeys is None:
            # 如果没有楼层数，从高度估算（与 case_unifier 一致）
            storeys = max(1, int(float(height) / 3.6)) if height else 1
        else:
            storeys = int(storeys)

        return {
            "plot_ratio": float(ind.get("plot_ratio", 0.5)),
            "building_density": float(building_density),
            "green_ratio": float(green_ratio),
            "total_floor_area_m2": float(ind.get("total_floor_area", 0.5)),
            "height_m": float(height),
            "storeys": int(storeys),
            "building_count": int(ind.get("building_count", 1)),
        }

    # ------------------------------------------------------------------
    # BIM 构件抽取
    # ------------------------------------------------------------------

    def _extract_bim_elements(self) -> Dict[str, int]:
        """从 markdown 抽取 BIM 构件类型计数.

        匹配格式：
            - IfcWall（墙）：120 个
            - IfcSlab（板）：45 个
        """
        counts: Dict[str, int] = {}

        for match in BIM_ELEMENT_PATTERN.finditer(self.markdown):
            ifc_type = match.group(1)
            count_str = match.group(3)
            try:
                count = int(count_str)
                if count > 0:
                    counts[ifc_type] = count
            except ValueError:
                continue

        return counts

    @staticmethod
    def _build_bim_elements(
        element_type_counts: Dict[str, int]
    ) -> Dict[str, Any]:
        """构建 bim_elements 字典（与 unify_bim_result 输出格式对齐）."""
        total_elements = sum(element_type_counts.values())
        return {
            "element_type_counts": element_type_counts,
            "material_breakdown": {},  # OCR 通常抽不出材质明细
            "storey_heights": {},  # 档案文本通常不含楼层高度
            "total_elements": total_elements,
            "space_count": element_type_counts.get("IfcSpace", 0),
        }

    # ------------------------------------------------------------------
    # CAD 图层抽取
    # ------------------------------------------------------------------

    def _extract_cad_layers(self) -> Dict[str, Dict[str, Any]]:
        """从 markdown 抽取 CAD 图层信息.

        匹配格式：
            - A-WALL（墙体图层）：240 个实体
            - A-DOOR（门图层）：96 个实体
        """
        layers: Dict[str, Dict[str, Any]] = {}

        for match in CAD_LAYER_PATTERN.finditer(self.markdown):
            layer_name = match.group(1)
            chinese_name = match.group(2)
            count_str = match.group(3)
            try:
                count = int(count_str)
                if count > 0:
                    layers[layer_name] = {
                        "entity_count": count,
                        "original_names": [layer_name, chinese_name],
                        "entity_types": {},
                    }
            except ValueError:
                continue

        return layers

    @staticmethod
    def _build_cad_indicators(
        layers: Dict[str, Dict[str, Any]],
        raw_indicators: Dict[str, Any],
    ) -> Dict[str, Any]:
        """构建 cad_indicators 字典（与 unify_cad_result 输出格式对齐）."""
        # 计算建筑轮廓数（从图层信息估算）
        building_outlines_count = layers.get("A-WALL", {}).get("entity_count", 0) // 80

        # 计算数据完整度（与 cad_extractor._compute_completeness 对齐）
        score = 0.0
        if raw_indicators.get("plot_ratio"):
            score += 0.20
        if raw_indicators.get("building_density"):
            score += 0.15
        if raw_indicators.get("green_ratio"):
            score += 0.10
        if raw_indicators.get("total_floor_area"):
            score += 0.15
        if raw_indicators.get("height"):
            score += 0.10
        if raw_indicators.get("land_area"):
            score += 0.10
        if layers.get("A-WALL"):
            score += 0.10
        if layers:
            score += 0.10

        return {
            "raw_indicators": raw_indicators,
            "layers": layers,
            "building_outlines_count": max(1, building_outlines_count),
            "site_boundary": "yes" if raw_indicators.get("land_area") else "no",
            "data_completeness": round(min(1.0, score), 2),
            "tarch_version": None,
        }

    # ------------------------------------------------------------------
    # 项目元信息抽取
    # ------------------------------------------------------------------

    def _extract_project_name(self) -> str:
        """从 markdown 抽取项目名称."""
        match = PROJECT_NAME_PATTERN.search(self.markdown)
        if match:
            return match.group(1).strip()
        return ""

    def _extract_archive_id(self) -> str:
        """从 markdown 抽取档案编号."""
        match = ARCHIVE_ID_PATTERN.search(self.markdown)
        if match:
            return match.group(1).strip()
        return ""


# ---------------------------------------------------------------------------
# 工具函数
# ---------------------------------------------------------------------------

def parse_archive_markdown(markdown: str) -> Dict[str, Any]:
    """便捷函数：从 markdown 解析档案属性."""
    parser = ArchiveParser(markdown)
    result = parser.parse()
    return result.to_dict()
