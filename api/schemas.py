# api/schemas.py
"""API 请求/响应模型."""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Union

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# 通用响应
# ---------------------------------------------------------------------------

class StatusResponse(BaseModel):
    """统一响应格式: { "status": "ok", "data": ... }"""
    status: str = "ok"
    data: Optional[Any] = None
    message: Optional[str] = None


# ---------------------------------------------------------------------------
# 案例库
# ---------------------------------------------------------------------------

class CaseBrief(BaseModel):
    case_id: str
    case_name: str
    source: str  # bim / cad / manual
    attribute_value: Dict[str, Any]
    has_bim: bool
    has_cad: bool
    bim_elements_count: Optional[int] = None
    cad_completeness: Optional[float] = None
    meta: Dict[str, Any]


# ---------------------------------------------------------------------------
# 检索请求/响应
# ---------------------------------------------------------------------------

class RetrieveByCaseIdRequest(BaseModel):
    """按内置案例 ID 检索"""
    case_id: str
    top_k: int = 5
    force_fallback: bool = False
    weights: Optional[Dict[str, float]] = None
    indicator_weights: Optional[Dict[str, float]] = None


class RetrieveByManualRequest(BaseModel):
    """手工填表检索"""
    plot_ratio: float = Field(..., ge=0, le=10)
    building_density: float = Field(..., ge=0, le=1)
    green_ratio: float = Field(..., ge=0, le=1)
    total_floor_area_m2: float = Field(..., ge=0, le=500000)
    height_m: float = Field(..., ge=0, le=600)
    storeys: int = Field(..., ge=1, le=200)
    building_count: int = Field(..., ge=1, le=100)
    top_k: int = 5
    force_fallback: bool = False
    weights: Optional[Dict[str, float]] = None
    indicator_weights: Optional[Dict[str, float]] = None


class RetrieveConfigResponse(BaseModel):
    """GET /weights 返回的系统建议项（用户可自行调整）"""
    status: str = "ok"
    data: Dict[str, Any]


class RetrievalResult(BaseModel):
    case_id: str
    case_name: str
    source: str
    score: float
    attribute_value: Dict[str, Any]
    has_bim: bool
    has_cad: bool
    similarity_detail: Optional[Dict[str, Any]] = None


class RetrieveResponse(BaseModel):
    status: str = "ok"
    results: List[RetrievalResult]
    query_case: Dict[str, Any]
    meta: Dict[str, Any]


class ABCompareResponse(BaseModel):
    status: str = "ok"
    cbrkit_results: List[Dict[str, Any]]
    fallback_results: List[Dict[str, Any]]
    cbrkit_available: bool
    cbrkit_error: Optional[str] = None
    rank_correlation: Optional[float] = None


# ---------------------------------------------------------------------------
# 文件上传响应
# ---------------------------------------------------------------------------

class FileParseResponse(BaseModel):
    status: str = "ok"
    source: str  # bim / cad
    case_id: str = "uploaded_case"
    parse_mode: str  # real / mock
    warnings: List[str] = []
    case: Dict[str, Any]


# ---------------------------------------------------------------------------
# 系统状态
# ---------------------------------------------------------------------------

class HealthResponse(BaseModel):
    status: str = "ok"
    python_version: str
    cbrkit_available: bool
    cbrkit_version: Optional[str] = None
    ifcopenshell_available: bool
    ezdxf_available: bool
    shapely_available: bool
    case_count: int
    retrieval_mode: str  # cbrkit / fallback
