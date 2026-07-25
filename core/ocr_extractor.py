# core/ocr_extractor.py
"""
OCR 提取器 — Demo 精简版.

职责:
    - 调用百度 Unlimited-OCR 服务（通过 SGLang OpenAI 兼容 API）
    - 支持 PDF（多页）和图片（单图）输入
    - 缺失 OCR 服务时退化为 mock 模式（基于文件哈希生成确定性 markdown）

设计要点（与 BIM/CAD 解析器对称）:
    - real 模式：HTTP 调用 OCR_SERVICE_URL（默认 http://localhost:10000）
    - mock 模式：基于文件哈希做种子，同一文件总是产生相同结果（确定性）
    - PDF 用 PyMuPDF (fitz) 转 PNG 后送 OCR
    - 输出 markdown 文本（Unlimited-OCR 原生输出格式）

为什么用 SGLang 而非 transformers 直调:
    - transformers 需要 NVIDIA GPU + CUDA 12.9，本机 macOS 无法运行
    - SGLang 提供 OpenAI 兼容 API，跨语言跨平台易集成
    - 用户在 GPU 机器上启动 SGLang 服务后，Demo 通过 HTTP 调用
"""

from __future__ import annotations

import base64
import hashlib
import logging
import os
import re
import tempfile
import time
from dataclasses import dataclass, field, asdict
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)

# PyMuPDF 是可选依赖 — 缺失时不能处理 PDF，但能处理单图
try:
    import fitz  # type: ignore  # PyMuPDF

    _HAS_PYMUPDF = True
except ImportError:  # pragma: no cover - 环境依赖
    fitz = None  # type: ignore[assignment]
    _HAS_PYMUPDF = False
    logger.warning(
        "PyMuPDF not installed — PDF 解析将不可用。"
        "安装方法: pip install pymupdf"
    )

# httpx 用于 HTTP 调用 OCR 服务
try:
    import httpx  # type: ignore

    _HAS_HTTPX = True
except ImportError:
    try:
        import requests  # type: ignore  # noqa
        _HAS_HTTPX = False
    except ImportError:
        httpx = None  # type: ignore
        requests = None  # type: ignore
        _HAS_HTTPX = False
        logger.warning(
            "Neither httpx nor requests installed — OCR real 模式不可用。"
            "安装方法: pip install httpx"
        )

# 环境变量配置 OCR 服务 URL（用户在 GPU 机器上启动 SGLang 后填这个）
# 兼容 cbrkit-demo 的 OCR_BASE_URL 命名
DEFAULT_OCR_SERVICE_URL = os.environ.get(
    "OCR_SERVICE_URL", os.environ.get("OCR_BASE_URL", "http://localhost:10000")
)
DEFAULT_OCR_MODEL = os.environ.get("OCR_MODEL", "Unlimited-OCR")
DEFAULT_OCR_TIMEOUT = float(os.environ.get("OCR_TIMEOUT", "600"))  # 10 分钟

# 真实服务健康探测缓存（避免每次请求都打一次网络）
_OCR_PROBE_CACHE: Dict[str, Any] = {"ts": 0.0, "ok": False, "url": ""}
_OCR_PROBE_TTL: float = 30.0


def _has_requests() -> bool:
    try:
        import requests  # type: ignore
        return True
    except ImportError:
        return False


def _probe_ocr_service(url: str, timeout: float = 2.0) -> bool:
    """真实探测 OCR 服务健康端点（/health 或 /v1/models），带 2s 短超时。"""
    if not url:
        return False
    if not (_HAS_HTTPX or _has_requests()):
        return False
    base = url.rstrip("/")
    for ep in (f"{base}/health", f"{base}/v1/models"):
        try:
            if _HAS_HTTPX:
                with httpx.Client(timeout=timeout) as c:
                    r = c.get(ep)
            else:
                import requests  # type: ignore
                r = requests.get(ep, timeout=timeout)
            if r.status_code < 500:
                return True
        except Exception:  # noqa: BLE001 - 探测失败即视为不可用
            continue
    return False


