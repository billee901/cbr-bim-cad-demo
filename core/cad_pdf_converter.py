# core/cad_pdf_converter.py
"""DWG → PDF 转换服务（双引擎，按效果自动切换）.

背景：原方案在浏览器端用 WASM 直接解析 DWG，图纸几乎不可见。
新方案改为服务端把 DWG 转成矢量 PDF，前端用 PDF.js 展示。

两条引擎链路（均内嵌进 Python 进程，无独立桌面程序）：
  - ezdwg 引擎（MIT，Rust 核心）：ezdwg 直接读 DWG → 导出 DXF → ezdxf(PyMuPDF 后端) 直出 PDF 字节。
      纯 MIT 链路，无需任何外部程序/二进制，推荐优先。
  - libredwg 引擎（GPLv3）：dwg2dxf 命令行（LibreDWG）把 DWG → DXF → ezdxf(PyMuPDF) 直出 PDF。
      解析更成熟、对复杂/中文图元覆盖更好，作为保真度兜底。内网部署不分发软件，GPL 无合规风险。

切换策略（engine="auto"）：
  1) 先试 ezdwg；若抛异常或产出 PDF 异常（过小/无页面），自动回退 libredwg。
  2) 支持 engine=ezdwg / engine=libredwg 显式指定，便于人工对比效果。
  3) 转换结果按源文件 sha256 + mtime 缓存，避免重复转换。
"""

from __future__ import annotations

import hashlib
import logging
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

logger = logging.getLogger(__name__)

# ODA File Converter 的命令行（无头）模式仅在 Linux / Windows 提供。
# macOS 版是纯 GUI 应用：用参数启动会弹出窗口并挂起，无法在服务端/脚本中调用。
# 因此在 macOS 上即便装了 .app，自动模式也不应把它列入可调用引擎，避免进程挂死。
ODA_CLI_HEADLESS = sys.platform != "darwin"

# PDF 缓存目录（项目 data 下，不随源文件目录变动）
_PDF_CACHE_DIR = Path(__file__).resolve().parent.parent / "data" / "cad_pdf_cache"
_PDF_CACHE_DIR.mkdir(parents=True, exist_ok=True)

# "异常 PDF" 判定阈值：小于该字节数的 PDF 视为转换失败/近乎空白
_MIN_PDF_BYTES = 1024


# ---------------------------------------------------------------------------
# 引擎可用性探测
# ---------------------------------------------------------------------------

def has_ezdwg() -> bool:
    try:
        import ezdwg  # noqa: F401
        return True
    except Exception:
        return False


def libredwg_available() -> bool:
    return shutil.which("dwg2dxf") is not None


def oda_available() -> bool:
    """ODA File Converter（Open Design Alliance，免费但 EULA，非开源）。

    商业级 DWG 解析内核，能正确处理含天正/代理对象/国产 CAD 特性的真实图纸，
    是开源解析器（ezdwg/LibreDWG）无法解码时的兜底。内网部署使用其 CLI 无合规风险，
    但二进制不可再分发（EULA 限制）。
    """
    return shutil.which("ODAFileConverter") is not None or shutil.which("ODAFileConverterCLI") is not None


def _oda_bin() -> str:
    return "ODAFileConverter" if shutil.which("ODAFileConverter") else "ODAFileConverterCLI"


# ---------------------------------------------------------------------------
# 引擎 1：ezdwg（读 DWG → 导出 DXF → 渲染 PDF）
# ---------------------------------------------------------------------------

def _dwg_to_dxf_via_ezdwg(dwg_path: str):
    """用 ezdwg 读 DWG 并导出为 DXF，返回 ezdxf Drawing 对象。

    导出方法名依 ezdwg 版本可能不同，依次尝试 export_dxf / to_dxf / save。
    """
    import ezdwg
    import ezdxf

    doc = ezdwg.read(dwg_path)
    tmp = tempfile.NamedTemporaryFile(suffix=".dxf", delete=False)
    tmp.close()
    dxf_tmp = Path(tmp.name)
    try:
        for meth in ("export_dxf", "to_dxf", "save_dxf"):
            fn = getattr(doc, meth, None)
            if callable(fn):
                try:
                    fn(str(dxf_tmp))
                    break
                except TypeError:
                    # 某些版本可能要求 (path, fmt='dxf') 之类签名，再试一次
                    try:
                        fn(str(dxf_tmp), "dxf")
                        break
                    except Exception:
                        continue
        if not dxf_tmp.exists() or dxf_tmp.stat().st_size == 0:
            raise RuntimeError("ezdwg 未能导出 DXF 文件")
        return ezdxf.readfile(str(dxf_tmp))
    finally:
        try:
            dxf_tmp.unlink()
        except OSError:
            pass


