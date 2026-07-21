# api/routes/cad.py
"""CAD (DXF) 上传与解析路由."""

from __future__ import annotations

import sys
import time
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import HTMLResponse, JSONResponse

from ..schemas import FileParseResponse, StatusResponse
from .cases import _load_cases, _save_cases

_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from core.cad_extractor import CADExtractor, has_ezdxf, is_dxf_file
from core.cad_svg_renderer import has_svg_capability, render_dxf_to_svg
from core.case_unifier import unify_cad_result

router = APIRouter(prefix="/api/cad", tags=["cad"])

_UPLOAD_DIR = _PROJECT_ROOT / "data" / "uploads"
_UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
_SAMPLES_DIR = _PROJECT_ROOT / "data" / "samples"


@router.get("/status", response_model=StatusResponse)
async def cad_status():
    """CAD 解析能力检测"""
    return StatusResponse(
        status="ok",
        data={
            "ezdxf_available": has_ezdxf(),
            "supported_extensions": [".dxf", ".dwg"],
            "note": "DWG 需要 ODA File Converter 转换为 DXF（Demo 仅支持 DXF）",
            "fallback_mode": "mock (deterministic by file hash)",
        },
    )


@router.post("/upload", response_model=FileParseResponse)
async def upload_dxf(
    file: UploadFile = File(...),
    case_id: str = None,
    case_name: str = None,
    add_to_casebase: bool = False,
):
    """上传 DXF 文件并解析."""
    if not file.filename:
        raise HTTPException(status_code=400, detail="filename is required")

    if not is_dxf_file(file.filename):
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type: {file.filename}. Expected .dxf",
        )

    suffix = Path(file.filename).suffix
    tmp_path = _UPLOAD_DIR / f"upload_{int(time.time())}{suffix}"
    with open(tmp_path, "wb") as f:
        content = await file.read()
        f.write(content)

    try:
        extractor = CADExtractor(str(tmp_path))
        result = extractor.extract()
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"CAD parse failed: {e}",
        )

    if not case_id:
        case_id = f"upload_cad_{int(time.time())}"
    if not case_name:
        case_name = file.filename

    case = unify_cad_result(result, case_id=case_id, case_name=case_name)

    if add_to_casebase:
        cases = _load_cases()
        cases.append(case)
        _save_cases(cases)

    return FileParseResponse(
        status="ok",
        source="cad",
        case_id=case_id,
        parse_mode=result.parse_mode,
        warnings=result.warnings,
        case=case,
    )


# ---------------------------------------------------------------------------
# 图形预览 — DXF → SVG
# ---------------------------------------------------------------------------

@router.get("/preview/{filename}")
async def preview_dxf(filename: str):
    """渲染示例 DXF 文件为 SVG（HTML 响应）.

    路径参数 filename 对应 data/samples/ 下的文件名。
    """
    if not is_dxf_file(filename):
        raise HTTPException(status_code=400, detail=f"Not a DXF file: {filename}")
    file_path = _SAMPLES_DIR / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail=f"Sample not found: {filename}")
    if not has_svg_capability():
        raise HTTPException(status_code=503, detail="ezdxf not installed")
    svg = render_dxf_to_svg(str(file_path))
    return HTMLResponse(content=svg)


@router.post("/preview-upload")
async def preview_uploaded_dxf(file: UploadFile = File(...)):
    """上传 DXF 文件 → SVG（用于上传案例的图形预览）."""
    if not file.filename or not is_dxf_file(file.filename):
        raise HTTPException(status_code=400, detail="Unsupported file type. Expected .dxf")
    suffix = Path(file.filename).suffix
    tmp_path = _UPLOAD_DIR / f"preview_{int(time.time())}{suffix}"
    with open(tmp_path, "wb") as f:
        content = await file.read()
        f.write(content)
    if not has_svg_capability():
        raise HTTPException(status_code=503, detail="ezdxf not installed")
    svg = render_dxf_to_svg(str(tmp_path))
    return HTMLResponse(content=svg)