@dataclass
class OCRExtractionResult:
    """OCR 提取结果"""

    source: str = "archive"  # 档案来源标识
    file_hash: str = ""
    file_path: str = ""
    file_type: str = ""  # pdf / image
    page_count: int = 0
    # OCR 输出的 markdown 文本（Unlimited-OCR 原生格式，含表格结构）
    markdown_text: str = ""
    # 每页 markdown（多页 PDF 时按页拆分）
    pages_markdown: List[str] = field(default_factory=list)
    # 解析模式：real / mock
    parse_mode: str = "real"
    # OCR 服务地址（real 模式时填）
    ocr_service_url: str = ""
    warnings: List[str] = field(default_factory=list)

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)


class OCRExtractor:
    """OCR 提取器（Demo 精简版）.

    使用:
        >>> extractor = OCRExtractor("/path/to/archive.pdf")
        >>> result = extractor.extract()
        >>> markdown = result.markdown_text

    环境变量:
        OCR_SERVICE_URL: OCR 服务地址，默认 http://localhost:10000
        OCR_MODEL: 模型名，默认 Unlimited-OCR
        OCR_TIMEOUT: HTTP 超时秒数，默认 600
    """

    # 支持的图片扩展名
    IMAGE_EXTS = (".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tiff", ".tif")
    # 支持的 PDF 扩展名
    PDF_EXTS = (".pdf",)
    # 支持的纯文本档案（已是 markdown / 文本，无需 OCR，直接作为解析结果）
    TEXT_EXTS = (".txt", ".md", ".markdown")

    def __init__(
        self,
        file_path: str,
        ocr_service_url: Optional[str] = None,
        ocr_model: Optional[str] = None,
        ocr_timeout: Optional[float] = None,
    ):
        if not os.path.isfile(file_path):
            raise FileNotFoundError(f"Archive file not found: {file_path}")
        self.file_path = file_path
        self.file_hash = self._compute_hash(file_path)
        self.ocr_service_url = ocr_service_url or DEFAULT_OCR_SERVICE_URL
        self.ocr_model = ocr_model or DEFAULT_OCR_MODEL
        self.ocr_timeout = ocr_timeout or DEFAULT_OCR_TIMEOUT

    def extract(self) -> OCRExtractionResult:
        """主提取入口。

        文本档案（.txt/.md）直接作为 markdown 结果，无需 OCR；
        OCR 服务不可用时退化为 mock 模式。
        """
        file_type = self._detect_file_type()
        if file_type == "text":
            return self._extract_text()

        if not self._is_ocr_available():
            return self._extract_mock()

        try:
            return self._extract_real()
        except Exception as e:
            logger.warning(f"OCR 提取失败，退化为 mock 模式: {e}")
            result = self._extract_mock()
            result.warnings.append(f"real_ocr_failed: {e}")
            return result

    # ------------------------------------------------------------------
    # 真实 OCR（调用 SGLang OpenAI 兼容 API）
    # ------------------------------------------------------------------

    def _extract_real(self) -> OCRExtractionResult:
        """调用 Unlimited-OCR 服务进行真实文档解析。"""
        file_type = self._detect_file_type()
        result = OCRExtractionResult(
            file_hash=self.file_hash,
            file_path=self.file_path,
            file_type=file_type,
            parse_mode="real",
            ocr_service_url=self.ocr_service_url,
        )

        # PDF 先转图片
        if file_type == "pdf":
            if not _HAS_PYMUPDF:
                raise RuntimeError(
                    "PyMuPDF not installed — 无法处理 PDF。"
                    "pip install pymupdf 或上传图片格式。"
                )
            image_paths = self._pdf_to_images(self.file_path, dpi=300)
            result.page_count = len(image_paths)
        else:
            image_paths = [self.file_path]
            result.page_count = 1

        # 单图用 gundam 模式，多图用 base 模式（README 要求）
        image_mode = "gundam" if len(image_paths) == 1 else "base"
        ngram_window = 128 if len(image_paths) == 1 else 1024

        # 构造 OpenAI 兼容请求
        prompt = "<image>document parsing." if len(image_paths) == 1 else "<image>Multi page parsing."
        content = [{"type": "text", "text": prompt}]
        for img_path in image_paths:
            content.append(self._encode_image(img_path))

        payload = {
            "model": self.ocr_model,
            "messages": [{"role": "user", "content": content}],
            "temperature": 0,
            "skip_special_tokens": False,
            "images_config": {"image_mode": image_mode},
            # SGLang 自定义参数（与 README 一致）
            "custom_params": {
                "ngram_size": 35,
                "window_size": ngram_window,
            },
            # 非流式响应（简化处理）
            "stream": False,
        }

        # 调用 OCR 服务（用 httpx 或 requests）
        markdown = self._call_ocr_service(payload)
        result.markdown_text = markdown
        # 多页时按分隔符拆分（Unlimited-OCR 多页输出会自然分段）
        if len(image_paths) > 1:
            # 按页拆分（简化：每页对应一段 markdown，用 \n\n 分隔）
            result.pages_markdown = markdown.split("\n\n---\n\n")
            if len(result.pages_markdown) != len(image_paths):
                # 拆分失败，按长度均分
                chunk_size = len(markdown) // len(image_paths) + 1
                result.pages_markdown = [
                    markdown[i * chunk_size:(i + 1) * chunk_size]
                    for i in range(len(image_paths))
                ]
        else:
            result.pages_markdown = [markdown]

        return result

    def _call_ocr_service(self, payload: Dict[str, Any]) -> str:
        """调用 SGLang OpenAI 兼容 API。

        返回:
            OCR 输出的 markdown 文本

        异常:
            RuntimeError: 服务不可用或响应异常
        """
        url = f"{self.ocr_service_url}/v1/chat/completions"
        headers = {"Content-Type": "application/json"}

        if _HAS_HTTPX:
            # 用 httpx（推荐，支持 stream）
            with httpx.Client(timeout=self.ocr_timeout) as client:
                response = client.post(url, json=payload, headers=headers)
                response.raise_for_status()
                data = response.json()
                return self._extract_markdown_from_response(data)
        else:
            # 降级用 requests
            import requests  # type: ignore
            response = requests.post(
                url, json=payload, headers=headers,
                timeout=self.ocr_timeout,
            )
            response.raise_for_status()
            data = response.json()
            return self._extract_markdown_from_response(data)

    @staticmethod
    def _extract_markdown_from_response(data: Dict[str, Any]) -> str:
        """从 OpenAI 兼容响应中提取 markdown 文本。

        SGLang 的非流式响应格式:
            {"choices": [{"message": {"content": "..."}}]}
        """
        try:
            choices = data.get("choices", [])
            if not choices:
                raise RuntimeError(f"OCR 响应无 choices: {data}")
            message = choices[0].get("message", {})
            content = message.get("content", "")
            if not content:
                raise RuntimeError(f"OCR 响应内容为空: {data}")
            return content
        except Exception as e:
            raise RuntimeError(f"解析 OCR 响应失败: {e}, 原始: {data}")

    @staticmethod
    def _encode_image(image_path: str) -> Dict[str, Any]:
        """将图片编码为 base64 data URL（OpenAI 兼容格式）。"""
        ext = os.path.splitext(image_path)[1].lower()
        mime = "image/jpeg" if ext in (".jpg", ".jpeg") else f"image/{ext.lstrip('.')}"
        with open(image_path, "rb") as f:
            data = base64.b64encode(f.read()).decode("utf-8")
        return {
            "type": "image_url",
            "image_url": {"url": f"data:{mime};base64,{data}"},
        }

    @staticmethod
    def _pdf_to_images(pdf_path: str, dpi: int = 300) -> List[str]:
        """用 PyMuPDF 将 PDF 转换为 PNG 图片列表。

        Args:
            pdf_path: PDF 文件路径
            dpi: 渲染 DPI（300 适合 OCR）

        Returns:
            临时 PNG 文件路径列表
        """
        doc = fitz.open(pdf_path)
        tmp_dir = tempfile.mkdtemp(prefix="pdf_ocr_")
        mat = fitz.Matrix(dpi / 72, dpi / 72)
        paths = []
        for i, page in enumerate(doc):
            out = os.path.join(tmp_dir, f"page_{i + 1:04d}.png")
            page.get_pixmap(matrix=mat).save(out)
            paths.append(out)
        doc.close()
        return paths

    # ------------------------------------------------------------------
    # 纯文本档案（无需 OCR，直接作为 markdown 结果）
    # ------------------------------------------------------------------

    def _extract_text(self) -> OCRExtractionResult:
        """读取 .txt/.md 档案内容，直接作为 OCR markdown 结果。"""
        with open(self.file_path, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()
        return OCRExtractionResult(
            source="archive",
            file_hash=self.file_hash,
            file_path=self.file_path,
            file_type="text",
            page_count=1,
            markdown_text=text,
            pages_markdown=[text],
            parse_mode="text",
            ocr_service_url=self.ocr_service_url,
        )

    # ------------------------------------------------------------------
    # Mock 模式（OCR 服务不可用时使用）
    # ------------------------------------------------------------------

    def _extract_mock(self) -> OCRExtractionResult:
        """基于文件哈希生成确定性 mock markdown — 同一文件总是产生相同结果。

        生成的 markdown 模拟 Unlimited-OCR 的输出格式：
        含经济技术指标表、建筑参数表、构件清单等。
        """
        filename = os.path.basename(self.file_path)
        seed = int(self.file_hash[:8], 16) if self.file_hash else 0
        file_type = self._detect_file_type()

        # 基于 seed 生成确定性数据
        plot_ratio = round(((seed % 50) / 10.0) + 1.0, 2)  # 1.0-6.0
        building_density = round(((seed % 35) / 100.0) + 0.10, 4)  # 0.10-0.45
        green_ratio = round(((seed % 40) / 100.0) + 0.10, 4)  # 0.10-0.50
        total_floor_area = (seed % 80000) + 5000
        land_area = (seed % 30000) + 2000
        height = (seed % 120) + 12
        building_count = (seed % 8) + 1
        storeys = max(1, int(height / 3.6))

        # Mock 构件数（BIM 相关）
        wall_count = (seed % 300) + 50
        slab_count = (seed % 100) + 20
        column_count = (seed % 150) + 30
        door_count = (seed % 80) + 10
        window_count = (seed % 100) + 15

        # Mock 图层数（CAD 相关）
        wall_layer_entities = (seed % 200) + 80
        door_layer_entities = (seed % 60) + 20
        window_layer_entities = (seed % 80) + 25
        axis_layer_entities = (seed % 40) + 10

        page_count = 3 if file_type == "pdf" else 1

        # 模拟 Unlimited-OCR 的 markdown 输出格式
        markdown = f"""# 建筑工程档案 {filename}

## 项目概况

项目名称：广州{['天河', '越秀', '海珠', '番禺'][seed % 4]}某{['商业综合体', '办公楼', '住宅小区', '学校'][seed % 4]}
档案编号：ARC-{seed % 10000:04d}
编制日期：2026年{['01', '03', '06', '09', '12'][seed % 5]}月

## 经济技术指标表

| 序号 | 指标名称 | 单位 | 数值 |
|------|---------|------|------|
| 1 | 容积率 | - | {plot_ratio} |
| 2 | 建筑密度 | % | {round(building_density * 100, 1)} |
| 3 | 绿地率 | % | {round(green_ratio * 100, 1)} |
| 4 | 总建筑面积 | m² | {total_floor_area} |
| 5 | 用地面积 | m² | {land_area} |
| 6 | 建筑高度 | m | {height} |
| 7 | 建筑栋数 | 栋 | {building_count} |
| 8 | 楼层数 | 层 | {storeys} |

## 建筑构件清单

### BIM 构件统计
- IfcWall（墙）：{wall_count} 个
- IfcSlab（板）：{slab_count} 个
- IfcColumn（柱）：{column_count} 个
- IfcDoor（门）：{door_count} 个
- IfcWindow（窗）：{window_count} 个

### CAD 图层信息
- A-WALL（墙体图层）：{wall_layer_entities} 个实体
- A-DOOR（门图层）：{door_layer_entities} 个实体
- A-WIND（窗图层）：{window_layer_entities} 个实体
- A-AXIS（轴线图层）：{axis_layer_entities} 个实体

## 设计说明

本工程为{['钢筋混凝土框架结构', '钢结构', '框剪结构', '剪力墙结构'][seed % 4]}，
抗震设防烈度{6 + (seed % 3)}度，使用年限50年。
地下室{seed % 4}层，主要功能为{['车库', '设备用房', '商业', '仓储'][seed % 4]}。

## 附图目录

1. 总平面图（含用地红线、建筑轮廓）
2. 各层平面图（含墙体、门窗、柱网布置）
3. 立面图（含建筑高度标注）
4. 剖面图（含楼层标高）
"""

        result = OCRExtractionResult(
            source="archive",
            file_hash=self.file_hash,
            file_path=self.file_path,
            file_type=file_type,
            page_count=page_count,
            markdown_text=markdown,
            pages_markdown=[markdown] if page_count == 1 else [markdown] * page_count,
            parse_mode="mock",
            ocr_service_url=self.ocr_service_url,
        )
        result.warnings.append("ocr_service_unavailable: using mock markdown")
        return result

    # ------------------------------------------------------------------
    # 内部辅助
    # ------------------------------------------------------------------

    def _is_ocr_available(self) -> bool:
        """真实探测 OCR 服务是否可达（带 30s 缓存）。"""
        now = time.time()
        cache = _OCR_PROBE_CACHE
        if cache.get("url") == self.ocr_service_url and (now - cache["ts"]) < _OCR_PROBE_TTL:
            return cache["ok"]
        ok = _probe_ocr_service(self.ocr_service_url)
        _OCR_PROBE_CACHE.update({"ts": now, "ok": ok, "url": self.ocr_service_url})
        return ok

    def _detect_file_type(self) -> str:
        """根据扩展名判断文件类型。"""
        ext = os.path.splitext(self.file_path)[1].lower()
        if ext in self.PDF_EXTS:
            return "pdf"
        if ext in self.IMAGE_EXTS:
            return "image"
        if ext in self.TEXT_EXTS:
            return "text"
        return "unknown"

    @staticmethod
    def _compute_hash(file_path: str) -> str:
        h = hashlib.sha256()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(65536), b""):
                h.update(chunk)
        return h.hexdigest()


