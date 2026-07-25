#!/usr/bin/env python3
"""
批量从 DWG 文件生成 SVG 预览 — 通过 dwgread JSON 中间格式.

用法:
  python3 scripts/batch_dwg_to_svg.py [--dwg-dir ...] [--workers 1]
  python3 scripts/batch_dwg_to_svg.py --single /path/to/file.dwg

输出:
  data/svg_cache/{approval_id}.svg
"""

import sys, os, json, subprocess, tempfile, time, re, math, html
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from typing import List, Tuple, Optional, Dict

# ---- 路径 ----
PROJECT_DIR = Path(__file__).resolve().parent.parent
DWG_DIR = Path("/Users/openclaw/Desktop/电子报批案件（广东省建筑设计研究院）")
DWGREAD = "/Users/openclaw/.homebrew/bin/dwgread"
SVG_CACHE = PROJECT_DIR / "data" / "svg_cache"
COORD_SCALE = 1.0     # DWG 坐标已是局部绘图坐标系，无需缩放

MAX_W = 900
MAX_H = 600
BG = "#fafafa"

ACI_HEX = {1: "#ef4444", 2: "#f59e0b", 3: "#10b981", 4: "#3b82f6",
           5: "#a855f7", 6: "#ec4899", 7: "#374151", 8: "#9ca3af",
           9: "#6b7280", 0: "#000000"}

LAYER_COLORS = {
    "A-WALL": "#374151", "A-DOOR": "#10b981", "A-WIND": "#3b82f6",
    "A-AXIS": "#ef4444", "A-ROOF": "#8b5cf6",
    "A-SITE-REDL": "#dc2626", "A-ROAD-REDL": "#f59e0b",
    "A-ECON-TEXT": "#6b7280", "A-PAVEMENT": "#9ca3af", "A-LANDSCAPE": "#22c55e",
    "墙体": "#374151", "门": "#10b981", "窗": "#3b82f6",
    "轴线": "#ef4444", "屋顶": "#8b5cf6",
    "用地红线": "#dc2626", "经济技术指标": "#6b7280",
}

SKIP_ENTITIES = frozenset({
    "ENDBLK", "SEQEND", "BLOCK", "ATTDEF", "ATTRIB",
    "UNKNOWN_ENT", "VERTEX_2D", "VIEWPORT", "WIPEOUT",
})

# ---- 正则提取器 ----
_RE_ENTITY = re.compile(r'"entity"\s*:\s*"([^"]+)"')
_RE_COLOR_INDEX = re.compile(r'"index"\s*:\s*(\d+)', re.DOTALL)
_RE_RGB = re.compile(r'"rgb"\s*:\s*"([^"]*)"')
_RE_LAYER_HANDLE = re.compile(r'"layer"\s*:\s*\[(\d+),\s*(\d+),\s*(\d+),\s*(\d+)\]')
_RE_START = re.compile(r'"start"\s*:\s*\[([^\]]+)\]')
_RE_END = re.compile(r'"end"\s*:\s*\[([^\]]+)\]')
_RE_CENTER = re.compile(r'"center"\s*:\s*\[([^\]]+)\]')
_RE_RADIUS = re.compile(r'"radius"\s*:\s*([\d.]+)')
_RE_START_ANGLE = re.compile(r'"start_angle"\s*:\s*([\d.]+)')
_RE_END_ANGLE = re.compile(r'"end_angle"\s*:\s*([\d.]+)')
_RE_POINTS = re.compile(r'"points"\s*:\s*(\[.*?\])\s*[,}\n]', re.DOTALL)
_RE_CLOSED = re.compile(r'"closed"\s*:\s*(true|false)')
_RE_TEXT_VAL = re.compile(r'"text_value"\s*:\s*"((?:[^"\\]|\\.)*)"')
_RE_TEXT_ALT = re.compile(r'"text"\s*:\s*"((?:[^"\\]|\\.)*)"')
_RE_INSERT_PT = re.compile(r'"insertion_pt"\s*:\s*\[([^\]]+)\]')
_RE_INSERT_PT_ALT = re.compile(r'"insertion_point"\s*:\s*\[([^\]]+)\]')
_RE_HEIGHT = re.compile(r'"height"\s*:\s*([\d.]+)')
_RE_SM_AXIS = re.compile(r'"sm_axis"\s*:\s*\[([^\]]+)\]')
_RE_CONTROL_PTS = re.compile(r'"control_points"\s*:\s*(\[.*?\])\s*[,}\n]', re.DOTALL)
_RE_FIT_PTS = re.compile(r'"fit_points"\s*:\s*(\[.*?\])\s*[,}\n]', re.DOTALL)
_RE_CORNERS = re.compile(r'"corners"\s*:\s*(\[.*?\])\s*[,}\n]', re.DOTALL)
_RE_POINT = re.compile(r'"point"\s*:\s*\[([^\]]+)\]')
_RE_OBJECT_TYPE = re.compile(r'"object"\s*:\s*"([^"]+)"')
_RE_HANDLE = re.compile(r'"handle"\s*:\s*\[(\d+),\s*(\d+),\s*(\d+),\s*(\d+)\]')
_RE_NAME = re.compile(r'"name"\s*:\s*"((?:[^"\\]|\\.)*)"')


