# api/routes/retrieval.py
"""CBRkit 检索路由."""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, HTTPException

from ..schemas import (
    ABCompareResponse,
    RetrieveByCaseIdRequest,
    RetrieveByManualRequest,
    RetrieveResponse,
    RetrievalResult,
    StatusResponse,
)
from .cases import _load_cases

# 添加项目根到 sys.path（确保 core 模块可导入）
_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from core.cbrkit_bridge import (
    check_cbrkit_available,
    retrieve,
    retrieve_ab_comparison,
)
from core.case_unifier import unify_manual_case, NEUTRAL_VALUE

router = APIRouter(prefix="/api/retrieval", tags=["retrieval"])


@router.get("/health", response_model=StatusResponse)
async def retrieval_health():
    """检索引擎健康检查"""
    available = check_cbrkit_available()
    return StatusResponse(
        status="ok",
        data={
            "cbrkit_available": available,
            "mode": "cbrkit" if available else "fallback",
            "python_version": sys.version.split()[0],
            "weights": {
                "cbrkit": {"attr": 0.30, "bim": 0.40, "cad": 0.30},
                "fallback": {"attr": 0.50, "bim": 0.30, "cad": 0.20},
                "extra_dims": {
                    "geo": "建筑轮廓 WKT IoU（有几何数据时启用）",
                    "struct": "CAD 实体类型构成余弦（有 dwg 时启用）",
                    "space": "BIM 楼层竖向分布（有楼层数据时启用）",
                    "extra_total_weight": 0.20,
                },
            },
        },
    )


@router.post("/by-case-id", response_model=RetrieveResponse)
async def retrieve_by_case_id(req: RetrieveByCaseIdRequest):
    """按内置案例 ID 检索相似案例"""
    cases = _load_cases()
    query_case = next(
        (c for c in cases if c["case_id"] == req.case_id), None
    )
    if not query_case:
        raise HTTPException(
            status_code=404,
            detail=f"Query case not found: {req.case_id}",
        )

    # 排除查询案例自身
    casebase = [c for c in cases if c["case_id"] != req.case_id]

    results, meta = retrieve(
        new_case=query_case,
        casebase=casebase,
        top_k=req.top_k,
        weights=req.weights,
        force_fallback=req.force_fallback,
        indicator_weights=req.indicator_weights,
    )

    return RetrieveResponse(
        results=[
            RetrievalResult(
                case_id=r.get("case_id", ""),
                case_name=r.get("case_name", ""),
                source=r.get("source", "unknown"),
                score=r.get("score", 0.0),
                attribute_value=r.get("attribute_value", {}),
                has_bim=r.get("bim_elements") is not None,
                has_cad=r.get("cad_indicators") is not None,
                similarity_detail=r.get("similarity_detail"),
            )
            for r in results
        ],
        query_case=query_case,
        meta=meta,
    )


@router.post("/by-manual", response_model=RetrieveResponse)
async def retrieve_by_manual(req: RetrieveByManualRequest):
    """手工填表检索"""
    cases = _load_cases()
    if not cases:
        raise HTTPException(status_code=500, detail="Casebase is empty")

    query_case = unify_manual_case(
        case_id="manual_query",
        case_name="手工查询案例",
        plot_ratio=req.plot_ratio,
        building_density=req.building_density,
        green_ratio=req.green_ratio,
        total_floor_area_m2=req.total_floor_area_m2,
        height_m=req.height_m,
        storeys=req.storeys,
        building_count=req.building_count,
        source="manual",
    )

    results, meta = retrieve(
        new_case=query_case,
        casebase=cases,
        top_k=req.top_k,
        weights=req.weights,
        force_fallback=req.force_fallback,
        indicator_weights=req.indicator_weights,
    )

    return RetrieveResponse(
        results=[
            RetrievalResult(
                case_id=r.get("case_id", ""),
                case_name=r.get("case_name", ""),
                source=r.get("source", "unknown"),
                score=r.get("score", 0.0),
                attribute_value=r.get("attribute_value", {}),
                has_bim=r.get("bim_elements") is not None,
                has_cad=r.get("cad_indicators") is not None,
                similarity_detail=r.get("similarity_detail"),
            )
            for r in results
        ],
        query_case=query_case,
        meta=meta,
    )


@router.post("/ab-compare", response_model=ABCompareResponse)
async def ab_compare(req: RetrieveByCaseIdRequest):
    """A/B 对比检索：同时运行 CBRkit 和降级模式"""
    cases = _load_cases()
    query_case = next(
        (c for c in cases if c["case_id"] == req.case_id), None
    )
    if not query_case:
        raise HTTPException(
            status_code=404,
            detail=f"Query case not found: {req.case_id}",
        )

    casebase = [c for c in cases if c["case_id"] != req.case_id]
    result = retrieve_ab_comparison(query_case, casebase, req.top_k)

    return ABCompareResponse(
        status="ok",
        cbrkit_results=result["cbrkit_results"],
        fallback_results=result["fallback_results"],
        cbrkit_available=result["cbrkit_available"],
        cbrkit_error=result["cbrkit_error"],
        rank_correlation=result["rank_correlation"],
    )


@router.get("/weights", response_model=StatusResponse)
async def get_weights():
    """获取 CBR 检索配置（系统建议项，用户可自行勾选指标并调整权重）"""
    from core.similarity import (
        DEFAULT_WEIGHTS,
        FALLBACK_WEIGHTS,
        ATTRIBUTE_INDICATORS,
        DIM_INDICATORS,
        DEFAULT_ENABLED_INDICATORS,
        _NORMALIZE_RANGES,
    )
    return StatusResponse(
        status="ok",
        data={
            "note": "以上为系统建议项；用户可自行勾选参与的案例指标并调整各指标/三维权重，权重内部自动归一化",
            "dim_weights": {
                "default": DEFAULT_WEIGHTS,
                "fallback": FALLBACK_WEIGHTS,
            },
            "dim_indicators": DIM_INDICATORS,
            "attribute_indicators": ATTRIBUTE_INDICATORS,
            "enabled_by_default": DEFAULT_ENABLED_INDICATORS,
            "normalize_ranges": {k: list(v) for k, v in _NORMALIZE_RANGES.items()},
        },
    )