# ---------------------------------------------------------------------------
# 引擎 2：LibreDWG（dwg2dxf → DXF → 渲染 PDF）
# ---------------------------------------------------------------------------

def _dwg_to_dxf_via_libredwg(dwg_path: str):
    """用 LibreDWG 的 dwg2dxf 把 DWG 转 DXF，返回 ezdxf Drawing 对象。"""
    import ezdxf

    if not libredwg_available():
        raise RuntimeError("dwg2dxf 未安装（LibreDWG）")
    tmp = tempfile.NamedTemporaryFile(suffix=".dxf", delete=False)
    tmp.close()
    dxf_tmp = Path(tmp.name)
    try:
        subprocess.run(
            ["dwg2dxf", str(dwg_path), "-o", str(dxf_tmp)],
            check=True,
            capture_output=True,
            timeout=300,
        )
        if not dxf_tmp.exists() or dxf_tmp.stat().st_size == 0:
            raise RuntimeError("dwg2dxf 未能生成 DXF")
        return ezdxf.readfile(str(dxf_tmp))
    finally:
        try:
            dxf_tmp.unlink()
        except OSError:
            pass


# ---------------------------------------------------------------------------
# 引擎 3：ODA File Converter（商业级 DWG 解析内核，免费 EULA）
#         负责 DWG→DXF，渲染仍走 ezdxf(PyMuPDF)。仅此引擎能解含天正/代理对象的真实图纸。
# ---------------------------------------------------------------------------

def _dwg_to_dxf_via_oda(dwg_path: str):
    """用 ODA File Converter 把 DWG 转 DXF，返回 ezdxf Drawing 对象。"""
    import ezdxf

    if not oda_available():
        raise RuntimeError("ODA File Converter 未安装")
    out_dir = tempfile.mkdtemp(prefix="oda_")
    try:
        subprocess.run(
            [_oda_bin(), str(dwg_path), out_dir, "ACAD2007", "DXF"],
            check=True,
            capture_output=True,
            timeout=300,
        )
        dxfs = list(Path(out_dir).glob("*.dxf"))
        if not dxfs:
            raise RuntimeError("ODA 未生成 DXF 输出")
        return ezdxf.readfile(str(dxfs[0]))
    finally:
        shutil.rmtree(out_dir, ignore_errors=True)


# ---------------------------------------------------------------------------
# DXF → PDF 渲染（ezdxf PyMuPDF 后端，直出字节流，无需落盘）
# ---------------------------------------------------------------------------

def _render_dxf_to_pdf_bytes(dxf_doc) -> bytes:
    from ezdxf.addons.drawing import Frontend, PyMuPdfBackend, RenderContext

    backend = PyMuPdfBackend()
    # 依次渲染所有布局（模型空间 + 图纸空间）
    for layout in dxf_doc.layouts():
        try:
            Frontend(RenderContext(dxf_doc), backend).draw_layout(layout)
        except Exception as e:  # 单个布局渲染失败不应拖垮整体
            logger.warning("渲染布局 %s 失败: %s", getattr(layout, "name", "?"), e)
    pdf_bytes = backend.get_pdf_bytes()
    if not pdf_bytes or not pdf_bytes.startswith(b"%PDF"):
        raise RuntimeError("ezdxf 未能生成有效 PDF")
    return pdf_bytes


def _count_pdf_pages(pdf_bytes: bytes) -> int:
    try:
        import fitz  # PyMuPDF

        with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
            return doc.page_count
    except Exception:
        return 0


# ---------------------------------------------------------------------------
# 统一转换入口
# ---------------------------------------------------------------------------

