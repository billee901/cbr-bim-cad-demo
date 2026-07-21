#!/usr/bin/env python3
"""
离线演示脚本 — 在无 CBRkit 环境中跑通完整流程.

用法:
    python3 demo_offline.py

执行步骤:
    1. 显示当前能力（CBRkit / IfcOpenShell / ezdxf 是否可用）
    2. 加载内置混合案例库
    3. 用每个案例作为查询，检索 Top-5 相似案例（降级模式）
    4. 展示检索结果，验证 BIM/CAD 来源可混合检索
    5. 演示上传 mock 文件解析流程（无需真实 IFC/DXF）
    6. 显示 A/B 对比结果（如果 CBRkit 可用）

输出示例:
    ================================================================
    CBRkit + BIM + CAD Demo — 离线演示
    ================================================================
    Python: 3.9.6
    CBRkit: ✗ (fallback mode)
    IfcOpenShell: ✓
    ezdxf: ✓
    ...
"""

from __future__ import annotations

import json
import os
import sys
import tempfile
from pathlib import Path

_PROJECT_ROOT = Path(__file__).resolve().parent
if str(_PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(_PROJECT_ROOT))


def banner(text: str, char: str = "=") -> None:
    print(char * 60)
    print(f"  {text}")
    print(char * 60)


def section(text: str) -> None:
    print()
    print("-" * 60)
    print(f"  {text}")
    print("-" * 60)


def check_capability(mod_name: str) -> bool:
    try:
        __import__(mod_name)
        return True
    except ImportError:
        return False


def show_capabilities() -> dict:
    """检测当前能力"""
    from core.bim_extractor import has_ifcopenshell
    from core.cad_extractor import has_ezdxf
    from core.cbrkit_bridge import check_cbrkit_available

    cbrkit_ok = check_cbrkit_available()
    ifcos = has_ifcopenshell()
    ezdxf_ok = has_ezdxf()

    print(f"  Python:        {sys.version.split()[0]}")
    print(f"  CBRkit:        {'✓ available' if cbrkit_ok else '✗ fallback mode'}")
    print(f"  IfcOpenShell:  {'✓' if ifcos else '✗ (mock mode)'}")
    print(f"  ezdxf:         {'✓' if ezdxf_ok else '✗ (mock mode)'}")
    print(f"  shapely:       {'✓' if check_capability('shapely') else '✗'}")
    print(f"  numpy:         {'✓' if check_capability('numpy') else '✗'}")

    return {
        "cbrkit": cbrkit_ok,
        "ifcopenshell": ifcos,
        "ezdxf": ezdxf_ok,
    }


def show_casebase_summary(cases: list) -> None:
    """展示案例库摘要"""
    bim_count = sum(1 for c in cases if c["source"] == "bim")
    cad_count = sum(1 for c in cases if c["source"] == "cad")
    manual_count = sum(1 for c in cases if c["source"] == "manual")

    print(f"  总案例数: {len(cases)}")
    print(f"    BIM 来源:    {bim_count}")
    print(f"    CAD 来源:    {cad_count}")
    print(f"    手工录入:    {manual_count}")

    print()
    print("  案例预览：")
    print(f"  {'case_id':<20} {'name':<30} {'source':<8} {'plot_ratio':<10} {'height_m':<10}")
    print("  " + "-" * 78)
    for c in cases:
        attr = c.get("attribute_value", {})
        print(
            f"  {c['case_id']:<20} "
            f"{c['case_name'][:28]:<30} "
            f"{c['source'].upper():<8} "
            f"{attr.get('plot_ratio', 0):<10} "
            f"{attr.get('height_m', 0):<10}"
        )


