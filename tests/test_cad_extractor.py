# tests/test_cad_extractor.py
"""CAD (DXF) 解析器单元测试."""

import os
import sys
import tempfile
from pathlib import Path

import pytest

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from core.cad_extractor import CADExtractionResult, CADExtractor, has_ezdxf, is_dxf_file


@pytest.fixture
def fake_dxf_file(tmp_path):
    """创建一个空的 .dxf 文件用于触发 mock 模式"""
    p = tmp_path / "fake.dxf"
    p.write_text("0\nSECTION\n2\nHEADER\n0\nENDSEC\n0\nEOF\n")
    return str(p)


def test_is_dxf_file():
    assert is_dxf_file("/tmp/test.dxf")
    assert is_dxf_file("/tmp/test.dwg")
    assert not is_dxf_file("/tmp/test.ifc")
    assert not is_dxf_file("/tmp/test.txt")


def test_extractor_init(fake_dxf_file):
    ext = CADExtractor(fake_dxf_file)
    assert ext.file_path == fake_dxf_file
    assert len(ext.file_hash) == 64


def test_extractor_file_not_found():
    with pytest.raises(FileNotFoundError):
        CADExtractor("/nonexistent/file.dxf")


def test_extract_mock_mode(fake_dxf_file):
    ext = CADExtractor(fake_dxf_file)
    result = ext.extract()

    assert isinstance(result, CADExtractionResult)
    assert result.source == "cad"
    assert result.parse_mode in ("mock", "real")

    if result.parse_mode == "mock":
        assert "plot_ratio" in result.indicators
        assert "A-WALL" in result.layers
        assert result.indicators["plot_ratio"] > 0
        assert result.data_completeness > 0


def test_extract_mock_deterministic(fake_dxf_file):
    ext1 = CADExtractor(fake_dxf_file)
    r1 = ext1.extract()
    ext2 = CADExtractor(fake_dxf_file)
    r2 = ext2.extract()
    if r1.parse_mode == "mock" and r2.parse_mode == "mock":
        assert r1.indicators == r2.indicators


def test_to_dict(fake_dxf_file):
    ext = CADExtractor(fake_dxf_file)
    result = ext.extract()
    d = result.to_dict()
    assert d["source"] == "cad"
    assert "layers" in d
    assert "indicators" in d


def test_has_ezdxf():
    assert isinstance(has_ezdxf(), bool)
