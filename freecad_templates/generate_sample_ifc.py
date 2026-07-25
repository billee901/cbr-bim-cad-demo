"""生成最小示例 IFC（墙体 + 楼板 + 柱），用于演示 BIM 解析流程。

依赖: pip install ifcopenshell
运行: python3 freecad_templates/generate_sample_ifc.py
输出: data/samples/sample_building.ifc

说明: 本项目 BIM 解析使用 ifcopenshell（无需 FreeCAD GUI）。
该脚本在拥有 ifcopenshell 的环境下一键产出可被 bim_extractor 解析的真实 IFC。
"""

import sys
from pathlib import Path

try:
    import ifcopenshell
    from ifcopenshell import guid
except ImportError:
    print("需要 ifcopenshell: pip install ifcopenshell")
    sys.exit(1)

OUT = Path(__file__).resolve().parent.parent / "data" / "samples" / "sample_building.ifc"


def create_extruded_solid(f, length, thickness, height):
    """创建一个沿 Z 轴拉伸的长方体实体（用于墙/柱）。"""
    profile = f.createIfcRectangleProfileDef(
        ProfileType="AREA", XDim=float(length), YDim=float(thickness)
    )
    return f.createIfcExtrudedAreaSolid(
        SweptArea=profile,
        Position=f.createIfcAxis2Placement3D(
            Location=f.createIfcCartesianPoint((0.0, 0.0, 0.0))
        ),
        ExtrudedDirection=f.createIfcDirection((0.0, 0.0, 1.0)),
        Depth=float(height),
    )


def create_wall(f, ctx, storey, name, length, thickness, height, origin):
    wall = f.createIfcWallStandardCase(
        GlobalId=guid.new(), Name=name, Description="承重墙"
    )
    placement = f.createIfcLocalPlacement(
        RelativePlacement=f.createIfcAxis2Placement3D(
            Location=f.createIfcCartesianPoint(origin)
        )
    )
    rep = f.createIfcShapeRepresentation(
        ContextOfItems=ctx,
        RepresentationIdentifier="Body",
        RepresentationType="SweptSolid",
        Items=[create_extruded_solid(f, length, thickness, height)],
    )
    prod_def = f.createIfcProductDefinitionShape(Representations=[rep])
    wall.ObjectPlacement = placement
    wall.Representation = prod_def
    f.createIfcRelContainedInSpatialStructure(
        GlobalId=guid.new(),
        RelatingStructure=storey,
        RelatedElements=[wall],
    )
    return wall


def create_slab(f, ctx, storey, name, length, width, thickness):
    slab = f.createIfcSlab(GlobalId=guid.new(), Name=name, PredefinedType="FLOOR")
    placement = f.createIfcLocalPlacement(
        RelativePlacement=f.createIfcAxis2Placement3D(
            Location=f.createIfcCartesianPoint((0.0, 0.0, 0.0))
        )
    )
    profile = f.createIfcRectangleProfileDef(
        ProfileType="AREA", XDim=float(length), YDim=float(width)
    )
    solid = f.createIfcExtrudedAreaSolid(
        SweptArea=profile,
        Position=f.createIfcAxis2Placement3D(
            Location=f.createIfcCartesianPoint((0.0, 0.0, 0.0))
        ),
        ExtrudedDirection=f.createIfcDirection((0.0, 0.0, 1.0)),
        Depth=float(thickness),
    )
    rep = f.createIfcShapeRepresentation(
        ContextOfItems=ctx,
        RepresentationIdentifier="Body",
        RepresentationType="SweptSolid",
        Items=[solid],
    )
    slab.ObjectPlacement = placement
    slab.Representation = f.createIfcProductDefinitionShape(Representations=[rep])
    f.createIfcRelContainedInSpatialStructure(
        GlobalId=guid.new(), RelatingStructure=storey, RelatedElements=[slab]
    )
    return slab


