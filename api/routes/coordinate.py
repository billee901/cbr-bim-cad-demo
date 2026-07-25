# api/routes/coordinate.py
"""坐标系统 API 路由 — 查询/转换/切换.

支持:
    - 列出所有支持的坐标系
    - 单点坐标转换
    - 批量点坐标转换
    - 多边形坐标转换
    - 案例坐标转换（切换显示坐标系）
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from ..schemas import StatusResponse

router = APIRouter(prefix="/api/coordinate", tags=["coordinate"])

# ---- 导入核心模块（延迟，避免启动时 import 失败） ----

_HAS_PYPROJ = False
_coord_module = None


def _get_coord():
    global _coord_module, _HAS_PYPROJ
    if _coord_module is None:
        try:
            from core.coordinate import (
                CoordinateTransformer,
                list_supported_crs,
                get_default_crs_id,
            )
            _coord_module = {
                "transformer": CoordinateTransformer(),
                "list_crs": list_supported_crs,
                "default_id": get_default_crs_id,
            }
            _HAS_PYPROJ = True
        except ImportError:
            _HAS_PYPROJ = False
    return _coord_module


# ---- 请求模型 ----


class PointTransformRequest(BaseModel):
    """单点转换请求"""
    x: float
    y: float
    source_crs: str = "guangzhou"
    target_crs: str = "xian80"


class PointsTransformRequest(BaseModel):
    """批量点转换请求"""
    points: List[Tuple[float, float]]
    source_crs: str = "guangzhou"
    target_crs: str = "xian80"


class PolygonTransformRequest(BaseModel):
    """多边形转换请求"""
    polygon: List[Tuple[float, float]]
    source_crs: str = "guangzhou"
    target_crs: str = "xian80"


class CaseCrsSwitchRequest(BaseModel):
    """案例坐标系切换请求"""
    case_id: str
    target_crs: str = "xian80"


# ---- 路由 ----


@router.get("/systems", response_model=StatusResponse)
async def list_systems():
    """列出所有支持的坐标系"""
    coord = _get_coord()
    if not coord:
        return StatusResponse(status="error", message="坐标系统模块不可用（缺少 pyproj）")
    return StatusResponse(status="ok", data={
        "systems": coord["list_crs"](),
        "default": coord["default_id"](),
    })


@router.post("/transform/point", response_model=StatusResponse)
async def transform_point(req: PointTransformRequest):
    """转换单个点坐标"""
    coord = _get_coord()
    if not coord:
        raise HTTPException(status_code=503, detail="坐标系统模块不可用（缺少 pyproj）")
    try:
        x2, y2 = coord["transformer"].transform_point(
            req.x, req.y, req.source_crs, req.target_crs
        )
        return StatusResponse(status="ok", data={
            "source_crs": req.source_crs,
            "target_crs": req.target_crs,
            "input": {"x": req.x, "y": req.y},
            "output": {"x": round(x2, 6), "y": round(y2, 6)},
        })
    except KeyError as e:
        raise HTTPException(status_code=400, detail=f"不支持的坐标系: {e}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"坐标转换失败: {str(e)}")


@router.post("/transform/points", response_model=StatusResponse)
async def transform_points(req: PointsTransformRequest):
    """批量转换点坐标"""
    coord = _get_coord()
    if not coord:
        raise HTTPException(status_code=503, detail="坐标系统模块不可用（缺少 pyproj）")
    if len(req.points) > 10000:
        raise HTTPException(status_code=400, detail="单次最多转换 10000 个点")
    try:
        transformed = coord["transformer"].transform_points(
            req.points, req.source_crs, req.target_crs
        )
        return StatusResponse(status="ok", data={
            "source_crs": req.source_crs,
            "target_crs": req.target_crs,
            "count": len(transformed),
            "points": [(round(x, 6), round(y, 6)) for x, y in transformed],
        })
    except KeyError as e:
        raise HTTPException(status_code=400, detail=f"不支持的坐标系: {e}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"坐标转换失败: {str(e)}")


@router.post("/transform/polygon", response_model=StatusResponse)
async def transform_polygon(req: PolygonTransformRequest):
    """转换多边形坐标"""
    coord = _get_coord()
    if not coord:
        raise HTTPException(status_code=503, detail="坐标系统模块不可用（缺少 pyproj）")
    if len(req.polygon) < 3:
        raise HTTPException(status_code=400, detail="多边形至少需要 3 个点")
    try:
        transformed = coord["transformer"].transform_polygon(
            req.polygon, req.source_crs, req.target_crs
        )
        return StatusResponse(status="ok", data={
            "source_crs": req.source_crs,
            "target_crs": req.target_crs,
            "polygon": [(round(x, 6), round(y, 6)) for x, y in transformed],
        })
    except KeyError as e:
        raise HTTPException(status_code=400, detail=f"不支持的坐标系: {e}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"坐标转换失败: {str(e)}")


# 案例库文件路径
_CASES_FILE = (
    Path(__file__).resolve().parent.parent.parent / "data" / "cases.json"
)


@router.post("/switch-case", response_model=StatusResponse)
async def switch_case_crs(req: CaseCrsSwitchRequest):
    """切换单个案例的坐标系（返回转换后的案例数据）"""
    coord = _get_coord()
    if not coord:
        raise HTTPException(status_code=503, detail="坐标系统模块不可用（缺少 pyproj）")

    # 加载案例
    if not _CASES_FILE.exists():
        raise HTTPException(status_code=500, detail="案例库文件未找到")
    try:
        with open(_CASES_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"案例库加载失败: {e}")

    cases = data.get("cases", [])
    target = None
    for c in cases:
        if c.get("case_id") == req.case_id:
            target = c
            break
    if target is None:
        raise HTTPException(status_code=404, detail=f"案例未找到: {req.case_id}")

    # 转换坐标
    try:
        transformed = coord["transformer"].transform_case_coordinates(
            target, req.target_crs
        )
        return StatusResponse(status="ok", data={
            "case_id": req.case_id,
            "source_crs": coord["transformer"]._determine_case_crs(target),
            "target_crs": req.target_crs,
            "case": transformed,
        })
    except KeyError as e:
        raise HTTPException(status_code=400, detail=f"不支持的坐标系: {e}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"转换失败: {str(e)}")


@router.post("/switch-all-cases", response_model=StatusResponse)
async def switch_all_cases_crs(
    target_crs: str = Query("xian80", description="目标坐标系 ID"),
):
    """批量切换所有案例的坐标系（返回转换后的案例列表）"""
    coord = _get_coord()
    if not coord:
        raise HTTPException(status_code=503, detail="坐标系统模块不可用（缺少 pyproj）")

    if not _CASES_FILE.exists():
        raise HTTPException(status_code=500, detail="案例库文件未找到")
    try:
        with open(_CASES_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"案例库加载失败: {e}")

    cases = data.get("cases", [])
    transformer = coord["transformer"]
    transformed_list = []
    for c in cases:
        try:
            tc = transformer.transform_case_coordinates(c, target_crs)
            transformed_list.append(tc)
        except Exception:
            # 单个转换失败不影响其他
            transformed_list.append(c)

    return StatusResponse(status="ok", data={
        "source_crs": coord["default_id"](),
        "target_crs": target_crs,
        "total": len(transformed_list),
        "cases": transformed_list,
    })
