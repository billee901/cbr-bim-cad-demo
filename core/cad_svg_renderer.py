"""
CAD (DXF) → SVG 渲染器 — 将 DXF 模型空间几何转为 SVG 字符串.

职责:
    - 遍历 DXF 模型空间的实体
    - 转换坐标系（DXF Y 向上 → SVG Y 向下，需翻转）
    - 自适应 viewBox 缩放
    - 按图层着色，保留图层语义

支持实体:
    - LINE / LWPOLYLINE / POLYLINE
    - CIRCLE / ARC / ELLIPSE
    - TEXT / MTEXT（简化为 <text>）
    - INSERT（块引用 — 仅画外框）
    - SPLINE（转为折线近似）

不支持:
    - HATCH（填充图案）
    - 3DSOLID / REGION（无几何）
    - 自定义实体（TCH_*, 天正）
"""

from __future__ import annotations

import html
import logging
import math
from typing import Any, Dict, List, Optional, Tuple

logger = logging.getLogger(__name__)

try:
    import ezdxf  # type: ignore
    _HAS_EZDXF = True
except ImportError:  # pragma: no cover
    ezdxf = None  # type: ignore[assignment]
    _HAS_EZDXF = False


# 图层颜色映射（AutoCAD ACI → SVG hex）
# 仅取常用图层，其余用图层本身的颜色
LAYER_COLOR_FALLBACK: Dict[str, str] = {
    "A-WALL":      "#374151",  # 深灰
    "A-DOOR":      "#10b981",  # 绿
    "A-WIND":      "#3b82f6",  # 蓝
    "A-AXIS":      "#ef4444",  # 红
    "A-ROOF":      "#8b5cf6",  # 紫
    "A-SITE-REDL": "#dc2626",  # 亮红
    "A-ROAD-REDL": "#f59e0b",  # 琥珀
    "A-ECON-TEXT": "#6b7280",  # 灰
    "A-PAVEMENT":  "#9ca3af",  # 浅灰
    "A-LANDSCAPE": "#22c55e",  # 鲜绿
    "墙体": "#374151", "门": "#10b981", "窗": "#3b82f6",
    "轴线": "#ef4444", "屋顶": "#8b5cf6",
    "用地红线": "#dc2626", "经济技术指标": "#6b7280",
}

# ACI 颜色号 → hex（仅前 10 个）
ACI_TO_HEX: Dict[int, str] = {
    1: "#ef4444", 2: "#f59e0b", 3: "#10b981", 4: "#3b82f6",
    5: "#a855f7", 6: "#ec4899", 7: "#374151", 8: "#9ca3af",
    9: "#6b7280", 0: "#000000",
}


def render_dxf_to_svg(
    file_path: str,
    max_width: int = 900,
    max_height: int = 600,
    background: str = "#fafafa",
    show_text: bool = True,
) -> str:
    """DXF 文件 → SVG 字符串.

    Args:
        file_path: DXF 文件路径
        max_width: SVG 最大宽度（px）
        max_height: SVG 最大高度（px）
        background: SVG 背景色
        show_text: 是否渲染 TEXT/MTEXT

    Returns:
        SVG 字符串（含 <svg>...</svg>），可直接插入 HTML
    """
    if not _HAS_EZDXF:
        return _fallback_svg("ezdxf 未安装，无法渲染 DXF")

    try:
        try:
            doc = ezdxf.recover.readfile(file_path)
        except Exception:
            doc = ezdxf.readfile(file_path)

        msp = doc.modelspace()
        elements = _collect_elements(msp, show_text)
        if not elements:
            return _fallback_svg("DXF 模型空间为空")

        # 计算边界
        bbox = _compute_bbox(elements)
        if not bbox:
            return _fallback_svg("无法计算几何边界")

        min_x, min_y, max_x, max_y = bbox
        width = max_x - min_x or 1.0
        height = max_y - min_y or 1.0

        # 自适应缩放
        scale = min(max_width / width, max_height / height)
        svg_w = width * scale
        svg_h = height * scale

        # 翻转 Y 轴：DXF Y 向上，SVG Y 向下
        # 坐标变换：svg_x = (x - min_x) * scale
        #          svg_y = (max_y - y) * scale   ← Y 翻转
        def tx(x: float) -> float:
            return (x - min_x) * scale

        def ty(y: float) -> float:
            return (max_y - y) * scale

        # 渲染各实体
        svg_parts: List[str] = []
        for elem in elements:
            svg = _render_element(elem, tx, ty, scale)
            if svg:
                svg_parts.append(svg)

        # 组装 SVG
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" '
            f'viewBox="0 0 {svg_w:.0f} {svg_h:.0f}" '
            f'style="width:100%;height:auto;background:{background};'
            f'font-family:sans-serif;font-size:10px">'
            f'<rect width="{svg_w:.0f}" height="{svg_h:.0f}" fill="{background}"/>'
            + "".join(svg_parts)
            + "</svg>"
        )

    except Exception as e:
        logger.warning(f"DXF → SVG 渲染失败: {e}")
        return _fallback_svg(f"渲染失败: {html.escape(str(e))}")


