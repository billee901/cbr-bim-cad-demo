"""广州坐标系坐标较准引擎。

背景
----
案例 CAD 坐标存的是**广州市独立坐标系（老广州坐标）**，而背景底图（OpenStreetMap）
是 WGS84。当前代码直接把"广州坐标系"按 EPSG:4547（CGCS2000 / 3°带 中央子午线 114°E）
转 WGS84，二者之间差一个局部"平移 + 旋转 + 尺度"变换，导致所有案例整体偏移约 70+ 公里。

本模块用一个 4 参数相似变换（Helmert）把
    (老广州坐标 X, Y)  ->  (广州2000 / EPSG:4547 米)  ->  WGS84 经纬度
参数有两种来源：
  1. 控制点拟合：给定 3+ 个案例的"真实经纬度"，自动最小二乘求四参数；
  2. 直接填写官方转换参数（dx, dy, 旋转角, 尺度）。
"""

from __future__ import annotations

import json
import logging
import math
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)

# 老广州坐标 -> 广州2000(EPSG:4547, 米) -> WGS84(4326)
_GZ2000_EPSG = 4547
_WGS84_EPSG = 4326

try:
    from pyproj import Transformer
    _T_4326_TO_4547 = Transformer.from_crs(_WGS84_EPSG, _GZ2000_EPSG, always_xy=True)
    _T_4547_TO_4326 = Transformer.from_crs(_GZ2000_EPSG, _WGS84_EPSG, always_xy=True)
    _HAS_PYPROJ = True
except Exception:  # pragma: no cover
    _HAS_PYPROJ = False
    _T_4326_TO_4547 = None
    _T_4547_TO_4326 = None


def _lonlat_to_gz2000(lon: float, lat: float) -> Tuple[float, float]:
    if not _HAS_PYPROJ:
        raise RuntimeError("pyproj 不可用，无法进行经纬度<->广州2000 转换")
    return _T_4326_TO_4547.transform(lon, lat)


def _gz2000_to_lonlat(x: float, y: float) -> Tuple[float, float]:
    if not _HAS_PYPROJ:
        raise RuntimeError("pyproj 不可用，无法进行经纬度<->广州2000 转换")
    return _T_4547_TO_4326.transform(x, y)


