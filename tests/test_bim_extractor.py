# tests/test_bim_extractor.py
"""BIM (IFC) 解析器单元测试."""

import os
import sys
import tempfile
from pathlib import Path

import pytest

# 添加项目根到 sys.path
_PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from core.bim_extractor import BIMExtractionResult, IFCExtractor, has_ifcopenshell, is_ifc_file


@pytest.fixture
def fake_ifc_file(tmp_path):
    """创建一个空的 .ifc 文件用于触发 mock 模式"""
    p = tmp_path / "fake.ifc"
    p.write_text("ISO-10303-21;\nENDSEC;\nEND-ISO-10303-21;\n")
    return str(p)


def test_is_ifc_file():
    assert is_ifc_file("/tmp/test.ifc")
    assert is_ifc_file("/tmp/test.ifczip")
    assert is_ifc_file("/tmp/test.ifcxml")
    assert not is_ifc_file("/tmp/test.dxf")
    assert not is_ifc_file("/tmp/test.txt")


def test_extractor_init(fake_ifc_file):
    ext = IFCExtractor(fake_ifc_file)
    assert ext.file_path == fake_ifc_file
    assert len(ext.file_hash) == 64  # SHA256


def test_extractor_file_not_found():
    with pytest.raises(FileNotFoundError):
        IFCExtractor("/nonexistent/file.ifc")


def test_extract_mock_mode(fake_ifc_file):
    """没有 ifcopenshell 时应该走 mock 模式"""
    ext = IFCExtractor(fake_ifc_file)
    result = ext.extract()

    assert isinstance(result, BIMExtractionResult)
    assert result.source == "bim"
    assert result.parse_mode in ("mock", "real")
    assert result.file_hash != ""

    if result.parse_mode == "mock":
        # Mock 模式应该有合理的字段
        assert "IfcWall" in result.element_type_counts
        assert result.element_type_counts["IfcWall"] > 0
        assert result.storey_count >= 1
        assert result.building_count == 1
        assert "C30混凝土" in result.material_breakdown


def test_extract_mock_deterministic(fake_ifc_file):
    """同一文件解析两次应该得到相同结果"""
    ext1 = IFCExtractor(fake_ifc_file)
    r1 = ext1.extract()
    ext2 = IFCExtractor(fake_ifc_file)
    r2 = ext2.extract()
    if r1.parse_mode == "mock" and r2.parse_mode == "mock":
        assert r1.element_type_counts == r2.element_type_counts


def test_declared_params_mapping(fake_ifc_file):
    ext = IFCExtractor(fake_ifc_file)
    result = ext.extract()
    params = result.declared_params
    assert "total_floor_area_m2" in params
    assert "height_m" in params
    assert "storeys" in params
    assert "data_source" in params
    assert params["data_source"] == "bim"


def test_to_dict(fake_ifc_file):
    ext = IFCExtractor(fake_ifc_file)
    result = ext.extract()
    d = result.to_dict()
    assert d["source"] == "bim"
    assert "element_type_counts" in d


def test_has_ifcopenshell():
    """只测试函数存在，不假设结果"""
    assert isinstance(has_ifcopenshell(), bool)
