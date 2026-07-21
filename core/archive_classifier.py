# core/archive_classifier.py
"""
档案分类器 — 自动判断档案 source（bim / cad / manual）.

职责:
    - 输入：OCR markdown 文本 + 抽取结果
    - 输出：source 字符串（"bim" / "cad" / "manual"）

规则:
    1. 如果 markdown 含 BIM 构件信息（IfcWall/IfcSlab 等） → "bim"
    2. 如果 markdown 含 CAD 图层信息（A-WALL/A-DOOR 等） → "cad"
    3. 两者都有时优先 "bim"（因为 BIM 信息更结构化，含更多几何数据）
    4. 都没有时返回 "manual"（纯文档属性档案）

为什么优先 bim:
    - BIM 构件数能直接生成平面图预览，信息量更高
    - CAD 图层信息无法直接渲染为图形（需要 DXF 文件）
    - 但如果档案含 DXF 文件附件，仍会标记为 cad（由 ingest 路由处理）
"""

from __future__ import annotations

import re
from typing import Any, Dict, Optional

# BIM 关键词（优先级高）
BIM_KEYWORDS = [
    "IfcWall", "IfcSlab", "IfcColumn", "IfcDoor", "IfcWindow",
    "IfcSpace", "IfcBeam", "IfcRoof", "IfcFoundation",
    "IFC", "ifcopenshell", "BIM 构件", "IFC Schema",
]

# CAD 关键词
CAD_KEYWORDS = [
    "A-WALL", "A-DOOR", "A-WIND", "A-AXIS", "A-SITE",
    "A-ROAD", "A-ECON", "A-PAVEMENT", "A-LANDSCAPE",
    "DXF", "LWPOLYLINE", "HATCH", "天正", "TArch",
    "CAD 图层", "建筑制图", "图层信息",
]

# Manual 关键词（纯文档档案）
MANUAL_KEYWORDS = [
    "经济技术指标", "项目概况", "设计说明",
    "工程档案", "报批", "审批",
]


class ArchiveClassifier:
    """档案分类器（基于关键词规则）.

    使用:
        >>> classifier = ArchiveClassifier(markdown, bim_elements, cad_indicators)
        >>> source = classifier.classify()
    """

    def __init__(
        self,
        markdown: str,
        bim_elements: Optional[Dict[str, Any]] = None,
        cad_indicators: Optional[Dict[str, Any]] = None,
    ):
        self.markdown = markdown or ""
        self.bim_elements = bim_elements
        self.cad_indicators = cad_indicators

    def classify(self) -> str:
        """主分类入口。返回 "bim" / "cad" / "manual"."""
        # 优先从抽取结果判断（最可靠）
        bim_score = self._score_bim_from_extraction()
        cad_score = self._score_cad_from_extraction()

        # 如果抽取出构件数 > 0，直接判定
        if bim_score > 0 and bim_score >= cad_score:
            return "bim"
        if cad_score > 0 and cad_score > bim_score:
            return "cad"

        # 退化为关键词匹配
        bim_keyword_score = self._count_keywords(BIM_KEYWORDS)
        cad_keyword_score = self._count_keywords(CAD_KEYWORDS)

        if bim_keyword_score > 0 and bim_keyword_score >= cad_keyword_score:
            return "bim"
        if cad_keyword_score > 0 and cad_keyword_score > bim_keyword_score:
            return "cad"

        return "manual"

    def _score_bim_from_extraction(self) -> int:
        """从 bim_elements 抽取结果打分。"""
        if not self.bim_elements:
            return 0
        counts = self.bim_elements.get("element_type_counts", {})
        return sum(1 for v in counts.values() if v > 0)

    def _score_cad_from_extraction(self) -> int:
        """从 cad_indicators 抽取结果打分。"""
        if not self.cad_indicators:
            return 0
        layers = self.cad_indicators.get("layers", {})
        return sum(1 for v in layers.values() if v.get("entity_count", 0) > 0)

    def _count_keywords(self, keywords: list) -> int:
        """统计 markdown 中关键词出现次数（大小写敏感）。"""
        count = 0
        for kw in keywords:
            count += self.markdown.count(kw)
        return count


def classify_archive(
    markdown: str,
    bim_elements: Optional[Dict[str, Any]] = None,
    cad_indicators: Optional[Dict[str, Any]] = None,
) -> str:
    """便捷函数：判断档案 source."""
    classifier = ArchiveClassifier(markdown, bim_elements, cad_indicators)
    return classifier.classify()


# ---------------------------------------------------------------------------
# 图形关联辅助
# ---------------------------------------------------------------------------

def suggest_graphical_assets(
    source: str,
    bim_elements: Optional[Dict[str, Any]] = None,
    cad_indicators: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """建议档案应关联的图形资产类型.

    返回:
        {
            "preview_type": "bim_plan" / "cad_dxf" / "none",
            "can_render": True/False,
            "render_hint": "..."  # 渲染提示
        }
    """
    if source == "bim" and bim_elements:
        counts = bim_elements.get("element_type_counts", {})
        if counts:
            return {
                "preview_type": "bim_plan",
                "can_render": True,
                "render_hint": f"基于构件类型计数生成平面图（{sum(counts.values())} 个构件）",
            }

    if source == "cad" and cad_indicators:
        layers = cad_indicators.get("layers", {})
        if layers:
            return {
                "preview_type": "cad_dxf",
                "can_render": False,  # CAD 需要 DXF 文件，OCR 抽取不出
                "render_hint": "OCR 抽取出图层信息但无 DXF 文件，需手动上传 DXF 才能渲染图形",
            }

    return {
        "preview_type": "none",
        "can_render": False,
        "render_hint": "纯文档档案，无可渲染的图形数据",
    }