# ---------------------------------------------------------------------------
# 内部实现
# ---------------------------------------------------------------------------

def _collect_elements(msp, show_text: bool) -> List[Dict[str, Any]]:
    """遍历模型空间，收集所有可渲染实体（规范化为字典）."""
    elements: List[Dict[str, Any]] = []
    for entity in msp:
        try:
            dxftype = entity.dxftype()
            layer = entity.dxf.layer if hasattr(entity.dxf, "layer") else "0"
            color = _get_layer_color(entity, layer)
            text_val = ""
            if dxftype == "TEXT":
                text_val = getattr(entity.dxf, "text", "") or ""
            elif dxftype == "MTEXT":
                text_val = getattr(entity.text, "", "") or ""

            elem: Dict[str, Any] = {
                "type": dxftype,
                "layer": layer,
                "color": color,
                "text": text_val,
            }

            if dxftype == "LINE":
                elem["start"] = (entity.dxf.start.x, entity.dxf.start.y)
                elem["end"] = (entity.dxf.end.x, entity.dxf.end.y)
            elif dxftype == "LWPOLYLINE":
                elem["points"] = [(p[0], p[1]) for p in entity.get_points()]
                elem["closed"] = entity.closed
            elif dxftype == "POLYLINE":
                elem["points"] = [(v.dxf.location.x, v.dxf.location.y) for v in entity.vertices]
                elem["closed"] = entity.is_closed
            elif dxftype == "CIRCLE":
                elem["center"] = (entity.dxf.center.x, entity.dxf.center.y)
                elem["radius"] = entity.dxf.radius
            elif dxftype == "ARC":
                elem["center"] = (entity.dxf.center.x, entity.dxf.center.y)
                elem["radius"] = entity.dxf.radius
                elem["start_angle"] = math.radians(entity.dxf.start_angle)
                elem["end_angle"] = math.radians(entity.dxf.end_angle)
            elif dxftype == "ELLIPSE":
                elem["center"] = (entity.dxf.center.x, entity.dxf.center.y)
                elem["major"] = (entity.dxf.major_axis.x, entity.dxf.major_axis.y)
                elem["ratio"] = entity.dxf.ratio
            elif dxftype in ("TEXT", "MTEXT"):
                if not show_text:
                    continue
                insert = getattr(entity.dxf, "insert", None)
                if insert is not None:
                    elem["insert"] = (insert.x, insert.y)
                elif dxftype == "MTEXT":
                    # MTEXT 的 insert 在 dxf.insert
                    insert = getattr(entity.dxf, "insert", None)
                    if insert is not None:
                        elem["insert"] = (insert.x, insert.y)
                if "insert" not in elem:
                    continue
                # 文字高度
                elem["char_height"] = float(getattr(entity.dxf, "char_height", 2.5) or 2.5)
            elif dxftype == "SPLINE":
                pts = []
                try:
                    for p in entity.control_points:
                        pts.append((p.x, p.y))
                except Exception:
                    pass
                elem["points"] = pts
                elem["closed"] = False
            elif dxftype == "INSERT":
                # 块引用：只画插入点
                insert = getattr(entity.dxf, "insert", None)
                if insert is not None:
                    elem["insert"] = (insert.x, insert.y)
            else:
                # 未识别类型，跳过
                continue

            elements.append(elem)
        except Exception:
            continue
    return elements