def _first(regex, text, default=None):
    m = regex.search(text)
    return m.group(1) if m else default


def _first_float(regex, text, default=0.0):
    m = regex.search(text)
    return float(m.group(1)) if m else default


def _parse_vec3(text: str) -> Tuple[float, float, float]:
    parts = re.findall(r'[\d.+\-eE]+', text)
    if len(parts) >= 2:
        return float(parts[0]), float(parts[1]), float(parts[2]) if len(parts) > 2 else 0.0
    return 0.0, 0.0, 0.0


def _parse_points(text: str) -> List[Tuple[float, float]]:
    """从 points/control_points 字符串提取 (x,y) 列表。"""
    text = text.strip()
    try:
        vals = json.loads(text)
    except (json.JSONDecodeError, ValueError):
        parts = re.findall(r'[\d.+\-eE]+', text)
        try:
            vals = [float(p) for p in parts]
        except ValueError:
            return []

    if not vals or not isinstance(vals, list):
        return []

    if isinstance(vals[0], (list, tuple)):
        return [(float(p[0]), float(p[1])) for p in vals if isinstance(p, (list, tuple)) and len(p) >= 2]

    return [(float(vals[i]), float(vals[i + 1])) for i in range(0, len(vals) - 1, 2)]


def _get_layer_handle(text: str) -> Optional[Tuple[int, int]]:
    m = _RE_LAYER_HANDLE.search(text)
    if m:
        return int(m.group(3)), int(m.group(4))
    return None


def get_color(text: str) -> str:
    """从实体文本提取颜色。"""
    idx = _first_float(_RE_COLOR_INDEX, text, 256)
    if int(idx) != 256 and int(idx) in ACI_HEX:
        return ACI_HEX[int(idx)]
    rgb = _first(_RE_RGB, text, "000000")
    if rgb and rgb != "000000":
        return f"#{rgb}"
    return "#374151"


# ---- SVG 渲染 ----

def tx_func(x: float, min_x: float, scale: float) -> float:
    return (x / COORD_SCALE - min_x) * scale


def ty_func(y: float, max_y: float, scale: float) -> float:
    return (max_y - y / COORD_SCALE) * scale


def render_line(text: str, tx, ty, scale, color: str, sw: float) -> Optional[str]:
    s = _first(_RE_START, text)
    e = _first(_RE_END, text)
    if not s or not e:
        return None
    sx, sy, _ = _parse_vec3(s)
    ex, ey, _ = _parse_vec3(e)
    # 跳过零长度线段（防止 DWG 中大量零长度标注线造成空白）
    if abs(sx - ex) < 0.001 and abs(sy - ey) < 0.001:
        return None
    return f'<line x1="{tx(sx):.2f}" y1="{ty(sy):.2f}" x2="{tx(ex):.2f}" y2="{ty(ey):.2f}" stroke="{color}" stroke-width="{sw:.2f}"/>'


def render_polyline(text: str, tx, ty, scale, color: str, sw: float) -> Optional[str]:
    pts_text = _first(_RE_POINTS, text)
    if not pts_text:
        return None
    pts = _parse_points(pts_text)
    if len(pts) < 2:
        return None
    closed = _first(_RE_CLOSED, text, "false") == "true"
    d = " ".join(f"L{tx(x):.2f},{ty(y):.2f}" for x, y in pts)
    d = "M" + d[1:]
    if closed:
        d += " Z"
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw:.2f}"/>'


