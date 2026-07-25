# api/main.py
"""FastAPI 入口 — CBRkit + BIM + CAD Demo.

路由顺序（防止静态路由被动态路由遮蔽）:
    1. 健康检查 / 状态路由
    2. 静态资源（CSS/JS）
    3. 业务 API（cases/retrieval/bim/cad）
    4. SPA 路由（返回 index.html）
    5. catch-all（最后）
"""

from __future__ import annotations

import logging
import sys
from pathlib import Path
from typing import Optional

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse
from fastapi import HTTPException
from fastapi.staticfiles import StaticFiles

# 项目根
_PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))

# 路由模块
from api.routes import cases as cases_route
from api.routes import bim as bim_route
from api.routes import cad as cad_route
from api.routes import retrieval as retrieval_route
from api.routes import ocr as ocr_route
from api.routes import coordinate as coordinate_route
from api.routes import map as map_route
from api.routes import calibration as calibration_route

# 健康检查依赖
from core.bim_extractor import has_ifcopenshell
from core.cad_extractor import has_ezdxf
from core.cad_pdf_converter import has_ezdwg, libredwg_available, oda_available
from core.cbrkit_bridge import check_cbrkit_available
from core.ocr_extractor import has_ocr_service, has_pymupdf

try:
    import shapely  # noqa
    _HAS_SHAPELY = True
except ImportError:
    _HAS_SHAPELY = False

# 路径
_FRONTEND_DIR = _PROJECT_ROOT / "frontend"
_CASES_FILE = _PROJECT_ROOT / "data" / "cases.json"

# 日志
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

# 创建 FastAPI 应用
app = FastAPI(
    title="基于CBR的电子报批管理平台",
    description=(
        "验证 CBRkit 与 BIM(IFC) / CAD(DXF) 数据的共享检索能力，"
        "基于 FreeCAD 开源平台生态。"
    ),
    version="1.0.0",
)

# CORS（开发期允许所有源）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ---------------------------------------------------------------------------
# 1. 健康检查 / 系统状态（优先注册）
# ---------------------------------------------------------------------------

@app.get("/api/health")
async def health():
    """系统健康检查 — 显示当前解析能力"""
    try:
        import json
        with open(_CASES_FILE, "r", encoding="utf-8") as f:
            case_count = len(json.load(f).get("cases", []))
    except Exception:
        case_count = 0

    cbrkit_ok = check_cbrkit_available()
    return {
        "status": "ok",
        "python_version": sys.version.split()[0],
        "cbrkit_available": cbrkit_ok,
        "ifcopenshell_available": has_ifcopenshell(),
        "ezdxf_available": has_ezdxf(),
        "ezdwg_available": has_ezdwg(),
        "libredwg_available": libredwg_available(),
        "shapely_available": _HAS_SHAPELY,
        "case_count": case_count,
        "retrieval_mode": "cbrkit" if cbrkit_ok else "fallback",
        "frontend_available": _FRONTEND_DIR.exists(),
        "project_root": str(_PROJECT_ROOT),
    }


@app.get("/api")
async def api_root():
    """API 根 — 列出所有端点"""
    return {
        "name": "基于CBR的电子报批管理平台",
        "version": "1.0.0",
        "endpoints": {
            "health": "/api/health",
            "cases": "/api/cases",
            "retrieval": {
                "by_case_id": "/api/retrieval/by-case-id",
                "by_manual": "/api/retrieval/by-manual",
                "ab_compare": "/api/retrieval/ab-compare",
                "health": "/api/retrieval/health",
                "weights": "/api/retrieval/weights",
            },
            "bim": {
                "status": "/api/bim/status",
                "upload": "/api/bim/upload",
                "samples": "/api/bim/samples",
                "parse_sample": "/api/bim/parse-sample/{filename}",
            },
            "cad": {
                "status": "/api/cad/status",
                "upload": "/api/cad/upload",
                "samples": "/api/cad/samples",
                "parse_sample": "/api/cad/parse-sample/{filename}",
                "dwg_pdf": "/api/cad/dwg-pdf/{approval_id}?engine=auto",
                "cad_pdf_viewer": "/cad-pdf-viewer",
            },
            "ocr": {
                "status": "/api/ocr/status",
                "parse": "/api/ocr/parse",
                "extract": "/api/ocr/extract",
                "classify": "/api/ocr/classify",
                "ingest": "/api/ocr/ingest",
            },
        },
    }


