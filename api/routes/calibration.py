"""坐标较准 API 路由 — 老广州坐标 -> 广州2000 -> WGS84 的校准.

提供：
    - GET  /api/calibration/status   较准状态、参数、控制点、残差
    - POST /api/calibration/control-points  新增/覆盖单个控制点（案例真实经纬度）
    - POST /api/calibration/control-points/batch  批量设置控制点
    - POST /api/calibration/fit       用控制点最小二乘拟合四参数
    - POST /api/calibration/params    直接填入官方四参数
    - GET  /api/calibration/preview/{case_id}  单案例较准前后落点对比
    - POST /api/calibration/reset     清除较准
"""

from __future__ import annotations

from typing import Dict, List, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

router = APIRouter(prefix="/api/calibration", tags=["calibration"])

_calibrator = None


def _get_calibrator():
    global _calibrator
    if _calibrator is None:
        from core.calibration import GZCoordinateCalibrator
        _calibrator = GZCoordinateCalibrator()
    return _calibrator


class ControlPointIn(BaseModel):
    case_id: str
    lon: float = Field(..., description="真实经度(WGS84)")
    lat: float = Field(..., description="真实纬度(WGS84)")


class BatchControlPointsIn(BaseModel):
    points: List[ControlPointIn]


class ParamsIn(BaseModel):
    dx: float
    dy: float
    rotation_deg: float = Field(..., description="旋转角（度）")
    scale: float = 1.0


@router.get("/status")
def status():
    cal = _get_calibrator()
    return cal.summary()


@router.post("/control-points")
def add_control_point(body: ControlPointIn):
    cal = _get_calibrator()
    try:
        cp = cal.add_control_point(body.case_id, body.lon, body.lat)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    cal.save()
    return {"ok": True, "control_point": cp, "total": len(cal.control_points)}


@router.delete("/control-points/{case_id}")
def delete_control_point(case_id: str):
    cal = _get_calibrator()
    removed = cal.remove_control_point(case_id)
    return {"ok": True, "removed": removed, "total": len(cal.control_points)}


@router.post("/control-points/batch")
def add_control_points_batch(body: BatchControlPointsIn):
    cal = _get_calibrator()
    added = []
    for p in body.points:
        try:
            added.append(cal.add_control_point(p.case_id, p.lon, p.lat))
        except ValueError as e:
            raise HTTPException(status_code=400, detail=f"{p.case_id}: {e}")
    cal.save()
    return {"ok": True, "added": len(added), "total": len(cal.control_points)}


@router.post("/fit")
def fit():
    cal = _get_calibrator()
    try:
        return cal.fit()
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.post("/params")
def set_params(body: ParamsIn):
    cal = _get_calibrator()
    cal.set_params(body.dx, body.dy, body.rotation_deg, body.scale)
    return cal.summary()


@router.get("/preview/{case_id}")
def preview(case_id: str):
    cal = _get_calibrator()
    # 读取案例质心（老广州坐标）
    cen = cal._robust_centroid(case_id)
    if cen is None:
        raise HTTPException(status_code=404, detail=f"找不到案例 {case_id} 的广州坐标")
    # 较准前：把老广州坐标直接当 EPSG:4547 转（即当前错误做法）
    old_params = cal.params
    cal.params = None
    lon0, lat0 = cal.transform_point(cen[0], cen[1])
    cal.params = old_params
    # 较准后：使用已拟合/已设置的参数
    after = cal.transform_point(cen[0], cen[1]) if cal.is_calibrated else (lon0, lat0)
    return {
        "case_id": case_id,
        "gz_coord": [round(cen[0], 3), round(cen[1], 3)],
        "before_lonlat": [round(lon0, 6), round(lat0, 6)],
        "after_lonlat": [round(after[0], 6), round(after[1], 6)] if cal.is_calibrated else None,
        "calibrated": cal.is_calibrated,
    }


@router.post("/reset")
def reset():
    cal = _get_calibrator()
    cal.reset()
    return {"ok": True}