def render_circle(text: str, tx, ty, scale, color: str, sw: float) -> Optional[str]:
    c = _first(_RE_CENTER, text)
    if not c:
        return None
    cx, cy, _ = _parse_vec3(c)
    r = _first_float(_RE_RADIUS, text)
    return f'<circle cx="{tx(cx):.2f}" cy="{ty(cy):.2f}" r="{r / COORD_SCALE * scale:.2f}" fill="none" stroke="{color}" stroke-width="{sw:.2f}"/>'


def render_arc(text: str, tx, ty, scale, color: str, sw: float) -> Optional[str]:
    c = _first(_RE_CENTER, text)
    if not c:
        return None
    cx, cy, _ = _parse_vec3(c)
    r = _first_float(_RE_RADIUS, text)
    sa = math.radians(_first_float(_RE_START_ANGLE, text))
    ea = math.radians(_first_float(_RE_END_ANGLE, text))
    sx = cx + r * math.cos(sa)
    sy = cy + r * math.sin(sa)
    ex = cx + r * math.cos(ea)
    ey = cy + r * math.sin(ea)
    large = 1 if (ea - sa) % (2 * math.pi) > math.pi else 0
    return (f'<path d="M{tx(sx):.2f},{ty(sy):.2f} '
            f'A{r / COORD_SCALE * scale:.2f},{r / COORD_SCALE * scale:.2f} '
            f'0 {large} 0 {tx(ex):.2f},{ty(ey):.2f}" '
            f'fill="none" stroke="{color}" stroke-width="{sw:.2f}"/>')


def render_text(text: str, tx, ty, scale, color: str, sw: float = 1.0) -> Optional[str]:
    tv = _first(_RE_TEXT_VAL, text) or _first(_RE_TEXT_ALT, text)
    if not tv:
        return None
    tv = tv.strip()
    if not tv:
        return None
    pt_s = _first(_RE_INSERT_PT_ALT, text) or "0,0,0"
    px, py, _ = _parse_vec3(pt_s)
    h = _first_float(_RE_HEIGHT, text, 2.5)
    first_line = tv.replace("\\P", " ").split("\n")[0][:80]
    first_line = re.sub(r'\{[^}]*?;', '', first_line).replace("{", "").replace("}", "")
    return f'<text x="{tx(px):.2f}" y="{ty(py):.2f}" font-size="{h / COORD_SCALE * scale:.1f}px" fill="{color}" dominant-baseline="hanging">{html.escape(first_line)}</text>'


def render_ellipse(text: str, tx, ty, scale, color: str, sw: float) -> Optional[str]:
    c = _first(_RE_CENTER, text)
    if not c:
        return None
    cx, cy, _ = _parse_vec3(c)
    axis = _first(_RE_SM_AXIS, text, "")
    if not axis:
        return None
    mx, my, _ = _parse_vec3(axis)
    r = math.hypot(mx, my) / COORD_SCALE * scale
    return f'<circle cx="{tx(cx):.2f}" cy="{ty(cy):.2f}" r="{r:.2f}" fill="none" stroke="{color}" stroke-width="{sw:.2f}"/>'


def render_insert(text: str, tx, ty, scale, color: str, sw: float = 1.0) -> Optional[str]:
    pt = _first(_RE_INSERT_PT, text)
    if not pt:
        return None
    px, py, _ = _parse_vec3(pt)
    s = 1.0
    return (f'<g stroke="{color}" stroke-width="1">'
            f'<line x1="{tx(px) - s:.2f}" y1="{ty(py):.2f}" x2="{tx(px) + s:.2f}" y2="{ty(py):.2f}"/>'
            f'<line x1="{tx(px):.2f}" y1="{ty(py) - s:.2f}" x2="{tx(px):.2f}" y2="{ty(py) + s:.2f}"/>'
            f'</g>')


def render_spline(text: str, tx, ty, scale, color: str, sw: float) -> Optional[str]:
    pts_text = _first(_RE_CONTROL_PTS, text) or _first(_RE_FIT_PTS, text)
    if not pts_text:
        return None
    pts = _parse_points(pts_text)
    if len(pts) < 2:
        return None
    d = " ".join(f"L{tx(x):.2f},{ty(y):.2f}" for x, y in pts)
    d = "M" + d[1:]
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw:.2f}"/>'


