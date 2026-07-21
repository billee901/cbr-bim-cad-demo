"""
FreeCAD / ezdxf 脚本 — 生成示例 DXF 文件（CAD 来源案例）.

用法:
    # 在 FreeCAD 或 Python 中运行：
    python3 generate_dxf.py

设计:
    - 不依赖 FreeCAD（用 ezdxf 直接构造）
    - 三种建筑类型图形有明显差异：
      * 住宅小区：8 栋点式住宅楼（2x4 排列）+ 中央花园
      * 学校：3 栋教学楼 + 操场跑道 + 篮球场
      * 医院：H 型门诊楼主楼 + 住院部 + 停车场
    - 输出到 ../samples/ 目录
"""

from __future__ import annotations

import math
import os
import sys
from pathlib import Path

OUTPUT_DIR = Path(__file__).resolve().parent.parent / "samples"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def _setup_layers(doc):
    """创建中国设计院风格图层."""
    layers = {
        "A-WALL":      {"color": 7,  "desc": "墙体"},
        "A-DOOR":      {"color": 3,  "desc": "门"},
        "A-WIND":      {"color": 4,  "desc": "窗"},
        "A-AXIS":      {"color": 1,  "desc": "轴线"},
        "A-ROOF":      {"color": 6,  "desc": "屋顶"},
        "A-SITE-REDL": {"color": 1,  "desc": "用地红线"},
        "A-ROAD-REDL": {"color": 2,  "desc": "道路红线"},
        "A-ECON-TEXT": {"color": 2,  "desc": "经济技术指标"},
        "A-PAVEMENT":  {"color": 8,  "desc": "铺装"},
        "A-LANDSCAPE": {"color": 5,  "desc": "景观"},
    }
    for name, info in layers.items():
        if name not in doc.layers:
            doc.layers.add(name, color=info["color"])
    chinese_layers = {"墙体": 7, "门": 3, "窗": 4, "轴线": 1, "经济技术指标": 2}
    for name, color in chinese_layers.items():
        if name not in doc.layers:
            doc.layers.add(name, color=color)


def _add_building(msp, x, y, w, h, label=None):
    """在 (x,y) 位置添加一栋建筑（矩形+墙体细节+门窗）."""
    pts = [(x, y), (x + w, y), (x + w, y + h), (x, y + h), (x, y)]
    msp.add_lwpolyline(pts, close=True, dxfattribs={"layer": "A-WALL"})

    # 内墙分隔
    for dx in range(5, int(w), 5):
        msp.add_line((x + dx, y), (x + dx, y + h), dxfattribs={"layer": "A-WALL"})
    for dy in range(5, int(h), 5):
        msp.add_line((x, y + dy), (x + w, y + dy), dxfattribs={"layer": "A-WALL"})

    # 门（底部中间）
    door_x = x + w / 2
    door_pts = [
        (door_x - 0.5, y), (door_x + 0.5, y),
        (door_x + 0.5, y + 1), (door_x - 0.5, y + 1), (door_x - 0.5, y),
    ]
    msp.add_lwpolyline(door_pts, close=True, dxfattribs={"layer": "A-DOOR"})

    # 窗（左右两侧各一个）
    for wx, offset in [(x, 0.3), (x + w, -0.3)]:
        win_pts = [
            (wx, y + 2), (wx + offset, y + 2),
            (wx + offset, y + 3.5), (wx, y + 3.5), (wx, y + 2),
        ]
        msp.add_lwpolyline(win_pts, close=True, dxfattribs={"layer": "A-WIND"})

    # 轴线（十字）
    msp.add_line((x - 5, y - 5), (x + w + 5, y - 5), dxfattribs={"layer": "A-AXIS"})
    msp.add_line((x - 5, y - 5), (x - 5, y + h + 5), dxfattribs={"layer": "A-AXIS"})

    if label:
        msp.add_mtext(label, dxfattribs={
            "layer": "A-ECON-TEXT",
            "insert": (x + w / 2, y + h + 2),
            "char_height": 2.0,
        })