# ---------------------------------------------------------------------------
# 工具函数
# ---------------------------------------------------------------------------

def is_archive_file(path: str) -> bool:
    """基于扩展名的轻量检测，用于路由分发（PDF / 图片 / 纯文本档案）。"""
    p = path.lower()
    return (
        is_pdf_file(p)
        or is_image_file(p)
        or is_text_file(p)
    )


def is_pdf_file(path: str) -> bool:
    return path.lower().endswith(".pdf")


def is_image_file(path: str) -> bool:
    return path.lower().endswith(
        (".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tiff", ".tif")
    )


def is_text_file(path: str) -> bool:
    return path.lower().endswith((".txt", ".md", ".markdown"))


def has_ocr_service() -> bool:
    """运行时真实探测 OCR 服务是否可达（带缓存，供前端/API 显示）。"""
    now = time.time()
    cache = _OCR_PROBE_CACHE
    if cache.get("url") == DEFAULT_OCR_SERVICE_URL and (now - cache["ts"]) < _OCR_PROBE_TTL:
        return cache["ok"]
    ok = _probe_ocr_service(DEFAULT_OCR_SERVICE_URL)
    _OCR_PROBE_CACHE.update({"ts": now, "ok": ok, "url": DEFAULT_OCR_SERVICE_URL})
    return ok


def has_pymupdf() -> bool:
    """运行时检测 PyMuPDF（PDF 处理能力）."""
    return _HAS_PYMUPDF
