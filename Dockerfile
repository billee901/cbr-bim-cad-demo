FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# shapely 需要 GEOS；构建 wheel 需要编译器
RUN apt-get update && apt-get install -y --no-install-recommends \
    libgeos-dev build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --upgrade pip && pip install -r requirements.txt

# --- 可选：LibreDWG（GPLv3）兜底引擎，提供 dwg2dxf 命令 ---
# 内网部署不分发软件，GPL 无合规风险。构建失败不影响 ezdwg 主链路，故用 || true。
RUN apt-get update && apt-get install -y --no-install-recommends \
        autoconf automake libtool pkg-config git make \
    && git clone --depth 1 https://github.com/LibreDWG/libredwg.git /tmp/libredwg \
    && cd /tmp/libredwg \
    && ./autogen.sh \
    && ./configure --enable-release --disable-debug \
    && make -j"$(nproc)" \
    && make install \
    && ldconfig \
    && cd / && rm -rf /tmp/libredwg \
    || echo "LibreDWG 构建跳过（将仅使用 ezdwg 引擎）"

# --- 首选：ODA File Converter（免费 EULA，非开源，商业级内核）---
# 仅它能解码含天正/代理对象的真实"电子报批"DWG。因 EULA 限制无法自动下载，
# 需手动从 https://www.opendesign.com/guestfiles/oda_file_converter 下载 Linux 版，
# 解压后将 ODAFileConverter 放到 /usr/local/bin 并 chmod +x，再重新构建镜像。
# COPY oda/ODAFileConverter /usr/local/bin/ODAFileConverter
# RUN chmod +x /usr/local/bin/ODAFileConverter

COPY . .

EXPOSE 8000

CMD ["sh", "-c", "python3 -m uvicorn api.main:app --host 0.0.0.0 --port 8000"]