# ---------------------------------------------------------------------------
# 2. 静态资源（CSS/JS/images，必须先于 catch-all 注册）
# ---------------------------------------------------------------------------

if _FRONTEND_DIR.exists():
    # 注意：用 StaticFiles 挂载，FastAPI 会优先处理 /static/* 路径
    app.mount(
        "/static",
        StaticFiles(directory=str(_FRONTEND_DIR)),
        name="static",
    )


# ---------------------------------------------------------------------------
# 3. 业务 API 路由（/api/* 不会被 catch-all 影响）
# ---------------------------------------------------------------------------

app.include_router(cases_route.router)
app.include_router(retrieval_route.router)
app.include_router(bim_route.router)
app.include_router(cad_route.router)
app.include_router(ocr_route.router)
app.include_router(coordinate_route.router)
app.include_router(map_route.router)
app.include_router(calibration_route.router)


# ---------------------------------------------------------------------------
# 4. SPA 页面路由（返回 index.html）
# ---------------------------------------------------------------------------

@app.get("/", response_class=HTMLResponse)
async def index():
    """主页 — 单页应用"""
    index_path = _FRONTEND_DIR / "index.html"
    if not index_path.exists():
        return HTMLResponse(
            "<h1>Frontend not built</h1>"
            "<p>frontend/index.html not found. Please create it.</p>",
            status_code=404,
        )
    return FileResponse(str(index_path))


@app.get("/casebase", response_class=HTMLResponse)
async def casebase_page():
    """案例库页面 — 返回 SPA（前端会路由到对应视图）"""
    return await index()


@app.get("/retrieve", response_class=HTMLResponse)
async def retrieve_page():
    """检索页面 — 返回 SPA"""
    return await index()

@app.get("/archive", response_class=HTMLResponse)
async def archive_page():
    """历史档案页面 — 返回 SPA"""
    return await index()


@app.get("/about", response_class=HTMLResponse)
async def about_page():
    """关于页面"""
    return await index()


@app.get("/docs-simple", response_class=HTMLResponse)
async def docs_page():
    """简化文档页面"""
    return await index()


# CAD-Viewer 页面（纯浏览器端 DWG 解析渲染）
_CAD_VIEWER_DIR = _FRONTEND_DIR / "cad-viewer"

@app.get("/cad-viewer", response_class=HTMLResponse)
async def cad_viewer_page():
    """CAD-Viewer 纯浏览器端 DWG 图形预览页面"""
    viewer_index = _CAD_VIEWER_DIR / "index.html"
    if not viewer_index.exists():
        return HTMLResponse("<h1>CAD-Viewer not built</h1>", status_code=404)
    return FileResponse(str(viewer_index))


@app.get("/cad-viewer/{rest_of_path:path}")
async def cad_viewer_assets(rest_of_path: str):
    """CAD-Viewer 的静态资源（JS/CSS/workers）"""
    asset_path = _CAD_VIEWER_DIR / rest_of_path
    if asset_path.exists() and asset_path.is_file():
        return FileResponse(str(asset_path))
    # 如果资源不存在，返回 CAD-Viewer 的 index.html（SPA 兼容）
    viewer_index = _CAD_VIEWER_DIR / "index.html"
    if viewer_index.exists():
        return FileResponse(str(viewer_index))
    raise HTTPException(status_code=404, detail="Not found")


# ---------------------------------------------------------------------------
# CAD-PDF-Viewer — 服务端转 PDF + PDF.js 展示（新版，替代浏览器端 WASM 解析）
# ---------------------------------------------------------------------------

_CAD_PDF_VIEWER_DIR = _FRONTEND_DIR / "cad-pdf-viewer"