def _get_layer_color(entity, layer: str) -> str:
    """获取实体的颜色 — 优先 ACI，其次图层映射，最后默认."""
    try:
        color = getattr(entity.dxf, "color", None)
        if color and color in ACI_TO_HEX:
            return ACI_TO_HEX[color]
    except Exception:
        pass
    return LAYER_COLOR_FALLBACK.get(layer, "#374151")


def _compute_bbox(elements: List[Dict[str, Any]]) -> Optional[Tuple[float, float, float, float]]:
    """计算所有元素的边界框 (min_x, min_y, max_x, max_y)."""
    xs: List[float] = []
    ys: List[float] = []
    for e in elements:
        t = e["type"]
        if t == "LINE":
            xs.extend([e["start"][0], e["end"][0]])
            ys.extend([e["start"][1], e["end"][1]])
        elif t in ("LWPOLYLINE", "POLYLINE", "SPLINE"):
            for px, py in e.get("points", []):
                xs.append(px)
                ys.append(py)
        elif t in ("CIRCLE", "ARC"):
            cx, cy = e["center"]
            r = e["radius"]
            xs.extend([cx - r, cx + r])
            ys.extend([cy - r, cy + r])
        elif t == "ELLIPSE":
            cx, cy = e["center"]
            mx, my = e["major"]
            r = e.get("ratio", 1.0)
            # 近似边界
            maj_len = math.hypot(mx, my)
            xs.extend([cx - maj_len, cx + maj_len])
            ys.extend([cy - maj_len * r, cy + maj_len * r])
        elif t in ("TEXT", "MTEXT", "INSERT"):
            ix, iy = e.get("insert", (0, 0))
            xs.append(ix)
            ys.append(iy)
    if not xs or not ys:
        return None
    return min(xs), min(ys), max(xs), max(ys)