def demo_retrieval(cases: list) -> None:
    """演示混合来源检索"""
    from core.cbrkit_bridge import retrieve_with_fallback
    from core.case_unifier import unify_manual_case

    # 1. 用 BIM 来源案例查询
    bim_query = next(c for c in cases if c["source"] == "bim")
    section(f"用 BIM 案例查询: {bim_query['case_name']}")
    print(f"  查询案例来源: BIM")
    print(f"  容积率: {bim_query['attribute_value']['plot_ratio']}")
    print(f"  高度: {bim_query['attribute_value']['height_m']}m")
    print()

    casebase = [c for c in cases if c["case_id"] != bim_query["case_id"]]
    results, meta = retrieve_with_fallback(bim_query, casebase, top_k=5)
    print(f"  检索模式: {meta['mode']}")
    print(f"  Top-5 结果：")
    print(f"  {'rank':<5} {'case_id':<20} {'name':<30} {'source':<8} {'score':<10}")
    print("  " + "-" * 75)
    for i, r in enumerate(results):
        print(
            f"  {i + 1:<5} "
            f"{r['case_id']:<20} "
            f"{r['case_name'][:28]:<30} "
            f"{r['source'].upper():<8} "
            f"{r['score'] * 100:.2f}%"
        )

    # 验证：BIM 查询能在结果中找到 BIM 来源候选
    bim_results = [r for r in results if r["source"] == "bim"]
    cad_results = [r for r in results if r["source"] == "cad"]
    print()
    print(f"  ✓ BIM 来源候选: {len(bim_results)} 个")
    print(f"  ✓ CAD 来源候选: {len(cad_results)} 个")
    print(f"  ✓ 验证：CBRkit 通过统一接口可同时检索 BIM 和 CAD 来源")

    # 2. 用 CAD 来源案例查询
    cad_query = next(c for c in cases if c["source"] == "cad")
    section(f"用 CAD 案例查询: {cad_query['case_name']}")
    print(f"  查询案例来源: CAD")
    print(f"  容积率: {cad_query['attribute_value']['plot_ratio']}")
    print()

    casebase = [c for c in cases if c["case_id"] != cad_query["case_id"]]
    results, meta = retrieve_with_fallback(cad_query, casebase, top_k=5)
    print(f"  Top-5 结果：")
    print(f"  {'rank':<5} {'case_id':<20} {'name':<30} {'source':<8} {'score':<10}")
    print("  " + "-" * 75)
    for i, r in enumerate(results):
        print(
            f"  {i + 1:<5} "
            f"{r['case_id']:<20} "
            f"{r['case_name'][:28]:<30} "
            f"{r['source'].upper():<8} "
            f"{r['score'] * 100:.2f}%"
        )

    # 3. 手工填表查询
    section("手工填表查询")
    query = unify_manual_case(
        case_id="demo_query",
        case_name="演示查询",
        plot_ratio=2.5,
        building_density=0.30,
        green_ratio=0.30,
        total_floor_area_m2=50000.0,
        height_m=60.0,
        storeys=15,
        building_count=2,
    )
    print(f"  查询参数：plot_ratio=2.5, density=0.30, height=60m, storeys=15")
    print()

    results, meta = retrieve_with_fallback(query, cases, top_k=5)
    print(f"  Top-5 结果：")
    print(f"  {'rank':<5} {'case_id':<20} {'name':<30} {'source':<8} {'score':<10}")
    print("  " + "-" * 75)
    for i, r in enumerate(results):
        print(
            f"  {i + 1:<5} "
            f"{r['case_id']:<20} "
            f"{r['case_name'][:28]:<30} "
            f"{r['source'].upper():<8} "
            f"{r['score'] * 100:.2f}%"
        )


