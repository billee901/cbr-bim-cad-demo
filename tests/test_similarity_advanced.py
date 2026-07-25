# tests/test_similarity_advanced.py
"""检索维度增强（geo / struct / space）单元测试.

这些测试不依赖 cbrkit / ifcopenshell / shapely；
缺少 shapely 时几何维度自动降级为非激活，相关用例会被 skip。
"""

import sys
from pathlib import Path

import pytest

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from core import similarity as _sim
from core.similarity import (
    bim_spatial_similarity,
    cad_structure_similarity,
    compute_combined_similarity,
    geometry_iou_similarity,
)


def _cad_case(layers, wkt=None):
    cad = {"layers": layers}
    if wkt is not None:
        cad["building_outlines_wkt"] = wkt
    return {
        "source": "cad",
        "cad_indicators": cad,
        "attribute_value": {},
        "bim_elements": None,
    }


def _bim_case(storey_heights):
    return {
        "source": "bim",
        "bim_elements": {"storey_heights": storey_heights},
        "attribute_value": {},
        "cad_indicators": None,
    }


# ---------------------------------------------------------------------------
# 几何维度（需要 shapely）
# ---------------------------------------------------------------------------

@pytest.mark.skipif(not _sim._HAS_SHAPELY, reason="shapely 未安装，几何维度降级")
def test_geometry_iou_active_overlap():
    a = _cad_case({}, ["POLYGON ((0 0, 100 0, 100 50, 0 50, 0 0))"])
    b = _cad_case({}, ["POLYGON ((20 0, 120 0, 120 50, 20 50, 20 0))"])
    score, active = geometry_iou_similarity(a, b)
    assert active is True
    assert 0.0 < score < 1.0


def test_geometry_iou_inactive_without_wkt():
    a = _cad_case({})
    b = _cad_case({})
    score, active = geometry_iou_similarity(a, b)
    assert active is False
    assert score == 0.5


@pytest.mark.skipif(not _sim._HAS_SHAPELY, reason="shapely 未安装，几何维度降级")
def test_geometry_iou_disjoint_is_zero():
    a = _cad_case({}, ["POLYGON ((0 0, 10 0, 10 10, 0 10, 0 0))"])
    b = _cad_case({}, ["POLYGON ((1000 1000, 1010 1000, 1010 1010, 1000 1010, 1000 1000))"])
    score, active = geometry_iou_similarity(a, b)
    assert active is True
    assert score == 0.0


# ---------------------------------------------------------------------------
# 结构维度（CAD 图层实体数构成）
# ---------------------------------------------------------------------------

def test_cad_structure_active():
    layers = {"A-WALL": {"entity_count": 240}, "A-DOOR": {"entity_count": 60}}
    a = _cad_case(layers)
    b = _cad_case(layers)
    score, active = cad_structure_similarity(a, b)
    assert active is True
    assert score > 0.99


def test_cad_structure_inactive_without_layers():
    a = _cad_case({})
    b = _cad_case({})
    score, active = cad_structure_similarity(a, b)
    assert active is False
    assert score == 0.5


# ---------------------------------------------------------------------------
# 空间维度（BIM 楼层竖向分布）
# ---------------------------------------------------------------------------

def test_bim_spatial_active():
    a = _bim_case([4.5, 3.6, 3.6])
    b = _bim_case([4.5, 3.6, 3.6])
    score, active = bim_spatial_similarity(a, b)
    assert active is True
    assert score > 0.99


def test_bim_spatial_inactive_without_storeys():
    a = _bim_case([])
    b = _bim_case([])
    score, active = bim_spatial_similarity(a, b)
    assert active is False
    assert score == 0.5


# ---------------------------------------------------------------------------
# 综合相似度：增强维度按需融合
# ---------------------------------------------------------------------------

def _attr(d=None):
    base = {
        "plot_ratio": 2.5, "building_density": 0.3, "green_ratio": 0.35,
        "total_floor_area_m2": 20000, "height_m": 50, "storeys": 12,
        "building_count": 1,
    }
    if d:
        base.update(d)
    return base


def test_combined_extra_inactive_equals_base():
    new = {"attribute_value": _attr(), "bim_elements": None, "cad_indicators": None}
    cand = {"attribute_value": _attr(), "bim_elements": None, "cad_indicators": None}
    score, detail = compute_combined_similarity(new, cand)
    assert detail["extra_active"] is False
    # 无 bim/cad 数据时 bim/cad 维度为中性 0.5，基础分 = 0.5*1 + 0.3*0.5 + 0.2*0.5 = 0.75
    assert score == pytest.approx(0.75, abs=0.01)


def test_combined_extra_active_changes_score():
    layers = {"A-WALL": {"entity_count": 240}, "A-DOOR": {"entity_count": 60}}
    new = {
        "attribute_value": _attr(),
        "bim_elements": None,
        "cad_indicators": {"layers": layers},
    }
    cand = {
        "attribute_value": _attr(),
        "bim_elements": None,
        "cad_indicators": {"layers": dict(layers)},
    }
    score, detail = compute_combined_similarity(new, cand)
    assert detail["extra_active"] is True
    assert detail["struct"]["active"] is True
    # attr=1.0, cad=0.75(相同图层+无实体类型), 基础分=0.5+0.15+0.15=0.8
    # 融合 struct=1.0 后 → 0.8*0.8 + 0.2*1.0 = 0.84
    assert score == pytest.approx(0.84, abs=0.01)
    assert 0.0 <= score <= 1.0
