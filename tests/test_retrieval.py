# tests/test_retrieval.py
"""检索与相似度单元测试."""

import json
import sys
from pathlib import Path

import pytest

_PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from core.cbrkit_bridge import (
    check_cbrkit_available,
    retrieve,
    retrieve_ab_comparison,
    retrieve_with_fallback,
)
from core.case_unifier import unify_manual_case
from core.similarity import (
    attribute_similarity,
    bim_similarity,
    cad_similarity,
    compute_combined_similarity,
)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def casebase():
    """加载内置案例库"""
    with open(_PROJECT_ROOT / "data" / "cases.json", "r", encoding="utf-8") as f:
        return json.load(f)["cases"]


@pytest.fixture
def query_case():
    return unify_manual_case(
        case_id="test_query",
        case_name="测试查询案例",
        plot_ratio=3.0,
        building_density=0.30,
        green_ratio=0.30,
        total_floor_area_m2=50000.0,
        height_m=60.0,
        storeys=15,
        building_count=2,
    )


# ---------------------------------------------------------------------------
# 相似度计算
# ---------------------------------------------------------------------------

def test_attribute_similarity_self():
    """相同案例的属性相似度应该接近 1.0"""
    a = {"plot_ratio": 2.5, "building_density": 0.3, "green_ratio": 0.35,
         "total_floor_area_m2": 20000, "height_m": 50, "storeys": 12, "building_count": 1}
    score, detail = attribute_similarity(a, a)
    assert score > 0.99


def test_attribute_similarity_different():
    a = {"plot_ratio": 0.5, "building_density": 0.05, "green_ratio": 0.1,
         "total_floor_area_m2": 1000, "height_m": 6, "storeys": 1, "building_count": 1}
    b = {"plot_ratio": 6.0, "building_density": 0.6, "green_ratio": 0.5,
         "total_floor_area_m2": 100000, "height_m": 200, "storeys": 50, "building_count": 20}
    score, _ = attribute_similarity(a, b)
    assert 0.0 <= score <= 1.0
    assert score < 0.5  # 差异大，分数应该低


def test_bim_similarity_identical():
    bim = {"element_type_counts": {"IfcWall": 100, "IfcSlab": 30}}
    score, detail = bim_similarity(bim, bim)
    assert score > 0.99
    assert detail["bim_enabled"]


def test_bim_similarity_missing():
    score, detail = bim_similarity(None, {"element_type_counts": {"IfcWall": 100}})
    assert score == 0.5  # 中性值
    assert not detail["bim_enabled"]


def test_cad_similarity_identical():
    cad = {
        "layers": {"A-WALL": {}, "A-DOOR": {}},
        "raw_indicators": {"plot_ratio": 2.5, "building_density": 25.0,
                           "green_ratio": 35.0, "height": 50},
    }
    score, detail = cad_similarity(cad, cad)
    assert score > 0.99
    assert detail["cad_enabled"]


def test_cad_similarity_missing():
    score, detail = cad_similarity(None, {"layers": {}})
    assert score == 0.5


def test_compute_combined_similarity(query_case):
    cand = unify_manual_case(
        "c1", "候选", 3.0, 0.30, 0.30, 50000, 60, 15, 2,
    )
    score, detail = compute_combined_similarity(query_case, cand)
    assert 0.0 <= score <= 1.0
    assert "attr" in detail
    assert "bim" in detail
    assert "cad" in detail


# ---------------------------------------------------------------------------
# 检索
# ---------------------------------------------------------------------------

def test_retrieve_with_fallback(query_case, casebase):
    results, meta = retrieve_with_fallback(query_case, casebase, top_k=5)
    assert len(results) == 5
    assert meta["mode"] == "fallback"
    # 排序检查：分数应该降序
    scores = [r["score"] for r in results]
    assert scores == sorted(scores, reverse=True)
    # 不应该包含查询案例自身
    assert all(r["case_id"] != "test_query" for r in results)


def test_retrieve_topk_limit(query_case, casebase):
    results, _ = retrieve_with_fallback(query_case, casebase, top_k=3)
    assert len(results) == 3


def test_retrieve_exclude_self(casebase):
    """用内置案例查询时，结果中不应该包含自身"""
    query = casebase[0]
    results, _ = retrieve_with_fallback(query, casebase, top_k=10)
    assert all(r["case_id"] != query["case_id"] for r in results)


def test_retrieve_returns_mixed_sources(query_case, casebase):
    """混合来源检索：结果应该包含 BIM 和 CAD 来源的案例"""
    distinct_sources = {c["source"] for c in casebase}
    if len(distinct_sources) < 2:
        pytest.skip(f"案例库仅含单一来源 {distinct_sources}，无法验证混合检索")
    results, _ = retrieve_with_fallback(query_case, casebase, top_k=10)
    sources = {r["source"] for r in results}
    # 至少应该有两种来源
    assert len(sources) >= 2


def test_check_cbrkit_available():
    """只测试函数返回类型，不假设结果"""
    assert isinstance(check_cbrkit_available(), bool)


def test_retrieve_unified_interface(query_case, casebase):
    """统一接口：force_fallback=True 应该总是走降级"""
    results, meta = retrieve(query_case, casebase, top_k=3, force_fallback=True)
    assert meta["mode"] == "fallback"
    assert len(results) == 3


def test_retrieve_ab_comparison(query_case, casebase):
    """A/B 对比检索应该返回两种模式的结果"""
    result = retrieve_ab_comparison(query_case, casebase, top_k=3)
    assert "cbrkit_results" in result
    assert "fallback_results" in result
    assert "cbrkit_available" in result
    assert isinstance(result["fallback_results"], list)
    assert len(result["fallback_results"]) == 3


def test_retrieve_bim_query_finds_bim_candidates(casebase):
    """核心验证：用 BIM 来源案例查询，应该能在结果中找到 BIM 来源候选"""
    bim_cases = [c for c in casebase if c["source"] == "bim"]
    if not bim_cases:
        pytest.skip("案例库无 BIM 来源案例，跳过该验证")
    bim_query = bim_cases[0]
    results, _ = retrieve_with_fallback(bim_query, casebase, top_k=10)
    bim_results = [r for r in results if r["source"] == "bim"]
    assert len(bim_results) > 0, "BIM 查询应该能找到 BIM 来源候选"


def test_retrieve_cad_query_finds_cad_candidates(casebase):
    """核心验证：用 CAD 来源案例查询，应该能在结果中找到 CAD 来源候选"""
    cad_query = next(c for c in casebase if c["source"] == "cad")
    results, _ = retrieve_with_fallback(cad_query, casebase, top_k=10)
    cad_results = [r for r in results if r["source"] == "cad"]
    assert len(cad_results) > 0, "CAD 查询应该能找到 CAD 来源候选"
