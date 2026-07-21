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
        force_fallback=req.force_fallback,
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
    """获取当前权重配置"""
    from core.similarity import DEFAULT_WEIGHTS, FALLBACK_WEIGHTS
    return StatusResponse(
        status="ok",
        data={
            "default": DEFAULT_WEIGHTS,
            "fallback": FALLBACK_WEIGHTS,
        },
    )
