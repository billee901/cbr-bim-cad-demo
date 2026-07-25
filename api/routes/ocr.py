# api/routes/ocr.py
"""
OCR 档案解析路由.

端点:
    - GET  /api/ocr/status          — OCR 服务状态
    - POST /api/ocr/parse           — 上传文件 → OCR 提取 markdown 文本
    - POST /api/ocr/extract         — 从 markdown 抽取结构化属性
    - POST /api/ocr/classify        — 自动判断 source（bim/cad/manual）
    - POST /api/ocr/ingest          — 一键流程：上传 → OCR → 抽取 → 分类 → 入库
    - GET  /api/ocr/archives/{name} — 下载已上传的档案文件
"""

from __future__ import annotations

import json
import os
import shutil
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse, FileResponse

from ..schemas import StatusResponse
from core.ocr_extractor import (
    OCRExtractor,
    has_ocr_service,
    has_pymupdf,
    is_archive_file,
    is_pdf_file,
    is_image_file,
)
from core.archive_parser import ArchiveParser
from core.archive_classifier import ArchiveClassifier, suggest_graphical_assets
from core.case_unifier import unify_manual_case, _normalize_attributes

router = APIRouter(prefix="/api/ocr", tags=["ocr"])

# 项目根目录
_PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
# 档案存储目录
_ARCHIVES_DIR = _PROJECT_ROOT / "data" / "archives"
_ARCHIVES_DIR.mkdir(parents=True, exist_ok=True)
# 离线示例档案（无需真实 OCR 即可演示入库流程）
_SAMPLES_DIR = _PROJECT_ROOT / "data" / "samples"
_SAMPLES_DIR.mkdir(parents=True, exist_ok=True)
# 案例库文件
_CASES_FILE = _PROJECT_ROOT / "data" / "cases.json"


# ---------------------------------------------------------------------------
# 状态查询
# ---------------------------------------------------------------------------

@router.get("/status", response_model=StatusResponse)
async def ocr_status():
    """OCR 服务状态（供前端显示能力）."""
    return StatusResponse(
        status="ok",
        data={
            "ocr_available": has_ocr_service(),
            "pymupdf_available": has_pymupdf(),
            "ocr_service_url": os.environ.get(
                "OCR_SERVICE_URL", "http://localhost:10000"
            ),
            "ocr_model": os.environ.get("OCR_MODEL", "Unlimited-OCR"),
            "archives_dir": str(_ARCHIVES_DIR),
            "archive_count": len(list(_ARCHIVES_DIR.glob("*"))),
        },
    )


# ---------------------------------------------------------------------------
# OCR 解析
# ---------------------------------------------------------------------------