def _add_runway(msp, cx, cy, rx, ry):
    """在 (cx,cy) 添加操场跑道（椭圆环）."""
    outer_pts = []
    inner_pts = []
    track_w = 4
    for i in range(73):
        angle = i * 5 * math.pi / 180
        outer_pts.append((cx + rx * math.cos(angle), cy + ry * math.sin(angle)))
        inner_pts.append((cx + (rx - track_w) * math.cos(angle), cy + (ry - track_w) * math.sin(angle)))
    outer_pts.append(outer_pts[0])
    inner_pts.append(inner_pts[0])
    msp.add_lwpolyline(outer_pts, close=True, dxfattribs={"layer": "A-PAVEMENT"})
    msp.add_lwpolyline(inner_pts, close=True, dxfattribs={"layer": "A-PAVEMENT"})


def _add_econ_text(msp, x, y, lines):
    """在 (x,y) 起始位置添加经济技术指标文本块."""
    for i, text in enumerate(lines):
        msp.add_mtext(text, dxfattribs={
            "layer": "A-ECON-TEXT",
            "insert": (x, y - i * 3),
            "char_height": 2.0,
        })


def generate_residential(output_path: str):
    """住宅小区 — 8 栋点式住宅楼."""
    import ezdxf
    doc = ezdxf.new("R2010", setup=True)
    msp = doc.modelspace()
    _setup_layers(doc)

    redline = [(0, 0), (200, 0), (200, 150), (0, 150), (0, 0)]
    msp.add_lwpolyline(redline, close=True, dxfattribs={"layer": "A-SITE-REDL"})

    msp.add_line((0, 75), (200, 75), dxfattribs={"layer": "A-ROAD-REDL"})
    msp.add_line((100, 0), (100, 150), dxfattribs={"layer": "A-ROAD-REDL"})

    building_w, building_h = 30, 12
    positions = [
        (20, 90), (60, 90), (120, 90), (160, 90),
        (20, 30), (60, 30), (120, 30), (160, 30),
    ]
    for i, (x, y) in enumerate(positions):
        _add_building(msp, x, y, building_w, building_h, label=f"住宅 {i + 1}#")

    # 中央花园（树冠）
    for cx, cy, r in [(50, 75, 5), (80, 75, 4), (140, 75, 6), (170, 75, 4)]:
        pts = []
        for i in range(37):
            angle = i * 10 * math.pi / 180
            pts.append((cx + r * math.cos(angle), cy + r * math.sin(angle)))
        pts.append(pts[0])
        msp.add_lwpolyline(pts, close=True, dxfattribs={"layer": "A-LANDSCAPE"})

    _add_econ_text(msp, 210, 140, [
        "项目名称: 上海浦东某住宅小区",
        "用地面积: 22143.00",
        "总建筑面积: 62000.00",
        "容积率: 2.8",
        "建筑密度: 22%",
        "绿地率: 38%",
        "建筑高度: 80m",
        "建筑栋数: 8",
    ])

    doc.saveas(output_path)
    print(f"[OK] DXF written (residential): {output_path}")
    return True


def generate_school(output_path: str):
    """学校 — 3 栋教学楼 + 操场跑道."""
    import ezdxf
    doc = ezdxf.new("R2010", setup=True)
    msp = doc.modelspace()
    _setup_layers(doc)

    redline = [(0, 0), (180, 0), (180, 120), (0, 120), (0, 0)]
    msp.add_lwpolyline(redline, close=True, dxfattribs={"layer": "A-SITE-REDL"})

    building_w, building_h = 40, 15
    positions = [(15, 90), (70, 90), (125, 90)]
    for i, (x, y) in enumerate(positions):
        _add_building(msp, x, y, building_w, building_h, label=f"教学楼 {chr(65 + i)}")

    _add_runway(msp, 90, 35, 50, 30)

    # 足球场
    field_pts = [(60, 20), (120, 20), (120, 50), (60, 50), (60, 20)]
    msp.add_lwpolyline(field_pts, close=True, dxfattribs={"layer": "A-PAVEMENT"})

    # 主入口
    msp.add_line((85, 0), (85, 10), dxfattribs={"layer": "A-ROAD-REDL"})
    msp.add_line((95, 0), (95, 10), dxfattribs={"layer": "A-ROAD-REDL"})
    msp.add_mtext("主入口", dxfattribs={
        "layer": "A-ECON-TEXT",
        "insert": (90, -3),
        "char_height": 2.0,
    })

    # 篮球场
    bball_pts = [(140, 20), (170, 20), (170, 35), (140, 35), (140, 20)]
    msp.add_lwpolyline(bball_pts, close=True, dxfattribs={"layer": "A-PAVEMENT"})

    _add_econ_text(msp, 185, 110, [
        "项目名称: 杭州西湖某学校教学楼",
        "用地面积: 15417.00",
        "总建筑面积: 18500.00",
        "容积率: 1.2",
        "建筑密度: 18%",
        "绿地率: 42%",
        "建筑高度: 24m",
        "建筑栋数: 3",
    ])

    doc.saveas(output_path)
    print(f"[OK] DXF written (school): {output_path}")
    return True