def convert_dwg_to_pdf(dwg_path: str, engine: str = "auto"):
    """把 DWG 转成 PDF 字节。

    返回 (pdf_bytes, used_engine, info_dict)。
    engine: "auto" | "oda" | "ezdwg" | "libredwg"
    auto 模式下优先 ODA(商业级,能解天正/代理对象) → ezdwg(MIT) → libredwg(GPL)。

    注意：ODA File Converter 的无头命令行模式仅在 Linux / Windows 提供；macOS 版是
    纯 GUI 应用，用参数启动会弹窗并挂起，因此 macOS 上 auto 模式不会调用 ODA（也不会
    出现挂死）。要在 macOS 验证 ODA，请改用 Docker(Linux) 或在 Linux 部署服务器上运行。
    """
    engines = []
    if engine == "auto":
        # 优先级：ODA(商业级,能解天正/代理对象) → ezdwg(MIT) → libredwg(GPL)
        # macOS 的 ODA 为 GUI 版，无头调用会挂起，故仅在非 macOS 时纳入自动链路。
        if oda_available() and ODA_CLI_HEADLESS:
            engines.append(("oda", _dwg_to_dxf_via_oda))
        elif oda_available() and not ODA_CLI_HEADLESS:
            logger.warning(
                "检测到 macOS 版 ODA File Converter(GUI)，自动模式跳过："
                "macOS 无头 CLI 不可用，请在 Linux/Windows 部署以启用 ODA 引擎"
            )
        if has_ezdwg():
            engines.append(("ezdwg", _dwg_to_dxf_via_ezdwg))
        if libredwg_available():
            engines.append(("libredwg", _dwg_to_dxf_via_libredwg))
        if not engines:
            raise RuntimeError(
                "所有转换引擎均不可用：请安装 ODA File Converter（推荐，能解真实国产图纸），"
                "或 ezdwg（pip install ezdwg[dxf]），或 LibreDWG（提供 dwg2dxf 命令）"
            )
    elif engine == "oda":
        if not ODA_CLI_HEADLESS:
            raise RuntimeError(
                "ODA 命令行模式在 macOS 上不可用（macOS 版为纯 GUI 应用）。"
                "请改用 Linux / Windows 部署服务，或用 Docker(Linux) 运行 ODA 引擎。"
            )
        if not oda_available():
            raise RuntimeError("ODA File Converter 未安装")
        engines.append(("oda", _dwg_to_dxf_via_oda))
    elif engine == "ezdwg":
        if not has_ezdwg():
            raise RuntimeError("ezdwg 未安装")
        engines.append(("ezdwg", _dwg_to_dxf_via_ezdwg))
    elif engine == "libredwg":
        if not libredwg_available():
            raise RuntimeError("dwg2dxf(LibreDWG) 未安装")
        engines.append(("libredwg", _dwg_to_dxf_via_libredwg))
    else:
        raise ValueError(f"未知 engine: {engine}")

    last_err: Exception | None = None
    for name, loader in engines:
        try:
            dxf_doc = loader(dwg_path)
            pdf_bytes = _render_dxf_to_pdf_bytes(dxf_doc)
            pages = _count_pdf_pages(pdf_bytes)
            # 质量判定：过小或零页视为失败，auto 模式下继续尝试下一个引擎
            if len(pdf_bytes) < _MIN_PDF_BYTES or pages < 1:
                raise RuntimeError(
                    f"引擎 {name} 产出异常 PDF（{len(pdf_bytes)} 字节, {pages} 页）"
                )
            info = {
                "engine": name,
                "pages": pages,
                "size_bytes": len(pdf_bytes),
                "fallback": False,
            }
            return pdf_bytes, name, info
        except Exception as e:  # 任一引擎失败 → 记录并继续/抛出
            last_err = e
            logger.warning("DWG→PDF 引擎 %s 失败: %s", name, e)
            # 非 auto 模式：明确指定引擎失败即抛出
            if engine != "auto":
                raise
            continue

    raise RuntimeError(f"所有可用引擎均转换失败: {last_err}")


# ---------------------------------------------------------------------------
# 缓存封装
# ---------------------------------------------------------------------------

def _cache_key(dwg_path: str) -> str:
    p = Path(dwg_path)
    try:
        mtime = p.stat().st_mtime_ns
    except OSError:
        mtime = 0
    h = hashlib.sha256(f"{dwg_path}:{mtime}".encode("utf-8")).hexdigest()[:16]
    return h


def convert_dwg_to_pdf_cached(dwg_path: str, engine: str = "auto", force: bool = False):
    """带缓存的转换：相同源文件（路径+mtime 不变）直接返回缓存 PDF。

    返回 (pdf_bytes, used_engine, info_dict, from_cache: bool)
    """
    key = _cache_key(dwg_path)
    cache_file = _PDF_CACHE_DIR / f"{key}.pdf"
    info_file = _PDF_CACHE_DIR / f"{key}.json"

    if not force and cache_file.exists() and info_file.exists():
        try:
            pdf_bytes = cache_file.read_bytes()
            import json

            info = json.loads(info_file.read_text(encoding="utf-8"))
            return pdf_bytes, info.get("engine", engine), info, True
        except Exception:
            pass  # 缓存损坏则重新转换

    pdf_bytes, used_engine, info = convert_dwg_to_pdf(dwg_path, engine=engine)
    info["from_cache"] = False
    try:
        cache_file.write_bytes(pdf_bytes)
        import json

        info_file.write_text(json.dumps(info, ensure_ascii=False), encoding="utf-8")
    except Exception as e:
        logger.warning("写入 PDF 缓存失败（跳过）: %s", e)

    return pdf_bytes, used_engine, info, False