def render_solid(text: str, tx, ty, scale, color: str, sw: float) -> Optional[str]:
    corners_text = _first(_RE_CORNERS, text)
    if not corners_text:
        return None
    pts = _parse_points(corners_text)
    if len(pts) < 3:
        return None
    d = " ".join(f"L{tx(x):.2f},{ty(y):.2f}" for x, y in pts)
    d = "M" + d[1:]
    return f'<path d="{d} Z" fill="{color}" fill-opacity="0.15" stroke="{color}" stroke-width="{sw:.2f}"/>'


def render_point(text: str, tx, ty, scale, color: str, sw: float = 1.0) -> Optional[str]:
    pt = _first(_RE_POINT, text)
    if not pt:
        return None
    px, py, _ = _parse_vec3(pt)
    return f'<circle cx="{tx(px):.2f}" cy="{ty(py):.2f}" r="0.5" fill="{color}"/>'


# 实体类型→渲染函数表
RENDERERS = {
    "LINE": render_line,
    "LWPOLYLINE": render_polyline,
    "POLYLINE_2D": render_polyline,
    "CIRCLE": render_circle,
    "ARC": render_arc,
    "TEXT": render_text,
    "MTEXT": render_text,
    "ELLIPSE": render_ellipse,
    "INSERT": render_insert,
    "SPLINE": render_spline,
    "SOLID": render_solid,
    "POINT": render_point,
    "HATCH": None,
    "DIMENSION_ALIGNED": None,
    "DIMENSION_LINEAR": None,
    "DIMENSION_ANG3PT": None,
    "MLINE": None,
    "RTEXT": None,
    "IMAGE": None,
}

# 实体类型→坐标收集函数（用于计算 bbox）
def _add_coords_line(chunk, xs, ys):
    s = _first(_RE_START, chunk)
    e = _first(_RE_END, chunk)
    if s: x, y, _ = _parse_vec3(s); xs.append(x); ys.append(y)
    if e: x, y, _ = _parse_vec3(e); xs.append(x); ys.append(y)

def _add_coords_poly(chunk, xs, ys):
    pts = _first(_RE_POINTS, chunk)
    if pts:
        for x, y in _parse_points(pts):
            xs.append(x); ys.append(y)

def _add_coords_circle(chunk, xs, ys):
    c = _first(_RE_CENTER, chunk)
    r = _first_float(_RE_RADIUS, chunk)
    if c: cx, cy, _ = _parse_vec3(c); xs.extend([cx - r, cx + r]); ys.extend([cy - r, cy + r])

def _add_coords_ellipse(chunk, xs, ys):
    c = _first(_RE_CENTER, chunk)
    axis = _first(_RE_SM_AXIS, chunk)
    if c and axis:
        cx, cy, _ = _parse_vec3(c)
        mx, my, _ = _parse_vec3(axis)
        r = math.hypot(mx, my)
        xs.extend([cx - r, cx + r]); ys.extend([cy - r, cy + r])

def _add_coords_text(chunk, xs, ys):
    pt = _first(_RE_INSERT_PT_ALT, chunk) or "0,0,0"
    x, y, _ = _parse_vec3(pt); xs.append(x); ys.append(y)

def _add_coords_insert(chunk, xs, ys):
    pt = _first(_RE_INSERT_PT, chunk) or "0,0,0"
    x, y, _ = _parse_vec3(pt); xs.append(x); ys.append(y)

def _add_coords_spline(chunk, xs, ys):
    pts = _first(_RE_CONTROL_PTS, chunk) or _first(_RE_FIT_PTS, chunk)
    if pts:
        for x, y in _parse_points(pts):
            xs.append(x); ys.append(y)

def _add_coords_solid(chunk, xs, ys):
    corners = _first(_RE_CORNERS, chunk)
    if corners:
        for x, y in _parse_points(corners):
            xs.append(x); ys.append(y)

def _add_coords_point(chunk, xs, ys):
    pt = _first(_RE_POINT, chunk)
    if pt: x, y, _ = _parse_vec3(pt); xs.append(x); ys.append(y)

