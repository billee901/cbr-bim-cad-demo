# FreeCAD 模板与脚本

本目录包含 FreeCAD（开源 CAD+BIM 平台）相关脚本，用于生成 Demo 示例文件。

## 脚本清单

| 脚本 | 用途 | 依赖 |
|------|------|------|
| `generate_ifc.py` | 生成示例 IFC 文件（BIM 来源） | ifcopenshell |
| `generate_dxf.py` | 生成示例 DXF 文件（CAD 来源） | ezdxf |

## 运行方式

### 1. 在 FreeCAD Python 控制台中运行

打开 FreeCAD → View → Panels → Python Console，然后执行：

```python
import os
os.chdir("/path/to/cbr-bim-cad-demo/data/freecad_templates")
exec(open("generate_ifc.py").read())
exec(open("generate_dxf.py").read())
```

### 2. 用 FreeCAD 命令行（headless 模式）

```bash
# FreeCAD 命令行（macOS）
/Applications/FreeCAD.app/Contents/MacOS/FreeCADCmd generate_ifc.py

# Linux
freecad --headless generate_ifc.py
```

### 3. 在普通 Python 中运行（无需 FreeCAD）

```bash
# 安装依赖
pip install ifcopenshell ezdxf

# 运行
cd data/freecad_templates
python3 generate_ifc.py
python3 generate_dxf.py
```

## 输出文件

生成后的文件位于 `../samples/` 目录：

| 文件 | 类型 | 描述 |
|------|------|------|
| `sample_bim_commercial.ifc` | BIM | 5 层商业综合体 |
| `sample_bim_office.ifc` | BIM | 8 层办公楼 |
| `sample_bim_factory.ifc` | BIM | 单层工业厂房 |
| `sample_cad_residential.dxf` | CAD | 住宅小区 |
| `sample_cad_school.dxf` | CAD | 学校教学楼 |
| `sample_cad_hospital.dxf` | CAD | 医院门诊楼 |

## 为什么用 FreeCAD？

| 维度 | FreeCAD | 商业 CAD |
|------|---------|---------|
| 许可证 | LGPL 2.1+（完全开源） | 闭源 |
| BIM 能力 | 原生 BIM Workbench | 各家不同 |
| IFC 支持 | 原生导入/导出/编辑/验证 | 通常通过插件 |
| Python API | 完整脚本能力 | 通常有限 |
| 与 CBRkit 集成 | 同进程 Python | 需要桥接 |
| 授权成本 | 零 | 高昂 |

## 与 CBRkit 的协同工作流

```
FreeCAD 建模 → BIM Workbench → IFC 导出
                                  ↓
                            IfcOpenShell 解析
                                  ↓
                  CaseUnifier.unify_bim_result()
                                  ↓
                       CBRkit 案例库（混合）
                                  ↓
                       CBRkit 检索（闭包适配器）
                                  ↓
                          FastAPI 前端展示
```
