# tests/test_case_unifier.py
"""案例统一层单元测试."""

import sys
from pathlib import Path

import pytest

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from core.bim_extractor import BIMExtractionResult
from core.cad_extractor import CADExtractionResult
from core.case_unifier import (
    NEUTRAL_VALUE,
    merge_query_case,
    unify_bim_result,
    unify_cad_result,
    unify_manual_case,
)


@pytest.fixture
def bim_result():
    return BIMExtractionResult(
        source="bim",
        project_name="测试BIM项目",
        ifc_schema="IFC4",
        authoring_tool="Revit",
        file_hash="abc123",
        building_count=1,
        storey_count=6,
        space_count=80,
        element_type_counts={
            "IfcWall": 120,
            "IfcSlab": 30,
            "IfcColumn": 60,
        },
        material_breakdown={
            "C30混凝土": {"elements": 120, "volume_m3": 1500.0, "area_m2": 3200.0},
        },
        storey_heights={"F1": 4.5, "F2": 3.6},
        declared_params={
            "plot_ratio": 2.5,
            "building_density": 0.3,
            "total_floor_area_m2": 18000.0,
            "height": 28.0,
            "storeys": 6,
            "building_count": 1,
        },
        parse_mode="real",
    )


@pytest.fixture
def cad_result():
    return CADExtractionResult(
        source="cad",
        file_hash="def456",
        dxf_version="AC1024",
        layers={
            "A-WALL": {"entity_count": 240, "original_names": ["WALL"], "entity_types": {}},
            "A-DOOR": {"entity_count": 60, "original_names": ["DOOR"], "entity_types": {}},
        },
        indicators={
            "plot_ratio": 2.8,
            "building_density": 25.0,
            "green_ratio": 35.0,
            "total_floor_area": 25000.0,
            "land_area": 8929.0,
            "height": 60.0,
            "building_count": 5,
        },
        building_outlines_wkt=["POLYGON ((0 0, 100 0, 100 50, 0 50, 0 0))"],
        site_boundary_wkt="POLYGON ((0 0, 200 0, 200 150, 0 150, 0 0))",
        data_completeness=0.95,
        parse_mode="real",
    )


def test_unify_bim_result(bim_result):
    case = unify_bim_result(bim_result, "case_001", "测试案例")
    assert case["case_id"] == "case_001"
    assert case["source"] == "bim"
    assert case["attribute_value"]["plot_ratio"] == 2.5
    assert case["attribute_value"]["height_m"] == 28.0
    assert case["bim_elements"] is not None
    assert case["bim_elements"]["total_elements"] == 210  # 120+30+60
    assert case["cad_indicators"] is None
    assert "attribute_value_normalized" in case


def test_unify_cad_result(cad_result):
    case = unify_cad_result(cad_result, "case_002", "CAD测试")
    assert case["case_id"] == "case_002"
    assert case["source"] == "cad"
    assert case["attribute_value"]["plot_ratio"] == 2.8
    # 百分比 → 比例
    assert abs(case["attribute_value"]["building_density"] - 0.25) < 0.001
    assert abs(case["attribute_value"]["green_ratio"] - 0.35) < 0.001
    assert case["cad_indicators"] is not None
    assert case["cad_indicators"]["data_completeness"] == 0.95
    assert case["bim_elements"] is None


def test_unify_manual_case():
    case = unify_manual_case(
        case_id="manual_001",
        case_name="手工案例",
        plot_ratio=3.0,
        building_density=0.25,
        green_ratio=0.35,
        total_floor_area_m2=30000.0,
        height_m=80.0,
        storeys=22,
        building_count=3,
    )
    assert case["source"] == "manual"
    assert case["attribute_value"]["plot_ratio"] == 3.0
    assert case["bim_elements"] is None
    assert case["cad_indicators"] is None
    assert case["attribute_value_normalized"]["plot_ratio"] > 0


def test_attribute_value_normalized_range():
    """归一化后的值应该在 [0, 1] 区间"""
    case = unify_manual_case(
        "test", "测试", 5.0, 0.5, 0.5, 50000.0, 100.0, 20, 1
    )
    for k, v in case["attribute_value_normalized"].items():
        assert 0.0 <= v <= 1.0, f"{k} = {v} 超出 [0, 1]"


def test_bim_and_cad_share_unified_fields(bim_result, cad_result):
    """核心测试：BIM 和 CAD 案例共享相同的 attribute_value 字段"""
    bim_case = unify_bim_result(bim_result, "b1", "BIM")
    cad_case = unify_cad_result(cad_result, "c1", "CAD")

    bim_keys = set(bim_case["attribute_value"].keys())
    cad_keys = set(cad_case["attribute_value"].keys())

    # 两个来源的字段应该完全一致（这是 CBRkit 共享检索的基础）
    assert bim_keys == cad_keys, f"BIM 字段 {bim_keys} ≠ CAD 字段 {cad_keys}"

    # 必须包含核心字段
    required = {
        "plot_ratio", "building_density", "green_ratio",
        "total_floor_area_m2", "height_m", "storeys", "building_count",
    }
    assert required.issubset(bim_keys)


def test_merge_query_case_bim(bim_result):
    case = merge_query_case(bim_result=bim_result)
    assert case["source"] == "bim"
    assert case["case_id"] == "query_case"


def test_merge_query_case_cad(cad_result):
    case = merge_query_case(cad_result=cad_result)
    assert case["source"] == "cad"


def test_merge_query_case_empty():
    case = merge_query_case()
    assert case["source"] == "empty"
    # 空查询应该用中性值
    assert case["attribute_value"]["plot_ratio"] == NEUTRAL_VALUE


def test_merge_query_case_with_overrides(bim_result):
    case = merge_query_case(
        bim_result=bim_result,
        manual_overrides={"plot_ratio": 5.0, "height_m": 100.0},
    )
    assert case["attribute_value"]["plot_ratio"] == 5.0
    assert case["attribute_value"]["height_m"] == 100.0
