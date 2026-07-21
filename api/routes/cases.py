# api/routes/cases.py
"""案例库 CRUD 路由."""

from __future__ import annotations

import json
from pathlib import Path
from typing import List

from fastapi import APIRouter, HTTPException

from ..schemas import CaseBrief, StatusResponse

router = APIRouter(prefix="/api/cases", tags=["cases"])

# 案例库文件路径
_CASES_FILE = (
    Path(__file__).resolve().parent.parent.parent / "data" / "cases.json"
)


def _load_cases() -> List[dict]:
    """加载内置案例库"""
    if not _CASES_FILE.exists():
        return []
    with open(_CASES_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data.get("cases", [])


def _save_cases(cases: List[dict]) -> None:
    """保存案例库（用于运行时新增案例）"""
    with open(_CASES_FILE, "w", encoding="utf-8") as f:
        json.dump(
            {"version": "1.0.0", "cases": cases},
            f, ensure_ascii=False, indent=2,
        )


@router.get("", response_model=StatusResponse)
@router.get("/", response_model=StatusResponse, include_in_schema=False)
async def list_cases():
    """列出所有案例（简略信息）"""
    cases = _load_cases()
    briefs = []
    for c in cases:
        bim = c.get("bim_elements")
        cad = c.get("cad_indicators")
        briefs.append(CaseBrief(
            case_id=c["case_id"],
            case_name=c.get("case_name", c["case_id"]),
            source=c.get("source", "unknown"),
            attribute_value=c.get("attribute_value", {}),
            has_bim=bim is not None,
            has_cad=cad is not None,
            bim_elements_count=bim.get("total_elements") if bim else None,
            cad_completeness=cad.get("data_completeness") if cad else None,
            meta=c.get("meta", {}),
        ).model_dump())
    return StatusResponse(status="ok", data=briefs)


@router.get("/{case_id}", response_model=StatusResponse)
async def get_case(case_id: str):
    """获取单个案例详情"""
    cases = _load_cases()
    for c in cases:
        if c["case_id"] == case_id:
            return StatusResponse(status="ok", data=c)
    raise HTTPException(status_code=404, detail=f"Case not found: {case_id}")


@router.get("/{case_id}/bim", response_model=StatusResponse)
async def get_case_bim(case_id: str):
    """获取案例的 BIM 元素明细"""
    cases = _load_cases()
    for c in cases:
        if c["case_id"] == case_id:
            bim = c.get("bim_elements")
            if bim is None:
                raise HTTPException(
                    status_code=404,
                    detail=f"Case {case_id} is not a BIM source case",
                )
            return StatusResponse(status="ok", data=bim)
    raise HTTPException(status_code=404, detail=f"Case not found: {case_id}")


@router.get("/{case_id}/cad", response_model=StatusResponse)
async def get_case_cad(case_id: str):
    """获取案例的 CAD 图层明细"""
    cases = _load_cases()
    for c in cases:
        if c["case_id"] == case_id:
            cad = c.get("cad_indicators")
            if cad is None:
                raise HTTPException(
                    status_code=404,
                    detail=f"Case {case_id} is not a CAD source case",
                )
            return StatusResponse(status="ok", data=cad)
    raise HTTPException(status_code=404, detail=f"Case not found: {case_id}")


@router.post("", response_model=StatusResponse)
async def add_case(case: dict):
    """新增案例（用于运行时扩展）"""
    cases = _load_cases()
    if not case.get("case_id"):
        raise HTTPException(status_code=400, detail="case_id is required")
    # 检查 ID 冲突
    if any(c["case_id"] == case["case_id"] for c in cases):
        raise HTTPException(
            status_code=409,
            detail=f"Case ID conflict: {case['case_id']}",
        )
    cases.append(case)
    _save_cases(cases)
    return StatusResponse(
        status="ok",
        data={"case_id": case["case_id"], "total_cases": len(cases)},
    )


@router.delete("/{case_id}", response_model=StatusResponse)
async def delete_case(case_id: str):
    """删除案例"""
    cases = _load_cases()
    new_cases = [c for c in cases if c["case_id"] != case_id]
    if len(new_cases) == len(cases):
        raise HTTPException(status_code=404, detail=f"Case not found: {case_id}")
    _save_cases(new_cases)
    return StatusResponse(
        status="ok",
        data={"deleted": case_id, "remaining": len(new_cases)},
    )
