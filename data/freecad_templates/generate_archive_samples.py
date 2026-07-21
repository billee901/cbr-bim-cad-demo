#!/usr/bin/env python3
"""生成示例档案文件用于测试 OCR 流程.

生成:
    - sample_archive_residential.pdf  住宅工程档案（含 BIM 构件）
    - sample_archive_commercial.pdf   商业综合体档案（含 CAD 图层）
    - sample_archive_school.pdf       学校档案（纯文档，manual）

每份档案包含:
    - 项目概况
    - 经济技术指标表（markdown 表格格式）
    - BIM 构件清单 或 CAD 图层信息
    - 设计说明
"""

from pathlib import Path
import fitz  # PyMuPDF


OUTPUT_DIR = Path(__file__).resolve().parent.parent.parent / "data" / "samples"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


def _build_residential_markdown() -> str:
    """住宅工程档案（含 BIM 构件，分类应为 bim）."""
    return """# 建筑工程档案 sample_archive_residential.pdf

## 项目概况

项目名称：广州天河某住宅小区
档案编号：ARC-2026-0001
编制日期：2026年06月

## 经济技术指标表

| 序号 | 指标名称 | 单位 | 数值 |
|------|---------|------|------|
| 1 | 容积率 | - | 2.80 |
| 2 | 建筑密度 | % | 22.5 |
| 3 | 绿地率 | % | 35.0 |
| 4 | 总建筑面积 | m² | 45600 |
| 5 | 用地面积 | m² | 16286 |
| 6 | 建筑高度 | m | 54.0 |
| 7 | 建筑栋数 | 栋 | 6 |
| 8 | 楼层数 | 层 | 15 |

## 建筑构件清单

### BIM 构件统计
- IfcWall（墙）：420 个
- IfcSlab（板）：180 个
- IfcColumn（柱）：240 个
- IfcDoor（门）：96 个
- IfcWindow（窗）：144 个
- IfcSpace（空间）：90 个

## 设计说明

本工程为钢筋混凝土框剪结构，抗震设防烈度7度，使用年限50年。
地下室2层，主要功能为车库。
"""


def _build_commercial_markdown() -> str:
    """商业综合体档案（含 CAD 图层，分类应为 cad）."""
    return """# 建筑工程档案 sample_archive_commercial.pdf

## 项目概况

项目名称：上海浦东某商业综合体
档案编号：ARC-2026-0002
编制日期：2026年03月

## 经济技术指标表

| 序号 | 指标名称 | 单位 | 数值 |
|------|---------|------|------|
| 1 | 容积率 | - | 4.50 |
| 2 | 建筑密度 | % | 38.0 |
| 3 | 绿地率 | % | 20.0 |
| 4 | 总建筑面积 | m² | 82000 |
| 5 | 用地面积 | m² | 18222 |
| 6 | 建筑高度 | m | 98.0 |
| 7 | 建筑栋数 | 栋 | 3 |
| 8 | 楼层数 | 层 | 24 |

## CAD 图层信息
- A-WALL（墙体图层）：380 个实体
- A-DOOR（门图层）：120 个实体
- A-WIND（窗图层）：180 个实体
- A-AXIS（轴线图层）：48 个实体

## 设计说明

本工程为钢结构，抗震设防烈度8度，使用年限50年。
地下室3层，主要功能为商业和设备用房。
"""


def _build_school_markdown() -> str:
    """学校档案（纯文档，分类应为 manual）."""
    return """# 建筑工程档案 sample_archive_school.pdf

## 项目概况

项目名称：北京海淀区某中学
档案编号：ARC-2026-0003
编制日期：2026年09月

## 经济技术指标表

| 序号 | 指标名称 | 单位 | 数值 |
|------|---------|------|------|
| 1 | 容积率 | - | 0.80 |
| 2 | 建筑密度 | % | 15.0 |
| 3 | 绿地率 | % | 45.0 |
| 4 | 总建筑面积 | m² | 12000 |
| 5 | 用地面积 | m² | 15000 |
| 6 | 建筑高度 | m | 18.0 |
| 7 | 建筑栋数 | 栋 | 4 |
| 8 | 楼层数 | 层 | 4 |

## 设计说明

本工程为钢筋混凝土框架结构，抗震设防烈度8度，使用年限50年。
含教学楼、实验楼、图书馆、体育馆四栋建筑。
"""


def _create_pdf(markdown_content: str, output_path: Path) -> None:
    """用 PyMuPDF 创建包含 markdown 文本的 PDF."""
    doc = fitz.open()  # 新建空文档
    page = doc.new_page(width=595, height=842)  # A4 尺寸

    # 简单文本布局：逐行写入
    lines = markdown_content.strip().split("\n")
    y = 50
    for line in lines:
        # 跳过空行
        if not line.strip():
            y += 12
            continue
        # 跳过 markdown 表格分隔线
        if line.startswith("|---") or line.startswith("| ---"):
            y += 8
            continue

        # 标题加粗
        fontsize = 11
        fontname = "helv"
        if line.startswith("# "):
            fontsize = 16
            fontname = "hebo"
            line = line[2:]
        elif line.startswith("## "):
            fontsize = 13
            fontname = "hebo"
            line = line[3:]
        elif line.startswith("### "):
            fontsize = 12
            fontname = "hebo"
            line = line[4:]

        # 写入文本（支持中文）
        try:
            page.insert_text(
                (50, y),
                line,
                fontsize=fontsize,
                fontname=fontname,
                fontsize_normalize=True,
            )
        except Exception:
            # 中文可能需要用内置 CJK 字体
            page.insert_text(
                (50, y),
                line,
                fontsize=fontsize,
                fontname="china-s",  # PyMuPDF 内置简宋
            )
        y += fontsize + 6

        # 换页
        if y > 800:
            page = doc.new_page(width=595, height=842)
            y = 50

    doc.save(str(output_path))
    doc.close()
    print(f"Generated: {output_path}")


def main() -> None:
    _create_pdf(_build_residential_markdown(), OUTPUT_DIR / "sample_archive_residential.pdf")
    _create_pdf(_build_commercial_markdown(), OUTPUT_DIR / "sample_archive_commercial.pdf")
    _create_pdf(_build_school_markdown(), OUTPUT_DIR / "sample_archive_school.pdf")


if __name__ == "__main__":
    main()
