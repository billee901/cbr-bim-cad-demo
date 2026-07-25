"""临时脚本：为 cases.json 补充 BIM / 手动 案例，使案例库真正“混合”。
运行后删除本文件。
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
cases_path = ROOT / "data" / "cases.json"

data = json.loads(cases_path.read_text(encoding="utf-8"))
cases = data["cases"]

existing_ids = {c["case_id"] for c in cases}


def make_bim(i, name, pr, bd, gr, area, h, st):
    cid = f"BIM-{1000 + i}"
    storey_heights = [h / st] * st
    return {
        "case_id": cid,
        "source": "bim",
        "project_name": name,
        "attribute_value": {
            "plot_ratio": pr,
            "building_density": bd,
            "green_ratio": gr,
            "total_floor_area_m2": area,
            "height_m": h,
            "storeys": st,
            "building_count": 1,
        },
        "bim_elements": {
            "element_type_counts": {
                "IfcWall": 120 + i * 10,
                "IfcSlab": 60 + i * 5,
                "IfcColumn": 80 + i * 4,
                "IfcDoor": 90 + i * 6,
                "IfcWindow": 150 + i * 8,
            },
            "storey_heights": storey_heights,
            "total_elements": 500 + i * 33,
        },
        "cad_indicators": None,
    }


def make_manual(i, name, pr, bd, gr, area, h, st):
    cid = f"MAN-{2000 + i}"
    return {
        "case_id": cid,
        "source": "manual",
        "project_name": name,
        "attribute_value": {
            "plot_ratio": pr,
            "building_density": bd,
            "green_ratio": gr,
            "total_floor_area_m2": area,
            "height_m": h,
            "storeys": st,
            "building_count": 1,
        },
        "bim_elements": None,
        "cad_indicators": None,
    }


bim_specs = [
    ("示例 BIM 住宅 A", 3.2, 0.25, 0.35, 86000, 96, 26),
    ("示例 BIM 商业 B", 5.0, 0.40, 0.15, 150000, 165, 38),
    ("示例 BIM 学校 C", 1.1, 0.18, 0.40, 40000, 24, 6),
    ("示例 BIM 医院 D", 2.0, 0.30, 0.30, 95000, 60, 15),
    ("示例 BIM 厂房 E", 1.5, 0.45, 0.20, 70000, 30, 8),
]
manual_specs = [
    ("示例手册 文化中心 F", 2.8, 0.35, 0.25, 60000, 45, 12),
    ("示例手册 体育馆 G", 1.8, 0.30, 0.30, 55000, 35, 9),
    ("示例手册 图书馆 H", 2.2, 0.28, 0.35, 48000, 28, 7),
    ("示例手册 会展中心 I", 3.5, 0.42, 0.18, 120000, 50, 14),
    ("示例手册 办公楼 J", 4.5, 0.38, 0.22, 110000, 120, 28),
]

added = 0
for i, spec in enumerate(bim_specs, start=1):
    c = make_bim(i, *spec)
    if c["case_id"] not in existing_ids:
        cases.append(c)
        existing_ids.add(c["case_id"])
        added += 1

for i, spec in enumerate(manual_specs, start=1):
    c = make_manual(i, *spec)
    if c["case_id"] not in existing_ids:
        cases.append(c)
        existing_ids.add(c["case_id"])
        added += 1

data["cases"] = cases
cases_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"added {added} cases, total {len(cases)}")
