"""
FreeCAD 脚本 — 生成示例 IFC 文件（BIM 来源案例）.

用法:
    # 在 FreeCAD Python 控制台中运行，或独立调用：
    freecad --headless generate_ifc.py

    # 也可在普通 Python（已装 IfcOpenShell）中运行：
    python3 generate_ifc.py

设计:
    - 不依赖 FreeCAD 也能运行（用 ifcopenshell 直接构造）
    - 输出: ../samples/sample_bim_commercial.ifc (商业综合体)
    - 输出: ../samples/sample_bim_office.ifc (办公楼)
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

# 输出目录
OUTPUT_DIR = Path(__file__).resolve().parent.parent / "samples"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def generate_sample_ifc(
    output_path: str,
    project_name: str = "Demo Commercial Building",
    storeys: int = 5,
    walls_per_storey: int = 8,
    slabs_per_storey: int = 1,
    columns_per_storey: int = 4,
    doors_per_storey: int = 4,
    windows_per_storey: int = 6,
):
    """生成示例 IFC 文件.

    如果 ifcopenshell 不可用，会跳过生成并提示用户.
    """
    try:
        import ifcopenshell
        from ifcopenshell.api import run
        from ifcopenshell.api.root import create_entity
    except ImportError:
        print(
            "[SKIP] ifcopenshell 未安装 — 无法生成示例 IFC.\n"
            "       安装: pip install ifcopenshell\n"
            "       或:    brew install ifcopenshell",
            file=sys.stderr,
        )
        return False

    # 创建 IFC4 模型
    model = ifcopenshell.api.run("root.create_model", ifc.FILE_SCHEMA("IFC4"))

    # 单位制（米）
    run("unit.assign_unit", model, length={"is_length": True, "name": "METRE"})

    # 创建 Project / Site / Building
    project = run("root.create_entity", model, ifc_class="IfcProject", name=project_name)
    site = run("root.create_entity", model, ifc_class="IfcSite", name="Site")
    building = run("root.create_entity", model, ifc_class="IfcBuilding", name="Building")

    run("aggregate.assign_object", model, product=site, relating_object=project)
    run("aggregate.assign_object", model, product=building, relating_object=site)

    # 楼层
    storey_objs = []
    for i in range(storeys):
        elev = 4.0 * i
        storey = run(
            "root.create_entity",
            model,
            ifc_class="IfcBuildingStorey",
            name=f"F{i + 1}",
        )
        storey.Elevation = elev
        run("aggregate.assign_object", model, product=storey, relating_object=building)
        storey_objs.append(storey)

    # 创建墙 / 板 / 柱 / 门 / 窗
    for i, storey in enumerate(storey_objs):
        # 墙
        for j in range(walls_per_storey):
            wall = run(
                "root.create_entity", model,
                ifc_class="IfcWall", name=f"W-{i+1}-{j+1}",
            )
            run("aggregate.assign_object", model, product=wall, relating_object=storey)
        # 板
        for j in range(slabs_per_storey):
            slab = run(
                "root.create_entity", model,
                ifc_class="IfcSlab", name=f"S-{i+1}-{j+1}",
            )
            run("aggregate.assign_object", model, product=slab, relating_object=storey)
        # 柱
        for j in range(columns_per_storey):
            col = run(
                "root.create_entity", model,
                ifc_class="IfcColumn", name=f"C-{i+1}-{j+1}",
            )
            run("aggregate.assign_object", model, product=col, relating_object=storey)
        # 门
        for j in range(doors_per_storey):
            door = run(
                "root.create_entity", model,
                ifc_class="IfcDoor", name=f"D-{i+1}-{j+1}",
            )
            run("aggregate.assign_object", model, product=door, relating_object=storey)
        # 窗
        for j in range(windows_per_storey):
            win = run(
                "root.create_entity", model,
                ifc_class="IfcWindow", name=f"Win-{i+1}-{j+1}",
            )
            run("aggregate.assign_object", model, product=win, relating_object=storey)

    # 写出
    model.write(output_path)
    print(f"[OK] IFC written: {output_path}")
    return True


def main():
    # 1. 商业综合体
    generate_sample_ifc(
        str(OUTPUT_DIR / "sample_bim_commercial.ifc"),
        project_name="Demo Commercial Complex",
        storeys=5, walls_per_storey=10, slabs_per_storey=1,
        columns_per_storey=6, doors_per_storey=6, windows_per_storey=8,
    )

    # 2. 办公楼
    generate_sample_ifc(
        str(OUTPUT_DIR / "sample_bim_office.ifc"),
        project_name="Demo Office Tower",
        storeys=8, walls_per_storey=12, slabs_per_storey=1,
        columns_per_storey=8, doors_per_storey=8, windows_per_storey=12,
    )

    # 3. 工业厂房（单层大空间）
    generate_sample_ifc(
        str(OUTPUT_DIR / "sample_bim_factory.ifc"),
        project_name="Demo Industrial Factory",
        storeys=1, walls_per_storey=20, slabs_per_storey=1,
        columns_per_storey=20, doors_per_storey=6, windows_per_storey=12,
    )


if __name__ == "__main__":
    main()