def _render_element(
    elem: Dict[str, Any],
    tx, ty,
    scale: float,
) -> Optional[str]:
    """渲染单个实体为 SVG 字符串."""
    t = elem["type"]
    color = elem["color"]
    # 根据图层类型决定线宽（用地红线/道路红线加粗）
    layer = elem.get("layer", "")
    if "REDL" in layer.upper() or "红线" in layer:
        stroke_width = 2.0
    elif layer in ("A-WALL", "墙体"):
        stroke_width = 1.5
    elif layer in ("A-DOOR", "门", "A-WIND", "窗"):
        stroke_width = 1.2
    elif layer in ("A-AXIS", "轴线"):
        stroke_width = 1.0
    elif "PAVEMENT" in layer.upper() or "LANDSCAPE" in layer.upper():
        stroke_width = 1.0
    else:
        stroke_width = 1.0

    if t == "LINE":
        x1, y1 = elem["start"]
        x2, y2 = elem["end"]
        return (
            f'<line x1="{tx(x1):.2f}" y1="{ty(y1):.2f}" '
            f'x2="{tx(x2):.2f}" y2="{ty(y2):.2f}" '
            f'stroke="{color}" stroke-width="{stroke_width:.2f}"/>'
        )
    elif t in ("LWPOLYLINE", "POLYLINE", "SPLINE"):
        pts = elem.get("points", [])
        if len(pts) < 2:
            return None
        d = " ".join(f"L{tx(x):.2f},{ty(y):.2f}" for x, y in pts)
        d = "M" + d[1:]  # 第一个 L 改 M
        closed = elem.get("closed", False)
        if closed:
            d += " Z"
        return (
            f'<path d="{d}" fill="none" stroke="{color}" '
            f'stroke-width="{stroke_width:.2f}"/>'
        )
    elif t == "CIRCLE":
        cx, cy = elem["center"]
        r = elem["radius"] * scale
        return (
            f'<circle cx="{tx(cx):.2f}" cy="{ty(cy):.2f}" r="{r:.2f}" '
            f'fill="none" stroke="{color}" stroke-width="{stroke_width:.2f}"/>'
        )
    elif t == "ARC":
        cx, cy = elem["center"]
        r = elem["radius"]
        sa = elem["start_angle"]
        ea = elem["end_angle"]
        # 计算起点终点（Y 翻转后角度也变负）
        sx = cx + r * math.cos(sa)
        sy = cy + r * math.sin(sa)
        ex = cx + r * math.cos(ea)
        ey = cy + r * math.sin(ea)
        # 大弧标志
        angle_diff = (ea - sa) % (2 * math.pi)
        large_arc = 1 if angle_diff > math.pi else 0
        return (
            f'<path d="M{tx(sx):.2f},{ty(sy):.2f} '
            f'A{r * scale:.2f},{r * scale:.2f} 0 {large_arc} 0 '
            f'{tx(ex):.2f},{ty(ey):.2f}" '
            f'fill="none" stroke="{color}" stroke-width="{stroke_width:.2f}"/>'
        )
    elif t == "ELLIPSE":
        # 简化为圆（取主轴长度作为半径）
        cx, cy = elem["center"]
        mx, my = elem["major"]
        r = math.hypot(mx, my) * scale
        return (
            f'<circle cx="{tx(cx):.2f}" cy="{ty(cy):.2f}" r="{r:.2f}" '
            f'fill="none" stroke="{color}" stroke-width="{stroke_width:.2f}"/>'
        )
    elif t in ("TEXT", "MTEXT"):
        text = html.escape(elem.get("text", ""))
        if not text:
            return None
        ix, iy = elem.get("insert", (0, 0))
        char_h = elem.get("char_height", 2.5) * scale
        # 简单处理：取第一行
        first_line = text.split("\\P")[0].split("\n")[0]
        # MTEXT 的格式码 \P 是换行
        first_line = first_line.replace("\\P", " ").replace("\\p", " ")
        # 去除格式码 {\fArial|b0|i0|c0|b34|p34;text}
        import re
        first_line = re.sub(r'\{[^}]*?;', '', first_line)
        first_line = first_line.replace('{', '').replace('}', '')
        return (
            f'<text x="{tx(ix):.2f}" y="{ty(iy):.2f}" '
            f'font-size="{char_h:.1f}px" fill="{color}" '
            f'dominant-baseline="hanging">{first_line}</text>'
        )
    elif t == "INSERT":
        ix, iy = elem.get("insert", (0, 0))
        # 画一个小十字标记插入点
        s = 1.0
        return (
            f'<g stroke="{color}" stroke-width="1">'
            f'<line x1="{tx(ix) - s:.2f}" y1="{ty(iy):.2f}" x2="{tx(ix) + s:.2f}" y2="{ty(iy):.2f}"/>'
            f'<line x1="{tx(ix):.2f}" y1="{ty(iy) - s:.2f}" x2="{tx(ix):.2f}" y2="{ty(iy) + s:.2f}"/>'
            f'</g>'
        )
    return None


def _fallback_svg(message: str) -> str:
    """渲染失败时的占位 SVG."""
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 200" '
        f'style="width:100%;height:auto;background:#f3f4f6">'
        f'<rect width="400" height="200" fill="#f3f4f6"/>'
        f'<text x="200" y="100" font-size="14" fill="#9ca3af" '
        f'text-anchor="middle" dominant-baseline="middle">'
        f'{html.escape(message)}</text></svg>'
    )


def has_svg_capability() -> bool:
    """检查是否具备 SVG 渲染能力."""
    return _HAS_EZDXF