@app.get("/cad-pdf-viewer", response_class=HTMLResponse)
async def cad_pdf_viewer_page():
    """CAD-PDF-Viewer 页面 — DWG 经服务端转 PDF 后用 PDF.js 展示"""
    viewer_index = _CAD_PDF_VIEWER_DIR / "index.html"
    if not viewer_index.exists():
        return HTMLResponse("<h1>CAD-PDF-Viewer not built</h1>", status_code=404)
    return FileResponse(str(viewer_index))


@app.get("/cad-pdf-viewer/{rest_of_path:path}")
async def cad_pdf_viewer_assets(rest_of_path: str):
    """CAD-PDF-Viewer 的静态资源"""
    asset_path = _CAD_PDF_VIEWER_DIR / rest_of_path
    if asset_path.exists() and asset_path.is_file():
        return FileResponse(str(asset_path))
    viewer_index = _CAD_PDF_VIEWER_DIR / "index.html"
    if viewer_index.exists():
        return FileResponse(str(viewer_index))
    raise HTTPException(status_code=404, detail="Not found")


# ---------------------------------------------------------------------------
# 5. catch-all（最后注册）
# ---------------------------------------------------------------------------

@app.get("/{full_path:path}")
async def catch_all(full_path: str):
    """兜底路由 — 处理前端 SPA 路由（如 /casebase/xxx）和未匹配路径.

    重要: 这个路由放在最后注册，不会遮蔽上面的具体路由.
    """
    # 排除 /api/ 前缀（这些应该由前面的路由处理）
    if full_path.startswith("api"):
        return JSONResponse(
            {"error": "API endpoint not found", "path": full_path},
            status_code=404,
        )
    # 排除 /static/
    if full_path.startswith("static/"):
        # 静态文件找不到时返回 404
        return JSONResponse(
            {"error": "static file not found", "path": full_path},
            status_code=404,
        )
    # 否则返回 SPA（前端路由处理）
    return await index()


# ---------------------------------------------------------------------------
# 启动事件
# ---------------------------------------------------------------------------

@app.on_event("startup")
async def startup_event():
    """启动时打印当前能力摘要"""
    logger.info("=" * 60)
    logger.info("CBRkit + BIM + CAD Demo 启动中...")
    logger.info(f"  Python:        {sys.version.split()[0]}")
    logger.info(f"  CBRkit:        {'✓ available' if check_cbrkit_available() else '✗ fallback mode'}")
    logger.info(f"  IfcOpenShell:  {'✓' if has_ifcopenshell() else '✗ (mock mode)'}")
    logger.info(f"  ezdxf:         {'✓' if has_ezdxf() else '✗ (mock mode)'}")
    logger.info(f"  ezdwg(PDF):    {'✓' if has_ezdwg() else '✗ (未安装)'}")
    logger.info(f"  LibreDWG(PDF): {'✓' if libredwg_available() else '✗ (未安装 dwg2dxf)'}")
    logger.info(f"  ODA(PDF):      {'✓' if oda_available() else '✗ (未安装 ODA File Converter)'}")
    logger.info(f"  Shapely:       {'✓' if _HAS_SHAPELY else '✗'}")
    logger.info(f"  PyMuPDF:       {'✓' if has_pymupdf() else '✗ (PDF 不可用)'}")
    logger.info(f"  OCR Service:   {'✓' if has_ocr_service() else '✗ (mock mode)'}")
    logger.info(f"  Frontend:      {_FRONTEND_DIR}")
    try:
        import json
        with open(_CASES_FILE, "r", encoding="utf-8") as f:
            n = len(json.load(f).get("cases", []))
        logger.info(f"  案例库:        {n} 个案例")
    except Exception:
        logger.warning(f"  案例库:        未加载（{_CASES_FILE}）")
    logger.info("=" * 60)
    logger.info("  → 打开 http://localhost:8000 访问前端")
    logger.info("  → 打开 http://localhost:8000/docs 查看 API 文档")
    logger.info("=" * 60)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "api.main:app",
        host="0.0.0.0",
        port=8000,
        reload=False,
        log_level="info",
    )