def create_column(f, ctx, storey, name, x, y, height):
    col = f.createIfcColumn(GlobalId=guid.new(), Name=name)
    placement = f.createIfcLocalPlacement(
        RelativePlacement=f.createIfcAxis2Placement3D(
            Location=f.createIfcCartesianPoint((x, y, 0.0))
        )
    )
    rep = f.createIfcShapeRepresentation(
        ContextOfItems=ctx,
        RepresentationIdentifier="Body",
        RepresentationType="SweptSolid",
        Items=[create_extruded_solid(f, 0.4, 0.4, height)],
    )
    col.ObjectPlacement = placement
    col.Representation = f.createIfcProductDefinitionShape(Representations=[rep])
    f.createIfcRelContainedInSpatialStructure(
        GlobalId=guid.new(), RelatingStructure=storey, RelatedElements=[col]
    )
    return col


def main():
    f = ifcopenshell.file(schema="IFC4")

    owner = f.createIfcOwnerHistory(
        OwningUser=f.createIfcPersonAndOrganization(
            ThePerson=f.createIfcPerson(),
            TheOrganization=f.createIfcOrganization(Name="CBR-Demo"),
        ),
        OwningApplication=f.createIfcApplication(
            ApplicationDeveloper=f.createIfcOrganization(Name="CBR-Demo"),
            Version="1.0",
            ApplicationFullName="CBR BIM/CAD Demo",
            ApplicationIdentifier="cbr-bim-cad",
        ),
        State="READONLY",
        ChangeAction="NOCHANGE",
        LastModifiedDate=0,
        LastModifyingUser=f.createIfcPerson(),
        LastModifyingApplication=f.createIfcApplication(
            ApplicationDeveloper=f.createIfcOrganization(Name="CBR-Demo"),
            Version="1.0",
            ApplicationFullName="CBR BIM/CAD Demo",
            ApplicationIdentifier="cbr-bim-cad",
        ),
        CreationDate=0,
    )

    ctx = f.createIfcGeometricRepresentationContext(
        ContextIdentifier="Model",
        ContextType="Model",
        CoordinateSpaceDimension=3,
        Precision=1e-5,
        WorldCoordinateSystem=f.createIfcAxis2Placement3D(
            Location=f.createIfcCartesianPoint((0.0, 0.0, 0.0))
        ),
        TrueNorth=f.createIfcDirection((0.0, 1.0, 0.0)),
    )

    project = f.createIfcProject(GlobalId=guid.new(), Name="SampleProject", OwnerHistory=owner)
    site = f.createIfcSite(GlobalId=guid.new(), Name="SampleSite", OwnerHistory=owner)
    building = f.createIfcBuilding(GlobalId=guid.new(), Name="SampleBuilding", OwnerHistory=owner)
    storey = f.createIfcBuildingStorey(
        GlobalId=guid.new(), Name="Level1", Elevation=0.0, OwnerHistory=owner
    )
    f.createIfcRelAggregates(
        GlobalId=guid.new(), RelatingObject=project, RelatedObjects=[site]
    )
    f.createIfcRelAggregates(
        GlobalId=guid.new(), RelatingObject=site, RelatedObjects=[building]
    )
    f.createIfcRelAggregates(
        GlobalId=guid.new(), RelatingObject=building, RelatedObjects=[storey]
    )

    # 4 面墙围合 10m x 8m 平面
    L, W, H = 10.0, 8.0, 3.0
    create_wall(f, ctx, storey, "Wall-1", L, 0.2, H, (0.0, 0.0, 0.0))
    create_wall(f, ctx, storey, "Wall-2", L, 0.2, H, (0.0, W, 0.0))
    create_wall(f, ctx, storey, "Wall-3", 0.2, W, H, (0.0, 0.0, 0.0))
    create_wall(f, ctx, storey, "Wall-4", 0.2, W, H, (L, 0.0, 0.0))
    # 楼板
    create_slab(f, ctx, storey, "Slab-1", L, W, 0.15)
    # 4 根角柱
    for i, (cx, cy) in enumerate([(0.2, 0.2), (L - 0.2, 0.2), (0.2, W - 0.2), (L - 0.2, W - 0.2)]):
        create_column(f, ctx, storey, f"Column-{i+1}", cx, cy, H)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    f.write(str(OUT))
    print(f"已生成示例 IFC: {OUT}")


if __name__ == "__main__":
    main()
