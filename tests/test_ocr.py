# tests/test_ocr.py
"""OCR 提取器与档案解析器单元测试（含离线文本档案路径）.

不依赖 OCR 服务 / pymupdf / cbrkit；文本档案路径在无 GPU 环境即可运行。
"""

import sys
import tempfile
from pathlib import Path

import pytest

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from core.archive_parser import ArchiveParser
from core.ocr_extractor import (
    OCRExtractor,
    has_ocr_service,
    is_archive_file,
    is_text_file,
)


def test_is_text_file():
    assert is_text_file("a.txt") is True
    assert is_text_file("a.md") is True
    assert is_text_file("a.pdf") is False


def test_is_archive_file_includes_text():
    assert is_archive_file("a.txt") is True
    assert is_archive_file("a.pdf") is True
    assert is_archive_file("a.dxf") is False


def test_text_extract_returns_markdown_directly():
    content = "# 测试档案\n容积率 | 2.5\n"
    with tempfile.NamedTemporaryFile(
        "w", suffix=".txt", delete=False, encoding="utf-8"
    ) as f:
        f.write(content)
        path = f.name
    try:
        res = OCRExtractor(path).extract()
        assert res.parse_mode == "text"
        assert res.markdown_text == content
        assert res.file_type == "text"
    finally:
        Path(path).unlink()


def test_has_ocr_service_no_crash():
    # 不应抛异常，返回布尔（缺服务时返回 False）
    assert isinstance(has_ocr_service(), bool)


def test_archive_parser_extracts_indicators():
    sample = _PROJECT_ROOT / "data" / "samples" / "sample_archive_residential.txt"
    if not sample.exists():
        pytest.skip("示例档案不存在")
    text = sample.read_text(encoding="utf-8")
    result = ArchiveParser(text).parse()
    attrs = result.attribute_value
    assert attrs["plot_ratio"] == pytest.approx(3.2, abs=0.01)
    assert abs(attrs["building_density"] - 0.225) < 0.001
    assert result.layer_counts.get("A-WALL", {}).get("entity_count") == 360
    # 既有 BIM 构件也有 CAD 图层 → 两类 indicators 都应存在
    assert result.cad_indicators is not None
    assert result.bim_elements is not None