@router.get("/preview-by-case/{case_id}")
async def preview_by_case(case_id: str):
    """根据案例 ID 查找对应的 DXF 文件并渲染 SVG.

    优先在 data/samples/ 查找匹配的示例文件；
    若案例 meta 中有 source_file 字段，按该字段查找。
    """
    cases = _load_cases()
    case = next((c for c in cases if c.get("case_id") == case_id), None)
    if not case:
        raise HTTPException(status_code=404, detail=f"Case not found: {case_id}")
    if case.get("source") != "cad":
        raise HTTPException(status_code=400, detail=f"Case {case_id} is not a CAD case")

    # 1. 优先用 meta.source_file
    source_file = (case.get("meta") or {}).get("source_file")
    if source_file:
        candidate = _SAMPLES_DIR / source_file
        if candidate.exists():
            svg = render_dxf_to_svg(str(candidate))
            return HTMLResponse(content=svg)
        # 也尝试 uploads 目录
        candidate = _UPLOAD_DIR / source_file
        if candidate.exists():
            svg = render_dxf_to_svg(str(candidate))
            return HTMLResponse(content=svg)

    # 2. 根据案例 ID 推断文件名
    id_to_file = {
        "case_cad_001": "sample_cad_residential.dxf",
        "case_cad_002": "sample_cad_school.dxf",
        "case_cad_003": "sample_cad_hospital.dxf",
    }
    filename = id_to_file.get(case_id)
    if filename:
        file_path = _SAMPLES_DIR / filename
        if file_path.exists():
            svg = render_dxf_to_svg(str(file_path))
            return HTMLResponse(content=svg)

    raise HTTPException(
        status_code=404,
        detail=f"No DXF file associated with case {case_id}. "
               f"Hint: set meta.source_file or use one of: {list(id_to_file.values())}",
    )


@router.get("/preview-info/{filename}")
async def preview_info(filename: str):
    """返回 DXF 文件的预览元信息（不返回 SVG 本体）."""
    if not is_dxf_file(filename):
        raise HTTPException(status_code=400, detail=f"Not a DXF file: {filename}")
    file_path = _SAMPLES_DIR / filename
    if not file_path.exists():
        raise HTTPException(status_code=404, detail=f"Sample not found: {filename}")
    return JSONResponse({
        "status": "ok",
        "filename": filename,
        "size_bytes": file_path.stat().st_size,
        "svg_available": has_svg_capability(),
    })


@router.get("/samples", response_model=StatusResponse)
async def list_cad_samples():
    """列出 data/samples 中的示例 DXF 文件"""
    samples_dir = _PROJECT_ROOT / "data" / "samples"
    if not samples_dir.exists():
        return StatusResponse(status="ok", data=[])
    files = [
        {"name": f.name, "size_bytes": f.stat().st_size}
        for f in samples_dir.iterdir()
        if f.is_file() and is_dxf_file(f.name)
    ]
    return StatusResponse(status="ok", data=files)


@router.post("/parse-sample/{filename}", response_model=FileParseResponse)
async def parse_sample(filename: str, add_to_casebase: bool = False):
    """解析 data/samples 中的示例 DXF 文件"""
    samples_dir = _PROJECT_ROOT / "data" / "samples"
    file_path = samples_dir / filename
    if not file_path.exists():
        raise HTTPException(
            status_code=404,
            detail=f"Sample not found: {filename}",
        )
    if not is_dxf_file(filename):
        raise HTTPException(
            status_code=400,
            detail=f"Not a DXF file: {filename}",
        )

    try:
        extractor = CADExtractor(str(file_path))
        result = extractor.extract()
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"CAD parse failed: {e}",
        )

    case_id = f"sample_{Path(filename).stem}"
    case = unify_cad_result(result, case_id=case_id, case_name=filename)

    if add_to_casebase:
        cases = _load_cases()
        cases = [c for c in cases if c.get("case_id") != case_id]
        cases.append(case)
        _save_cases(cases)

    return FileParseResponse(
        status="ok",
        source="cad",
        case_id=case_id,
        parse_mode=result.parse_mode,
        warnings=result.warnings,
        case=case,
    )