BBOX_HANDLERS = {
    "LINE": _add_coords_line, "LWPOLYLINE": _add_coords_poly, "POLYLINE_2D": _add_coords_poly,
    "CIRCLE": _add_coords_circle, "ARC": _add_coords_circle,
    "ELLIPSE": _add_coords_ellipse,
    "TEXT": _add_coords_text, "MTEXT": _add_coords_text,
    "INSERT": _add_coords_insert,
    "SPLINE": _add_coords_spline,
    "SOLID": _add_coords_solid,
    "POINT": _add_coords_point,
}


def process_dwg(dwg_path: str) -> Optional[str]:
    """单次调用 dwgread，从 JSON 输出生成 SVG。全部基于正则提取，不依赖 json.loads。"""
    fname = os.path.basename(dwg_path)
    approval_id = fname.replace(".dwg", "")

    tmp = tempfile.NamedTemporaryFile(suffix=".json", delete=False)
    tmp.close()
    try:
        r = subprocess.run(
            [DWGREAD, "-O", "JSON", dwg_path],
            stdout=open(tmp.name, "wb"),
            stderr=subprocess.DEVNULL, timeout=600,
        )
        if r.returncode != 0:
            return None
        with open(tmp.name, "rb") as f:
            raw = f.read().decode("utf-8", errors="replace")
    finally:
        try:
            os.unlink(tmp.name)
        except Exception:
            pass

    # ---- 单次扫描 ----
    layer_map: Dict[Tuple[int, int], str] = {}

    # 先扫 LAYER 对象
    for m in re.finditer(r'"object"\s*:\s*"LAYER"', raw):
        start = raw.rfind("{", 0, m.start())
        if start < 0:
            continue
        depth = 0
        end = -1
        for i in range(start, len(raw)):
            if raw[i] == "{": depth += 1
            elif raw[i] == "}": depth -= 1
            if depth == 0: end = i; break
        if end < 0: continue
        chunk = raw[start:end + 1]
        hm = _RE_HANDLE.search(chunk)
        nm = _RE_NAME.search(chunk)
        if hm and nm:
            key = (int(hm.group(3)), int(hm.group(4)))
            name = nm.group(1)
            if name:
                layer_map[key] = name

    # 扫描实体
    entities: List[Tuple[str, str]] = []  # (chunk, entity_type)
    xs, ys = [], []

    for m in _RE_ENTITY.finditer(raw):
        start = raw.rfind("{", 0, m.start())
        if start < 0:
            continue
        depth = 0
        end = -1
        for i in range(start, len(raw)):
            if raw[i] == "{": depth += 1
            elif raw[i] == "}": depth -= 1
            if depth == 0: end = i; break
        if end < 0: continue

        et = m.group(1)
        if et in SKIP_ENTITIES:
            continue

        chunk = raw[start:end + 1]

        # 收集 bbox 坐标
        handler = BBOX_HANDLERS.get(et)
        if handler:
            handler(chunk, xs, ys)

        entities.append((chunk, et))

    if not entities or not xs:
        return None

    # 用 IQR（四分位距）计算核心坐标范围：对异常值极其鲁棒
    xs_sorted = sorted(xs)
    ys_sorted = sorted(ys)
    n = len(xs_sorted)

    def iqr_bounds(arr):
        """Tukey fence: Q1 - 1.5*IQR 到 Q3 + 1.5*IQR，外加各 10% 边距"""
        q1 = arr[n // 4]
        q3 = arr[3 * n // 4]
        iqr = q3 - q1
        # 保护：如果 IQR 极小（实体密集），回退到 5%-95% 分位数
        if iqr < 1e-10:
            p5 = max(1, n * 5 // 100)
            p95 = min(n - 1, n * 95 // 100)
            lo, hi = arr[p5], arr[p95]
        else:
            lo = q1 - 1.5 * iqr
            hi = q3 + 1.5 * iqr
        # 再加 10% 边距以防紧密贴合
        margin = (hi - lo) * 0.1
        return lo - margin, hi + margin

    min_x, max_x = iqr_bounds(xs_sorted)
    min_y, max_y = iqr_bounds(ys_sorted)

    w = max_x - min_x or 1.0
    h = max_y - min_y or 1.0
    scale = min(MAX_W / w, MAX_H / h)
    svg_w, svg_h = w * scale, h * scale

    def tx(x: float) -> float:
        return (x / COORD_SCALE - min_x) * scale

    def ty(y: float) -> float:
        return (max_y - y / COORD_SCALE) * scale

    svg_parts = []
    for chunk, et in entities:
        renderer = RENDERERS.get(et)
        if not renderer:
            continue

        # 解析 layer
        lh = _get_layer_handle(chunk)
        ln = layer_map.get(lh, "0") if lh else "0"
        color = LAYER_COLORS.get(ln, "#374151")

        # 尝试从实体颜色覆盖
        ci = int(_first_float(_RE_COLOR_INDEX, chunk, 256))
        if ci != 256 and ci in ACI_HEX:
            color = ACI_HEX[ci]
        else:
            rgb = _first(_RE_RGB, chunk, "")
            if rgb and rgb != "000000":
                color = f"#{rgb}"

        # 线宽
        sw = 1.0
        if "REDL" in ln.upper() or "红线" in ln:
            sw = 2.0
        elif ln in ("A-WALL", "墙体"):
            sw = 1.5
        elif ln in ("A-DOOR", "门", "A-WIND", "窗"):
            sw = 1.2

        svg_part = renderer(chunk, tx, ty, scale, color, sw)
        if svg_part:
            svg_parts.append(svg_part)

    viewbox = f"0 0 {svg_w:.0f} {svg_h:.0f}"
    svg_w_i = int(round(svg_w))
    svg_h_i = int(round(svg_h))

    # 添加 clipPath：截断所有超出 viewBox 的图形，防止异常坐标导致空白
    clip_def = (
        f'<defs><clipPath id="vp">'
        f'<rect x="0" y="0" width="{svg_w_i}" height="{svg_h_i}"/>'
        f'</clipPath></defs>'
    )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{viewbox}" '
        f'style="width:100%;height:auto;background:{BG};font-family:sans-serif;font-size:10px">'
        f'{clip_def}'
        f'<rect width="{svg_w_i}" height="{svg_h_i}" fill="{BG}"/>'
        f'<g clip-path="url(#vp)">'
        + "".join(svg_parts)
        + "</g></svg>"
    )


def process_one(dwg_path: str) -> Tuple[str, bool]:
    fname = os.path.basename(dwg_path)
    aid = fname.replace(".dwg", "")
    try:
        t0 = time.time()
        svg = process_dwg(dwg_path)
        elapsed = time.time() - t0
        if svg:
            out = SVG_CACHE / f"{aid}.svg"
            with open(out, "w", encoding="utf-8") as f:
                f.write(svg)
            print(f"  ✅ {aid} ({len(svg)//1024}KB, {elapsed:.1f}s)", flush=True)
            return aid, True
        else:
            print(f"  ⚠️ {aid} (无实体, {elapsed:.1f}s)", flush=True)
            return aid, False
    except Exception as e:
        print(f"  ❌ {aid}: {e}", flush=True)
        return aid, False


def batch_convert(dwg_dir: Path, workers: int):
    dwg_files = sorted(
        str(dwg_dir / f) for f in os.listdir(str(dwg_dir))
        if f.lower().endswith(".dwg")
    )
    print(f"找到 {len(dwg_files)} 个 DWG 文件，并行度 {workers}", flush=True)
    SVG_CACHE.mkdir(parents=True, exist_ok=True)

    success = 0
    t0 = time.time()

    if workers <= 1:
        for dwg_path in dwg_files:
            _, ok = process_one(dwg_path)
            if ok:
                success += 1
    else:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            fut_map = {pool.submit(process_one, p): p for p in dwg_files}
            for fut in as_completed(fut_map):
                _, ok = fut.result()
                if ok:
                    success += 1

    elapsed = time.time() - t0
    total = len(dwg_files)
    print(f"\n{'='*50}")
    print(f"完成！{success}/{total} 成功，耗时 {elapsed:.1f}s")
    print(f"SVG 缓存: {SVG_CACHE}")
    print(f"{'='*50}")


if __name__ == "__main__":
    workers = 1
    single = None
    args = sys.argv[1:]
    for i, arg in enumerate(args):
        if arg == "--single" and i + 1 < len(args):
            single = args[i + 1]
        elif arg == "--workers" and i + 1 < len(args):
            workers = int(args[i + 1])

    if single:
        SVG_CACHE.mkdir(parents=True, exist_ok=True)
        aid, ok = process_one(single)
        print(f"{'✅' if ok else '❌'} {aid}")
    else:
        batch_convert(DWG_DIR, workers)
