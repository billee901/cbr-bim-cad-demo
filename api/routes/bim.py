# api/routes/bim.py
"""BIM (IFC) 上传与解析路由."""

from __future__ import annotations

import os
import sys
import tempfile
import time
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile

from ..schemas import FileParseResponse, StatusResponse
from .cases import _load_cases, _save_cases

_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from core.bim_extractor import IFCExtractor, has_ifcopenshell, is_ifc_file
from core.case_unifier import unify_bim_result

router = APIRouter(prefix="/api/bim", tags=["bim"])

_UPLOAD_DIR = _PROJECT_ROOT / "data" / "uploads"
_UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


@router.get("/status", response_model=StatusResponse)
async def bim_status():
    """BIM 解析能力检测"""
    return StatusResponse(
        status="ok",
        data={
            "ifcopenshell_available": has_ifcopenshell(),
            "supported_extensions": [".ifc", ".ifczip", ".ifcxml"],
            "fallback_mode": "mock (deterministic by file hash)",
        },
    )


@router.post("/upload", response_model=FileParseResponse)
async def upload_ifc(
    file: UploadFile = File(...),
    case_id: str = None,
    case_name: str = None,
    add_to_casebase: bool = False,
):
    """上传 IFC 文件并解析.

    Args:
        file: IFC 文件
        case_id: 可选案例 ID（不传则自动生成）
        case_name: 可选案例名称
        add_to_casebase: 是否加入案例库（用于后续检索）
    """
    if not file.filename:
        raise HTTPException(status_code=400, detail="filename is required")

    if not is_ifc_file(file.filename):
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type: {file.filename}. Expected .ifc/.ifczip/.ifcxml",
        )

    # 保存到临时文件
    suffix = Path(file.filename).suffix
    tmp_path = _UPLOAD_DIR / f"upload_{int(time.time())}{suffix}"
    with open(tmp_path, "wb") as f:
        content = await file.read()
        f.write(content)

    # 解析
    try:
        extractor = IFCExtractor(str(tmp_path))
        result = extractor.extract()
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"BIM parse failed: {e}",
        )

    # 自动生成 case_id
    if not case_id:
        case_id = f"upload_bim_{int(time.time())}"
    if not case_name:
        case_name = file.filename

    # 统一展平
    case = unify_bim_result(result, case_id=case_id, case_name=case_name)

    # 加入案例库（可选）
    if add_to_casebase:
        cases = _load_cases()
        cases.append(case)
        _save_cases(cases)

    return FileParseResponse(
        status="ok",
        source="bim",
        case_id=case_id,
        parse_mode=result.parse_mode,
        warnings=result.warnings,
        case=case,
    )


@router.get("/samples", response_model=StatusResponse)
async def list_bim_samples():
    """列出 data/samples 中的示例 IFC 文件"""
    samples_dir = _PROJECT_ROOT / "data" / "samples"
    if not samples_dir.exists():
        return StatusResponse(status="ok", data=[])
    files = [
        {"name": f.name, "size_bytes": f.stat().st_size}
        for f in samples_dir.iterdir()
        if f.is_file() and is_ifc_file(f.name)
    ]
    return StatusResponse(status="ok", data=files)


@router.post("/parse-sample/{filename}", response_model=FileParseResponse)
async def parse_sample(filename: str, add_to_casebase: bool = False):
    """解析 data/samples 中的示例 IFC 文件"""
    samples_dir = _PROJECT_ROOT / "data" / "samples"
    file_path = samples_dir / filename
    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail=f"Sample not found: {filename}",
        )
    if not is_ifc_file(filename):
        raise HTTPException(
            status_code=400,
            detail=f"Not an IFC file: {filename}",
        )

    try:
        extractor = IFCExtractor(str(file_path))
        result = extractor.extract()
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"BIM parse failed: {e}",
        )

    case_id = f"sample_{Path(filename).stem}"
    case = unify_bim_result(result, case_id=case_id, case_name=filename)

    if add_to_casebase:
        cases = _load_cases()
        # 移除已有的相同 ID（保证幂等）
        cases = [c for c in cases if c.get("case_id") != case_id]
        cases.append(case)
        _save_cases(cases)

    return FileParseResponse(
        status="ok",
        source="bim",
        case_id=case_id,
        parse_mode=result.parse_mode,
        warnings=result.warnings,
        case=case,
    )