class GZCoordinateCalibrator:
    """老广州坐标 -> 广州2000 -> WGS84 的四参数相似变换较准器。"""

    def __init__(self, storage_path: Optional[Path] = None):
        if storage_path is None:
            storage_path = Path(__file__).resolve().parent.parent / "data" / "coord_calibration.json"
        self.storage_path = Path(storage_path)
        self.params: Optional[Dict[str, float]] = None  # {dx, dy, rotation, scale}
        self.control_points: List[Dict] = []  # 每个: {case_id, gz_x, gz_y, lon, lat, gz2000_x, gz2000_y}
        self.residuals: List[Dict] = []
        self.fitted_at: Optional[str] = None
        self.coord_data_path = Path(__file__).resolve().parent.parent / "data" / "case_coords.json"
        self._load()

    # ------------------------------------------------------------------ 持久化
    def _load(self) -> None:
        if self.storage_path.exists():
            try:
                d = json.loads(self.storage_path.read_text(encoding="utf-8"))
                self.params = d.get("params")
                self.control_points = d.get("control_points", [])
                self.residuals = d.get("residuals", [])
                self.fitted_at = d.get("fitted_at")
            except Exception as e:  # noqa
                logger.warning("读取较准配置失败: %s", e)

    def save(self) -> None:
        d = {
            "params": self.params,
            "control_points": self.control_points,
            "residuals": self.residuals,
            "fitted_at": self.fitted_at,
            "note": "老广州独立坐标系 -> 广州2000(EPSG:4547) -> WGS84 的四参数相似变换较准",
        }
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        self.storage_path.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")

    # ------------------------------------------------------------------ 工具
    @property
    def is_calibrated(self) -> bool:
        return bool(self.params) and all(
            k in self.params for k in ("dx", "dy", "rotation", "scale")
        )

    def _robust_centroid(self, case_id: str) -> Optional[Tuple[float, float]]:
        """从案例 CAD 多边形点中取稳健质心（中位数，抗离群顶点）。"""
        if not self.coord_data_path.exists():
            return None
        try:
            data = json.loads(self.coord_data_path.read_text(encoding="utf-8"))
        except Exception:
            return None
        cases = data.get("cases", {})
        c = cases.get(case_id)
        if not c:
            return None
        pts: List[Tuple[float, float]] = []
        for poly in c.get("polygons", []):
            for p in poly:
                if isinstance(p, (list, tuple)) and len(p) >= 2:
                    try:
                        pts.append((float(p[0]), float(p[1])))
                    except Exception:
                        pass
        if not pts:
            cen = c.get("centroid")
            if cen and len(cen) == 2:
                return (float(cen[0]), float(cen[1]))
            return None
        xs = sorted(p[0] for p in pts)
        ys = sorted(p[1] for p in pts)
        n = len(xs)
        mid = n // 2
        mx = xs[mid] if n % 2 else (xs[mid - 1] + xs[mid]) / 2
        my = ys[mid] if n % 2 else (ys[mid - 1] + ys[mid]) / 2
        return (mx, my)

    # ------------------------------------------------------- 控制点管理 / 拟合
    def add_control_point(self, case_id: str, lon: float, lat: float) -> Dict:
        """登记一个控制点：案例真实经纬度 -> 其老广州坐标质心 与 对应广州2000 目标。"""
        cen = self._robust_centroid(case_id)
        if cen is None:
            raise ValueError(f"找不到案例 {case_id} 的广州坐标")
        gz2000_x, gz2000_y = _lonlat_to_gz2000(lon, lat)
        cp = {
            "case_id": case_id,
            "gz_x": cen[0],
            "gz_y": cen[1],
            "lon": lon,
            "lat": lat,
            "gz2000_x": gz2000_x,
            "gz2000_y": gz2000_y,
        }
        # 同案例去重
        self.control_points = [p for p in self.control_points if p["case_id"] != case_id]
        self.control_points.append(cp)
        return cp

    def set_control_points(self, points: List[Dict]) -> None:
        for p in points:
            self.add_control_point(p["case_id"], float(p["lon"]), float(p["lat"]))

    def remove_control_point(self, case_id: str) -> bool:
        before = len(self.control_points)
        self.control_points = [p for p in self.control_points if p["case_id"] != case_id]
        changed = len(self.control_points) != before
        if changed:
            # 删除控制点后参数失效，需重新拟合
            self.params = None
            self.residuals = []
            self.fitted_at = None
            self.save()
        return changed

    def set_params(self, dx: float, dy: float, rotation_deg: float, scale: float) -> None:
        """直接填入官方四参数（旋转角单位：度）。"""
        self.params = {
            "dx": float(dx),
            "dy": float(dy),
            "rotation": math.radians(float(rotation_deg)),
            "scale": float(scale),
        }
        self.fitted_at = datetime.now().isoformat(timespec="seconds")
        self.residuals = []
        self.save()

    def fit(self) -> Dict:
        """用控制点最小二乘拟合四参数相似变换。需要 >= 3 个控制点。"""
        if len(self.control_points) < 2:
            raise ValueError("至少需要 2 个控制点才能拟合（建议 >= 3）")
        src = [(p["gz_x"], p["gz_y"]) for p in self.control_points]
        dst = [(p["gz2000_x"], p["gz2000_y"]) for p in self.control_points]

        # 初始值：平移用均值差，旋转 0，尺度 1
        n = len(src)
        mx = sum(s[0] for s in src) / n
        my = sum(s[1] for s in src) / n
        MX = sum(d[0] for d in dst) / n
        MY = sum(d[1] for d in dst) / n
        dx, dy, th, k = (MX - mx), (MY - my), 0.0, 1.0

        # 迭代高斯-牛顿（小角度线性化）
        for _ in range(20):
            A = []
            r = []
            c, s = math.cos(th), math.sin(th)
            for (x, y), (X, Y) in zip(src, dst):
                Xp = dx + k * (c * x - s * y)
                Yp = dy + k * (s * x + c * y)
                A.append([1, 0, x, -k * y])   # dX/d(dx), dX/d(dy), dX/d(k), dX/d(th)
                A.append([0, 1, y, k * x])    # dY/...
                r.append(X - Xp)
                r.append(Y - Yp)
            # 正规方程 (A^T A) δ = A^T r
            AT = list(zip(*A))
            ATA = [[sum(AT[i][t] * AT[j][t] for t in range(len(A))) for j in range(4)] for i in range(4)]
            ATb = [sum(AT[i][t] * r[t] for t in range(len(r))) for i in range(4)]
            try:
                delta = _solve_4x4(ATA, ATb)
            except Exception:
                break
            dx += delta[0]
            dy += delta[1]
            k += delta[2]
            th += delta[3]
            if max(abs(d) for d in delta) < 1e-9:
                break

        self.params = {"dx": dx, "dy": dy, "rotation": th, "scale": k}
        self.fitted_at = datetime.now().isoformat(timespec="seconds")

        # 残差（米）
        self.residuals = []
        c, s = math.cos(th), math.sin(th)
        for p, (x, y), (X, Y) in zip(self.control_points, src, dst):
            Xp = dx + k * (c * x - s * y)
            Yp = dy + k * (s * x + c * y)
            err = math.hypot(Xp - X, Yp - Y)
            self.residuals.append({"case_id": p["case_id"], "residual_m": round(err, 3)})
        self.save()
        return self.summary()

    def summary(self) -> Dict:
        rmse = None
        if self.residuals:
            rmse = round(math.sqrt(sum(r["residual_m"] ** 2 for r in self.residuals) / len(self.residuals)), 3)
        return {
            "calibrated": self.is_calibrated,
            "params": self.params,
            "control_points": len(self.control_points),
            "control_points_detail": [
                {
                    "case_id": p["case_id"],
                    "lon": p["lon"],
                    "lat": p["lat"],
                    "gz_x": p["gz_x"],
                    "gz_y": p["gz_y"],
                }
                for p in self.control_points
            ],
            "residuals": self.residuals,
            "rmse_m": rmse,
            "fitted_at": self.fitted_at,
        }

    def reset(self) -> None:
        self.params = None
        self.control_points = []
        self.residuals = []
        self.fitted_at = None
        if self.storage_path.exists():
            self.storage_path.unlink()

    # ------------------------------------------------------------- 坐标转换
    def transform_point(self, x: float, y: float) -> Tuple[float, float]:
        """老广州坐标 (x,y) -> WGS84 (lon, lat)。未较准则原样当 EPSG:4547 转。"""
        if self.is_calibrated and self.params:
            c, s = math.cos(self.params["rotation"]), math.sin(self.params["rotation"])
            k = self.params["scale"]
            X = self.params["dx"] + k * (c * x - s * y)
            Y = self.params["dy"] + k * (s * x + c * y)
        else:
            X, Y = x, y
        return _gz2000_to_lonlat(X, Y)

    def transform_points(self, points: List[Tuple[float, float]]) -> List[Tuple[float, float]]:
        return [self.transform_point(x, y) for (x, y) in points]


def _solve_4x4(A: List[List[float]], b: List[float]) -> List[float]:
    """4x4 线性方程组求解（高斯消元，带主元）。"""
    n = 4
    M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for col in range(n):
        # 选主元
        piv = max(range(col, n), key=lambda r: abs(M[r][col]))
        M[col], M[piv] = M[piv], M[col]
        pv = M[col][col]
        if abs(pv) < 1e-15:
            raise ValueError("矩阵奇异")
        for r in range(n):
            if r != col:
                f = M[r][col] / pv
                for cc in range(col, n + 1):
                    M[r][cc] -= f * M[col][cc]
    return [M[i][n] / M[i][i] for i in range(n)]