@router.post("/parse", response_model=StatusResponse)
async def parse_archive(file: UploadFile = File(...)):
    """上传档案文件 → OCR 提取 markdown 文本.

    支持:
        - PDF（扫描/电子，多页）
        - 图片（JPG/PNG/WEBP/BMP/TIFF）

    返回:
        - markdown_text: OCR 输出的 markdown 文本
        - file_hash: 文件哈希
        - parse_mode: real / mock
        - page_count: 页数
    """
    if not file.filename:
        raise HTTPException(status_code=400, detail="文件名不能为空")

    if not is_archive_file(file.filename):
        raise HTTPException(
            status_code=400,
            detail=f"不支持的文件类型: {file.filename}。支持 PDF 和图片（JPG/PNG/WEBP/BMP/TIFF）",
        )

    # 保存上传文件
    save_path = _ARCHIVES_DIR / file.filename
    with open(save_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    # OCR 提取
    try:
        extractor = OCRExtractor(str(save_path))
        result = extractor.extract()
        return StatusResponse(
            status="ok",
            data={
                "filename": file.filename,
                "file_path": str(save_path),
                "file_hash": result.file_hash,
                "file_type": result.file_type,
                "page_count": result.page_count,
                "markdown_text": result.markdown_text,
                "pages_markdown": result.pages_markdown,
                "parse_mode": result.parse_mode,
                "ocr_service_url": result.ocr_service_url,
                "warnings": result.warnings,
            },
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"OCR 提取失败: {e}")


# ---------------------------------------------------------------------------
# 属性抽取
# ---------------------------------------------------------------------------

@router.post("/extract", response_model=StatusResponse)
async def extract_attributes(payload: Dict[str, Any]):
    """从 markdown 文本抽取结构化属性.

    请求体:
        {
            "markdown": "...",  # OCR 输出的 markdown 文本
        }

    返回:
        - attribute_value: 经济技术指标
        - bim_elements: BIM 构件信息（可选）
        - cad_indicators: CAD 图层信息（可选）
        - project_name: 项目名称
        - archive_id: 档案编号
    """
    markdown = payload.get("markdown")
    if not markdown:
        raise HTTPException(status_code=400, detail="markdown 字段不能为空")

    try:
        parser = ArchiveParser(markdown)
        result = parser.parse()
        return StatusResponse(
            status="ok",
            data=result.to_dict(),
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"属性抽取失败: {e}")


# ---------------------------------------------------------------------------
# 档案分类
# ---------------------------------------------------------------------------

@router.post("/classify", response_model=StatusResponse)
async def classify_archive(payload: Dict[str, Any]):
    """自动判断档案 source（bim/cad/manual）.

    请求体:
        {
            "markdown": "...",
            "bim_elements": {...},  # 可选
            "cad_indicators": {...}  # 可选
        }

    返回:
        - source: "bim" / "cad" / "manual"
        - graphical_assets: 图形资产建议
    """
    markdown = payload.get("markdown", "")
    bim_elements = payload.get("bim_elements")
    cad_indicators = payload.get("cad_indicators")

    try:
        classifier = ArchiveClassifier(markdown, bim_elements, cad_indicators)
        source = classifier.classify()
        graphical = suggest_graphical_assets(source, bim_elements, cad_indicators)
        return StatusResponse(
            status="ok",
            data={
                "source": source,
                "graphical_assets": graphical,
            },
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"分类失败: {e}")


# ---------------------------------------------------------------------------
# 一键入库
# ---------------------------------------------------------------------------

@router.post("/ingest", response_model=StatusResponse)
async def ingest_archive(file: UploadFile = File(...)):
    """一键流程：上传 → OCR → 抽取属性 → 自动分类 → 加入案例库.

    返回新增的 case 完整内容（含 case_id）.
    """
    if not file.filename:
        raise HTTPException(status_code=400, detail="文件名不能为空")

    if not is_archive_file(file.filename):
        raise HTTPException(
            status_code=400,
            detail=f"不支持的文件类型: {file.filename}",
        )

    # 1. 保存文件
    save_path = _ARCHIVES_DIR / file.filename
    with open(save_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    try:
        # 2. OCR 提取
        extractor = OCRExtractor(str(save_path))
        ocr_result = extractor.extract()

        # 3. 属性抽取
        parser = ArchiveParser(ocr_result.markdown_text)
        parse_result = parser.parse()

        # 4. 自动分类
        classifier = ArchiveClassifier(
            ocr_result.markdown_text,
            parse_result.bim_elements,
            parse_result.cad_indicators,
        )
        source = classifier.classify()
        graphical = suggest_graphical_assets(
            source,
            parse_result.bim_elements,
            parse_result.cad_indicators,
        )

        # 5. 生成 case_id（避免冲突）
        case_id = _generate_case_id(source)

        # 6. 构建 case 字典
        attr = parse_result.attribute_value
        case_name = parse_result.project_name or f"档案案例 {file.filename}"

        # 用 unify_manual_case 构建基础结构，再覆盖 source/bim/cad/meta
        case = unify_manual_case(
            case_id=case_id,
            case_name=case_name,
            plot_ratio=attr.get("plot_ratio", 0.5),
            building_density=attr.get("building_density", 0.5),
            green_ratio=attr.get("green_ratio", 0.5),
            total_floor_area_m2=attr.get("total_floor_area_m2", 0.5),
            height_m=attr.get("height_m", 0.5),
            storeys=attr.get("storeys", 1),
            building_count=attr.get("building_count", 1),
            source=source,
        )

        # 覆盖来源相关字段
        case["bim_elements"] = parse_result.bim_elements
        case["cad_indicators"] = parse_result.cad_indicators
        case["meta"] = {
            "parse_mode": ocr_result.parse_mode,
            "file_hash": ocr_result.file_hash[:16] if ocr_result.file_hash else "",
            "archive_filename": file.filename,
            "archive_id": parse_result.archive_id,
            "project_name": parse_result.project_name,
            "ocr_service_url": ocr_result.ocr_service_url,
            "page_count": ocr_result.page_count,
            "warnings": ocr_result.warnings + parse_result.warnings,
            "graphical_assets": graphical,
        }

        # 7. 写入案例库
        cases = _load_cases()
        cases.append(case)
        _save_cases(cases)

        return StatusResponse(
            status="ok",
            data={
                "case": case,
                "graphical_assets": graphical,
                "total_cases": len(cases),
            },
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"入库失败: {e}")


# ---------------------------------------------------------------------------
# 档案文件下载
# ---------------------------------------------------------------------------

@router.get("/archives/{filename}")
async def get_archive(filename: str):
    """下载已上传的档案文件；上传目录缺失时回退到 samples。"""
    file_path = _ARCHIVES_DIR / filename
    if not file_path.exists():
        sample_path = _SAMPLES_DIR / filename
        if sample_path.exists():
            return FileResponse(
                path=str(sample_path),
                filename=filename,
                media_type="application/octet-stream",
            )
        raise HTTPException(status_code=404, detail=f"档案不存在: {filename}")

    return FileResponse(
        path=str(file_path),
        filename=filename,
        media_type="application/octet-stream",
    )


@router.get("/samples", response_model=StatusResponse)
async def list_samples():
    """列出离线示例档案（无需真实 OCR 即可演示入库流程）。"""
    names = sorted(
        p.name
        for p in _SAMPLES_DIR.iterdir()
        if p.suffix.lower() in (".txt", ".md", ".markdown")
    ) if _SAMPLES_DIR.exists() else []
    return StatusResponse(status="ok", data={"samples": names})


@router.get("/samples/{filename}")
async def get_sample(filename: str):
    """获取离线示例档案内容（供前端「示例档案」按钮使用）。"""
    sample_path = _SAMPLES_DIR / filename
    if not sample_path.exists():
        raise HTTPException(status_code=404, detail=f"示例档案不存在: {filename}")
    return FileResponse(
        path=str(sample_path),
        filename=filename,
        media_type="application/octet-stream",
    )


# ---------------------------------------------------------------------------
# 内部辅助
# ---------------------------------------------------------------------------

def _load_cases() -> List[dict]:
    """加载案例库（与 cases.py 对齐）."""
    if not _CASES_FILE.exists():
        return []
    with open(_CASES_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data.get("cases", [])


def _save_cases(cases: List[dict]) -> None:
    """保存案例库（与 cases.py 对齐）."""
    with open(_CASES_FILE, "w", encoding="utf-8") as f:
        json.dump(
            {"version": "1.0.0", "cases": cases},
            f, ensure_ascii=False, indent=2,
        )


def _generate_case_id(source: str) -> str:
    """生成不冲突的 case_id.

    格式: case_archive_{source}_{timestamp_short}
    """
    timestamp = int(time.time()) % 100000  # 取后 5 位
    return f"case_archive_{source}_{timestamp}"