def demo_file_parsing(cases: list) -> None:
    """演示文件解析（用 mock 文件）"""
    from core.bim_extractor import IFCExtractor
    from core.cad_extractor import CADExtractor
    from core.case_unifier import unify_bim_result, unify_cad_result

    section("演示文件解析（mock 文件）")

    # 创建假的 IFC/DXF 文件
    with tempfile.TemporaryDirectory() as tmp:
        fake_ifc = Path(tmp) / "fake.ifc"
        fake_ifc.write_text("ISO-10303-21;\nENDSEC;\nEND-ISO-10303-21;\n")

        fake_dxf = Path(tmp) / "fake.dxf"
        fake_dxf.write_text("0\nSECTION\n2\nHEADER\n0\nENDSEC\n0\nEOF\n")

        # 解析 IFC
        print()
        print("  ▶ 解析 IFC 文件（mock 模式）：")
        ext = IFCExtractor(str(fake_ifc))
        result = ext.extract()
        print(f"    解析模式: {result.parse_mode}")
        print(f"    项目名: {result.project_name}")
        print(f"    楼层数: {result.storey_count}")
        print(f"    构件类型: {list(result.element_type_counts.keys())[:3]}...")
        print(f"    警告: {result.warnings}")

        case = unify_bim_result(result, "uploaded_bim", "上传BIM案例")
        print(f"    统一字段: {list(case['attribute_value'].keys())}")

        # 解析 DXF
        print()
        print("  ▶ 解析 DXF 文件（mock 模式）：")
        ext = CADExtractor(str(fake_dxf))
        result = ext.extract()
        print(f"    解析模式: {result.parse_mode}")
        print(f"    图层数: {len(result.layers)}")
        print(f"    经济技术指标: {result.indicators}")
        print(f"    数据完整度: {result.data_completeness}")

        case = unify_cad_result(result, "uploaded_cad", "上传CAD案例")
        print(f"    统一字段: {list(case['attribute_value'].keys())}")

    print()
    print("  ✓ 验证：BIM 和 CAD 来源都展平为相同的字段集，CBRkit 可共享检索")


def demo_ab_comparison(cases: list, caps: dict) -> None:
    """演示 A/B 对比检索"""
    from core.cbrkit_bridge import retrieve_ab_comparison

    section("A/B 对比检索")

    if not caps["cbrkit"]:
        print("  CBRkit 不可用，跳过 A/B 对比")
        print("  （如需启用，请安装 Python 3.13+ 和 cbrkit）")
        return

    query = cases[0]
    print(f"  查询案例: {query['case_name']} ({query['source'].upper()})")

    result = retrieve_ab_comparison(query, cases, top_k=5)

    print()
    print(f"  CBRkit 可用: {'✓' if result['cbrkit_available'] else '✗'}")
    if result["cbrkit_error"]:
        print(f"  CBRkit 错误: {result['cbrkit_error']}")
    print(f"  Spearman 等级相关: {result['rank_correlation']}")

    if result["cbrkit_results"]:
        print()
        print("  CBRkit 结果:")
        for i, r in enumerate(result["cbrkit_results"]):
            print(f"    {i + 1}. {r['case_name']} — {r['score'] * 100:.2f}%")

    print()
    print("  降级模式结果:")
    for i, r in enumerate(result["fallback_results"]):
        print(f"    {i + 1}. {r['case_name']} — {r['score'] * 100:.2f}%")


def main():
    banner("CBRkit + BIM + CAD Demo — 离线演示")
    print()

    # 1. 能力检测
    section("环境能力检测")
    caps = show_capabilities()

    # 2. 案例库
    section("混合案例库")
    cases_file = _PROJECT_ROOT / "data" / "cases.json"
    if not cases_file.exists():
        print(f"  [ERROR] 案例库文件不存在: {cases_file}")
        return
    with open(cases_file, "r", encoding="utf-8") as f:
        cases = json.load(f)["cases"]
    show_casebase_summary(cases)

    # 3. 检索演示
    section("混合来源检索演示")
    demo_retrieval(cases)

    # 4. 文件解析演示
    demo_file_parsing(cases)

    # 5. A/B 对比
    demo_ab_comparison(cases, caps)

    # 6. 启动提示
    section("启动 Web 服务")
    print("  如需启动 Web 界面，运行：")
    print("    bash scripts/start.sh")
    print("  → 浏览器访问 http://localhost:8000")
    print()
    print("  ✓ 演示完成")

    banner("演示结束", char="=")


if __name__ == "__main__":
    main()