def generate_hospital(output_path: str):
    """医院 — H 型门诊楼主楼 + 住院部 + 停车场."""
    import ezdxf
    doc = ezdxf.new("R2010", setup=True)
    msp = doc.modelspace()
    _setup_layers(doc)

    redline = [(0, 0), (200, 0), (200, 180), (0, 180), (0, 0)]
    msp.add_lwpolyline(redline, close=True, dxfattribs={"layer": "A-SITE-REDL"})

    # H 型门诊楼
    _add_building(msp, 30, 60, 40, 60, label="门诊西翼")
    _add_building(msp, 130, 60, 40, 60, label="门诊东翼")

    # 连廊
    corridor_pts = [(70, 80), (130, 80), (130, 100), (70, 100), (70, 80)]
    msp.add_lwpolyline(corridor_pts, close=True, dxfattribs={"layer": "A-WALL"})

    # 主入口
    msp.add_line((95, 50), (95, 60), dxfattribs={"layer": "A-DOOR"})
    msp.add_line((105, 50), (105, 60), dxfattribs={"layer": "A-DOOR"})
    canopy_pts = [(90, 50), (110, 50), (110, 45), (90, 45), (90, 50)]
    msp.add_lwpolyline(canopy_pts, close=True, dxfattribs={"layer": "A-ROOF"})

    msp.add_mtext("急诊入口", dxfattribs={
        "layer": "A-ECON-TEXT",
        "insert": (175, 70),
        "char_height": 2.0,
    })

    # 住院部
    _add_building(msp, 60, 140, 80, 25, label="住院部")

    # 停车场
    for i in range(5):
        y = 20 + i * 8
        msp.add_line((10, y), (25, y), dxfattribs={"layer": "A-PAVEMENT"})
        msp.add_line((10, y + 6), (25, y + 6), dxfattribs={"layer": "A-PAVEMENT"})

    # 水池
    pts = []
    for i in range(37):
        angle = i * 10 * math.pi / 180
        pts.append((170 + 10 * math.cos(angle), 140 + 8 * math.sin(angle)))
    pts.append(pts[0])
    msp.add_lwpolyline(pts, close=True, dxfattribs={"layer": "A-LANDSCAPE"})

    _add_econ_text(msp, 210, 170, [
        "项目名称: 成都金牛某医院门诊楼",
        "用地面积: 19000.00",
        "总建筑面积: 38000.00",
        "容积率: 2.0",
        "建筑密度: 28%",
        "绿地率: 32%",
        "建筑高度: 48m",
        "建筑栋数: 1",
    ])

    doc.saveas(output_path)
    print(f"[OK] DXF written (hospital): {output_path}")
    return True


def main():
    try:
        import ezdxf  # noqa: F401
    except ImportError:
        print(
            "[SKIP] ezdxf 未安装 — 无法生成示例 DXF.\n"
            "       安装: pip install ezdxf",
            file=sys.stderr,
        )
        return

    generate_residential(str(OUTPUT_DIR / "sample_cad_residential.dxf"))
    generate_school(str(OUTPUT_DIR / "sample_cad_school.dxf"))
    generate_hospital(str(OUTPUT_DIR / "sample_cad_hospital.dxf"))


if __name__ == "__main__":
    main()
