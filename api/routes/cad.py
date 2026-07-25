# api/routes/cad.py
"""CAD (DXF) 上传与解析路由."""

from __future__ import annotations

import sys
import time
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, Response

from ..schemas import FileParseResponse, StatusResponse
from .cases import _load_cases, _save_cases

_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

from core.cad_extractor import CADExtractor, has_ezdxf, is_dxf_file
from core.cad_svg_renderer import has_svg_capability, render_dxf_to_svg
from core.case_unifier import unify_cad_result
from core.cad_pdf_converter import (
    convert_dwg_to_pdf_cached,
    has_ezdwg,
    libredwg_available,
    oda_available,
)

router = APIRouter(prefix="/api/cad", tags=["cad"])

_UPLOAD_DIR = _PROJECT_ROOT / "data" / "uploads"
_UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
_SAMPLES_DIR = _PROJECT_ROOT / "data" / "samples"
_DWG_DIR = Path("/Users/openclaw/Desktop/电子报批案件（广东省建筑设计研究院）")


@router.get("/status", response_model=StatusResponse)
async def cad_status():
    """CAD 解析能力检测"""
    return StatusResponse(
        status="ok",
        data={
            "ezdxf_available": has_ezdxf(),
            "supported_extensions": [".dxf", ".dwg"],
            "dwg_to_pdf": {
                "oda_engine": oda_available(),
                "ezdwg_engine": has_ezdwg(),
                "libredwg_engine": libredwg_available(),
                "default_engine": "auto (ODA 优先, 失败回退 ezdwg→libredwg)",
            },
            "note": "DWG 现已支持服务端直转 PDF：GET /api/cad/dwg-pdf/{approval_id}，前端用 PDF.js 展示",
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
# DWG 文件下载 — 供前端 CAD-Viewer 在浏览器端直接解析
# ---------------------------------------------------------------------------

def _resolve_dwg_path(approval_id: str) -> Path:
    """按审批号定位 DWG 文件：精确匹配优先，其次文件名包含审批号的变体。"""
    # 尝试精确匹配
    dwg_path = _DWG_DIR / f"{approval_id}.dwg"
    if dwg_path.exists():
        return dwg_path

    # 也尝试在文件名前补零的变体
    for f in _DWG_DIR.iterdir():
        if f.suffix.lower() == ".dwg" and approval_id in f.stem:
            return f

    raise HTTPException(
        status_code=404,
        detail=f"DWG file not found for approval_id: {approval_id}",
    )


@router.get("/dwg-file/{approval_id}")
async def get_dwg_file(approval_id: str):
    """返回原始 DWG 文件，供前端 CAD-Viewer 在浏览器端直接解析和渲染.

    备注：该端点保留以兼容旧版浏览器端查看器；新版请改用 /dwg-pdf/{id}
    由服务端转换后返回 PDF，前端用 PDF.js 展示（图纸更清晰）。
    """
    dwg_path = _resolve_dwg_path(approval_id)
    return FileResponse(
        str(dwg_path),
        media_type="application/octet-stream",
        filename=f"{approval_id}.dwg",
        headers={
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "GET, OPTIONS",
            "Access-Control-Allow-Headers": "*",
        },
    )


# ---------------------------------------------------------------------------
# DWG → PDF — 服务端转换，供 PDF.js 展示（解决浏览器端渲染看不清的问题）
# ---------------------------------------------------------------------------

@router.get("/dwg-pdf/{approval_id}")
async def get_dwg_pdf(
    approval_id: str,
    engine: str = "auto",
    force: bool = False,
    info: bool = False,
):
    """把 DWG 在服务端转换为 PDF 后返回，前端用 PDF.js 展示。

    - engine: auto(默认, ezdwg 优先失败回退 libredwg) | ezdwg | libredwg
    - force: 忽略缓存强制重新转换
    - info:  返回 JSON 元信息（引擎/页数/字节数）而非 PDF 本体，便于调试
    """
    dwg_path = _resolve_dwg_path(approval_id)
    try:
        pdf_bytes, used_engine, meta, from_cache = convert_dwg_to_pdf_cached(
            str(dwg_path), engine=engine, force=force
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"DWG→PDF 转换失败: {e}")

    if info:
        return JSONResponse(
            {
                "status": "ok",
                "approval_id": approval_id,
                "engine": used_engine,
                "requested_engine": engine,
                "pages": meta.get("pages"),
                "size_bytes": meta.get("size_bytes"),
                "from_cache": from_cache,
            }
        )

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'inline; filename="{approval_id}.pdf"',
            "Access-Control-Allow-Origin": "*",
            "X-Pdf-Engine": used_engine,
            "X-Pdf-Pages": str(meta.get("pages", "")),
        },
    )


@router.get("/dwg-file-by-case/{case_id}")
async def get_dwg_file_by_case(case_id: str):
    """根据案例 ID 查找对应 DWG 文件"""
    cases = _load_cases()
    case = next((c for c in cases if c.get("case_id") == case_id), None)
    if not case:
        raise HTTPException(status_code=404, detail=f"Case not found: {case_id}")

    approval_id = (case.get("meta") or {}).get("电子报批号")
    if not approval_id:
        # 从 case_id 提取
        approval_id = case_id.replace("case_cad_", "")

    return await get_dwg_file(approval_id)


@router.get("/dwg-list")
async def list_dwg_files():
    """列出所有可用 DWG 文件（供 CAD-Viewer 侧边栏使用）"""
    if not _DWG_DIR.exists():
        raise HTTPException(status_code=404, detail="DWG directory not found")

    files = []
    for f in sorted(_DWG_DIR.iterdir()):
        if f.suffix.lower() == ".dwg":
            approval_id = f.stem
            # 查找对应的案例
            cases = _load_cases()
            case = next(
                (c for c in cases if (c.get("meta") or {}).get("电子报批号") == approval_id),
                None,
            )
            files.append({
                "approval_id": approval_id,
                "filename": f.name,
                "size_bytes": f.stat().st_size,
                "case_name": (case or {}).get("case_name", ""),
                "case_id": (case or {}).get("case_id", ""),
                "plot_ratio": (case or {}).get("plot_ratio"),
            })
    return {"status": "ok", "data": files, "total": len(files)}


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
    """根据案例 ID 查找对应的 DWG/DXF 文件并渲染 SVG.

    优先检查 SVG 缓存（由 batch_dwg_to_svg.py 生成）；
    其次在 data/samples/ 查找匹配的示例文件；
    若案例 meta 中有 source_file 字段，按该字段查找。
    """
    cases = _load_cases()
    case = next((c for c in cases if c.get("case_id") == case_id), None)
    if not case:
        raise HTTPException(status_code=404, detail=f"Case not found: {case_id}")
    if case.get("source") != "cad":
        raise HTTPException(status_code=400, detail=f"Case {case_id} is not a CAD case")

    # 0. 优先检查 SVG 缓存（由 batch_dwg_to_svg.py 批量生成）
    approval_id = (case.get("meta") or {}).get("电子报批号") or case_id.replace("case_cad_", "")
    svg_cache_path = _PROJECT_ROOT / "data" / "svg_cache" / f"{approval_id}.svg"
    if svg_cache_path.exists():
        with open(svg_cache_path, "r", encoding="utf-8") as f:
            svg_content = f.read()
        return HTMLResponse(content=svg_content)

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
