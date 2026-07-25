// CBRkit + BIM + CAD Demo — 前端交互逻辑

(function () {
    "use strict";

    // ===========================================================================
    // 全局状态
    // ===========================================================================

    const state = {
        cases: [],
        currentRoute: "casebase",
        uploadedCase: null,
        healthInfo: null,
    };

    const API_BASE = "/api";

    // CBR 检索配置：系统给出建议项，用户可自行勾选指标并调整权重
    const RET_CFG = {
        indicators: {}, // key -> { label, enabled, weight, min, max }
        dims: { attr: 0.30, bim: 0.40, cad: 0.30 },
    };

    // ===========================================================================
    // 工具函数
    // ===========================================================================

    async function api(path, options = {}) {
        const opts = {
            method: options.method || "GET",
            headers: { "Accept": "application/json", ...options.headers },
        };
        if (options.body) {
            if (options.body instanceof FormData) {
                opts.body = options.body;
            } else {
                opts.headers["Content-Type"] = "application/json";
                opts.body = JSON.stringify(options.body);
            }
        }
        const res = await fetch(`${API_BASE}${path}`, opts);
        if (!res.ok) {
            const err = await res.json().catch(() => ({ detail: res.statusText }));
            throw new Error(err.detail || `HTTP ${res.status}`);
        }
        return res.json();
    }

    function showView(name) {
        document.querySelectorAll(".view").forEach(v => v.classList.add("hidden"));
        const view = document.getElementById(`view-${name}`);
        if (view) view.classList.remove("hidden");
        state.currentRoute = name;
        // 高亮导航
        document.querySelectorAll(".nav a").forEach(a => {
            a.classList.toggle("active", a.dataset.route === name);
        });
    }

    function showLoading(text = "加载中...") {
        document.getElementById("loadingText").textContent = text;
        document.getElementById("loadingOverlay").classList.remove("hidden");
    }
    function hideLoading() {
        document.getElementById("loadingOverlay").classList.add("hidden");
    }

    function fmt(v, digits = 2) {
        if (v == null || v === "") return "—";
        const n = parseFloat(v);
        if (Number.isNaN(n)) return String(v);
        if (digits === 0) return String(Math.round(n));
        return n.toFixed(digits);
    }

    function pct(v, digits = 1) {
        if (v == null) return "—";
        return (parseFloat(v) * 100).toFixed(digits) + "%";
    }

    function sourceBadge(source) {
        const cls = source === "bim" ? "bim" : source === "cad" ? "cad" : "manual";
        return `<span class="source-badge ${cls}">${source.toUpperCase()}</span>`;
    }

    function toast(message, type = "info") {
        const el = document.createElement("div");
        el.style.cssText = `
            position: fixed; top: 80px; right: 24px; z-index: 3000;
            padding: 12px 20px; border-radius: 8px; font-size: 13px;
            background: ${type === "error" ? "#ef4444" : type === "success" ? "#10b981" : "#3b82f6"};
            color: white; box-shadow: 0 4px 12px rgba(0,0,0,0.15);
            animation: slideIn 0.2s ease-out;
        `;
        el.textContent = message;
        document.body.appendChild(el);
        setTimeout(() => el.remove(), 3000);
    }

    // ===========================================================================
    // 健康状态
    // ===========================================================================

    async function loadHealth() {
        try {
            const data = await api("/health");
            state.healthInfo = data;
            const dot = document.getElementById("statusDot");
            const text = document.getElementById("statusText");
            dot.className = "status-dot " + (data.cbrkit_available ? "ok" : "error");
            text.textContent = data.cbrkit_available
                ? `CBRkit 模式 · ${data.case_count} 案例`
                : `降级模式 · ${data.case_count} 案例`;
            const aboutStatus = document.getElementById("aboutStatus");
            if (aboutStatus) {
                aboutStatus.textContent = JSON.stringify(data, null, 2);
            }
            return data;
        } catch (e) {
            document.getElementById("statusText").textContent = "健康检查失败";
            document.getElementById("statusDot").className = "status-dot error";
            return null;
        }
    }

    // ===========================================================================
    // 案例库视图
    // ===========================================================================

    async function loadCases() {
        try {
            const res = await api("/cases");
            state.cases = res.data || [];
            renderCaseTable();
            // 同步填充检索页的下拉
            const select = document.getElementById("builtinCaseSelect");
            if (select) {
                select.innerHTML = state.cases.map(c =>
                    `<option value="${c.case_id}">[${c.source.toUpperCase()}] ${c.case_name}</option>`
                ).join("");
            }
        } catch (e) {
            toast("加载案例失败: " + e.message, "error");
        }
    }

    function renderCaseTable() {
        const tbody = document.getElementById("caseTbody");
        const filters = {
            bim: document.getElementById("filter-bim").checked,
            cad: document.getElementById("filter-cad").checked,
            manual: document.getElementById("filter-manual").checked,
        };
        const all = state.cases;
        const filtered = all.filter(c => filters[c.source]);
        document.getElementById("caseCount").textContent = `${filtered.length} 个案例`;

        tbody.innerHTML = filtered.map(c => {
            const seq = all.indexOf(c) + 1;
            const attr = c.attribute_value || {};
            const bimCount = c.has_bim ? (c.bim_elements_count ?? "—") : "—";
            const cadComplete = c.has_cad ? pct(c.cad_completeness ?? 0) : "—";
            return `<tr>
                <td class="case-seq">${seq}</td>
                <td class="case-id">${c.case_id}</td>
                <td class="case-name">${c.case_name}</td>
                <td>${sourceBadge(c.source)}</td>
                <td>${fmt(attr.plot_ratio)}</td>
                <td>${pct(attr.building_density)}</td>
                <td>${pct(attr.green_ratio)}</td>
                <td>${fmt(attr.total_floor_area_m2, 0)}</td>
                <td>${fmt(attr.height_m, 1)}</td>
                <td>${attr.storeys || "—"}</td>
                <td>${bimCount}</td>
                <td>${cadComplete}</td>
                <td><button class="btn btn-secondary btn-sm" onclick="window.__showDetail('${c.case_id}')">详情</button></td>
            </tr>`;
        }).join("");
    }

    // 3D 总览切换
    let overview3dRendered = false;
    function initOverview3dToggle() {
        const btn = document.getElementById("toggleOverview3dBtn");
        const container = document.getElementById("overview3dContainer");
        const canvasEl = document.getElementById("overview3dCanvas");
        if (!btn || !container) return;

        btn.addEventListener("click", () => {
            const isHidden = container.classList.contains("hidden");
            if (isHidden) {
                container.classList.remove("hidden");
                btn.textContent = "收起 3D";
                btn.classList.add("active");
                if (!overview3dRendered) {
                    overview3dRendered = true;
                    const tryRender = () => {
                        if (window.renderCaseOverview3D) {
                            try {
                                const filtered = state.cases.filter(c => {
                                    const f = {
                                        bim: document.getElementById("filter-bim").checked,
                                        cad: document.getElementById("filter-cad").checked,
                                        manual: document.getElementById("filter-manual").checked,
                                    };
                                    return f[c.source];
                                });
                                window.renderCaseOverview3D(filtered, canvasEl);
                            } catch (e) {
                                console.error("3D 总览渲染失败:", e);
                                overview3dRendered = false;
                                canvasEl.innerHTML = '<p style="color:#ef4444;padding:24px;text-align:center">3D 总览渲染失败: ' + e.message + '</p>';
                            }
                        } else {
                            setTimeout(tryRender, 100);
                        }
                    };
                    requestAnimationFrame(tryRender);
                }
            } else {
                container.classList.add("hidden");
                btn.textContent = "3D 总览";
                btn.classList.remove("active");
            }
        });
    }

    // 滚动叙事初始化
    let narrativeInitialized = false;
    function initNarrative() {
        if (narrativeInitialized) return;
        narrativeInitialized = true;

        const overlay = document.getElementById("narrativeOverlay");
        const canvasEl = document.getElementById("narrative3dCanvas");
        if (!overlay || !canvasEl) return;

        // 动态生成案例 section
        const validCases = state.cases.filter(c => (c.attribute_value || {}).storeys > 0);
        let sectionHTML = overlay.innerHTML; // 保留开场 section
        validCases.forEach((c, idx) => {
            const attr = c.attribute_value || {};
            const sourceColor = c.source === 'bim' ? '#8b5cf6' : c.source === 'cad' ? '#f97316' : '#6b7280';
            sectionHTML += `
                <div class="narrative-section" data-index="${idx + 1}">
                    <span class="narrative-source-badge" style="background:${sourceColor}">${c.source.toUpperCase()}</span>
                    <h2 class="narrative-case-name">${c.case_name}</h2>
                    <div class="narrative-stats">
                        <div class="narrative-stat">
                            <span class="narrative-stat-value">${attr.storeys || '—'}F</span>
                            <span class="narrative-stat-label">楼层</span>
                        </div>
                        <div class="narrative-stat">
                            <span class="narrative-stat-value">${fmt(attr.height_m, 1)}m</span>
                            <span class="narrative-stat-label">高度</span>
                        </div>
                        <div class="narrative-stat">
                            <span class="narrative-stat-value">${fmt(attr.total_floor_area_m2, 0)}m²</span>
                            <span class="narrative-stat-label">建面</span>
                        </div>
                        <div class="narrative-stat">
                            <span class="narrative-stat-value">${fmt(attr.plot_ratio)}</span>
                            <span class="narrative-stat-label">容积率</span>
                        </div>
                    </div>
                </div>
            `;
        });
        // 结尾 section
        sectionHTML += `
            <div class="narrative-section narrative-end" data-index="${validCases.length + 1}">
                <h2 class="narrative-case-name">共 ${validCases.length} 个案例</h2>
                <p class="narrative-subtitle">BIM(IFC) · CAD(DXF) · Manual — 统一 attribute_value 接口</p>
                <a href="/casebase" class="narrative-back-link">← 返回案例库</a>
            </div>
        `;
        overlay.innerHTML = sectionHTML;

        // 启动 3D 渲染
        const tryRenderNarrative = () => {
            if (window.renderScrollNarrative) {
                try {
                    window.renderScrollNarrative(validCases, canvasEl);
                    // 监听滚动
                    requestAnimationFrame(setupScrollListener);
                } catch (e) {
                    console.error('叙事渲染失败:', e);
                }
            } else {
                setTimeout(tryRenderNarrative, 100);
            }
        };
        requestAnimationFrame(tryRenderNarrative);
    }

    let _mapInitialized = false;
    function initMapViewIfNeeded() {
        if (_mapInitialized) return;
        _mapInitialized = true;
        // 使用动态导入加载 map-view.js（ES Module）
        import('/static/map-view.js').then(mod => {
            setTimeout(() => mod.activateMapView('mapContainer'), 100);
        }).catch(err => {
            console.error('地图模块加载失败:', err);
            document.getElementById('mapError').textContent = '地图模块加载失败，请刷新重试';
            document.getElementById('mapError').classList.remove('hidden');
        });
    }

    let _scrollHandler = null;
    function setupScrollListener() {
        if (_scrollHandler) window.removeEventListener('scroll', _scrollHandler);
        const overlay = document.getElementById("narrativeOverlay");
        const totalSections = overlay.querySelectorAll('.narrative-section').length;
        const totalScrollDistance = overlay.scrollHeight - window.innerHeight;

        _scrollHandler = () => {
            const scrollY = window.scrollY;
            const progress = Math.max(0, Math.min(1, scrollY / Math.max(1, totalScrollDistance)));
            const updateFn = window.__getNarrativeUpdateFn();
            if (updateFn) updateFn(progress);
        };
        window.addEventListener('scroll', _scrollHandler, { passive: true });
    }

    window.__showDetail = async function (caseId) {
        const brief = state.cases.find(x => x.case_id === caseId);
        if (!brief) return;
        // 列表 API 返回的是 CaseBrief（含 has_bim/has_cad 标志）
        // 详情 API 返回完整 case（含 bim_elements/cad_indicators，但不含 has_bim/has_cad）
        // 合并时保留 brief 的 has_bim/has_cad，不被详情 API 的 null 覆盖
        let c = brief;
        try {
            const res = await fetch(`/api/cases/${encodeURIComponent(caseId)}`);
            if (res.ok) {
                const json = await res.json();
                const detail = json.data || json;
                // 过滤掉 detail 中值为 null 的字段，避免覆盖 brief 的有效值
                const filtered = {};
                for (const [k, v] of Object.entries(detail)) {
                    if (v !== null && v !== undefined) filtered[k] = v;
                }
                c = Object.assign({}, brief, filtered);
            }
        } catch (e) {
            console.warn("Failed to load case detail:", e);
        }
        const modal = document.getElementById("caseDetailModal");
        const title = document.getElementById("modalTitle");
        const body = document.getElementById("modalBody");

        title.innerHTML = `${c.case_name} ${sourceBadge(c.source)} <small style="color:var(--text-light);font-weight:400">(${c.case_id})</small>`;

        let html = "";

        // 通用属性
        const attr = c.attribute_value || {};
        html += `<div class="detail-card"><h3>经济技术指标</h3><ul class="detail-list">`;
        html += `<li><span class="label">容积率</span><span class="value">${fmt(attr.plot_ratio)}</span></li>`;
        html += `<li><span class="label">建筑密度</span><span class="value">${pct(attr.building_density)}</span></li>`;
        html += `<li><span class="label">绿地率</span><span class="value">${pct(attr.green_ratio)}</span></li>`;
        html += `<li><span class="label">总建筑面积</span><span class="value">${fmt(attr.total_floor_area_m2, 0)} m²</span></li>`;
        html += `<li><span class="label">建筑高度</span><span class="value">${fmt(attr.height_m, 1)} m</span></li>`;
        html += `<li><span class="label">楼层数</span><span class="value">${attr.storeys || "—"}</span></li>`;
        html += `<li><span class="label">建筑栋数</span><span class="value">${attr.building_count || "—"}</span></li>`;
        html += `</ul></div>`;

        // BIM 明细
        if (c.has_bim) {
            const bim = c.bim_elements || {};
            html += `<div class="detail-card">`;
            html += `<div class="preview-header">`;
            html += `<h3>BIM 建筑预览</h3>`;
            html += `<div class="view-toggle">`;
            html += `<button class="toggle-btn active" data-view="2d" id="toggleBim2d">2D 平面图</button>`;
            html += `<button class="toggle-btn" data-view="3d" id="toggleBim3d">3D 体量</button>`;
            html += `<button class="toggle-btn" data-view="gltf" id="toggleBimGltf">GLTF 模型</button>`;
            html += `</div>`;
            html += `</div>`;
            html += `<div id="bimPlanSvg" class="svg-preview-container">生成中...</div>`;
            html += `<div id="bimPlan3d" class="svg-preview-container hidden">3D 加载中...</div>`;
            html += `<div id="bimGltfContainer" class="svg-preview-container hidden">GLTF 模型加载中...</div>`;
            html += `<p class="svg-hint" id="bimHint">基于 IFC 构件类型计数生成简化平面图（墙体=矩形/柱=方块/门=弧线/窗=细线）</p>`;
            html += `</div>`;

            html += `<div class="detail-card"><h3>BIM 构件类型分布</h3>`;
            const counts = bim.element_type_counts || {};
            const labels = Object.keys(counts);
            const data = Object.values(counts);
            html += `<div class="chart-container"><canvas id="bimChart"></canvas></div>`;
            html += `<ul class="detail-list">
                <li><span class="label">总构件数</span><span class="value">${bim.total_elements || "—"}</span></li>
                <li><span class="label">空间数</span><span class="value">${bim.space_count || "—"}</span></li>
                <li><span class="label">楼层数</span><span class="value">${Object.keys(bim.storey_heights || {}).length}</span></li>
            </ul></div>`;

            // 材质明细
            const mat = bim.material_breakdown || {};
            if (Object.keys(mat).length) {
                html += `<div class="detail-card"><h3>材料分布</h3><ul class="detail-list">`;
                for (const [k, v] of Object.entries(mat)) {
                    html += `<li><span class="label">${k}</span><span class="value">${v.elements} 个 / ${fmt(v.volume_m3, 0)} m³</span></li>`;
                }
                html += `</ul></div>`;
            }
        }

        // CAD 明细
        if (c.has_cad) {
            const cad = c.cad_indicators || {};
            const layers = cad.layers || {};
            html += `<div class="detail-card"><h3>CAD 图形预览</h3>`;
            html += `<div style="margin-bottom:10px;display:flex;gap:8px;flex-wrap:wrap;align-items:center;justify-content:space-between;">`;
            html += `<a href="/cad-viewer?case_id=${encodeURIComponent(c.case_id)}" class="btn btn-primary" target="_blank" style="text-decoration:none;">🔷 CAD-Viewer 交互预览</a>`;
            html += `</div>`;

            // 缩放工具栏
            html += `<div class="cad-viewport-toolbar">`;
            html += `<span class="svg-hint" style="margin:0">从 DXF 模型空间渲染（按图层着色：墙体/门/窗/轴线/红线）</span>`;
            html += `<div class="cad-zoom-controls">`;
            html += `<button type="button" data-zoom="out" title="缩小（或按住 Ctrl/⌘ 滚轮向下）">−</button>`;
            html += `<span class="cad-zoom-label" id="cadZoomLabel">100%</span>`;
            html += `<button type="button" data-zoom="in" title="放大（或按住 Ctrl/⌘ 滚轮向上）">+</button>`;
            html += `<button type="button" data-zoom="fit" title="适应窗口">适应</button>`;
            html += `<button type="button" data-zoom="reset" title="重置为 100%">1:1</button>`;
            html += `</div></div>`;

            // 充满显示框的缩放视图
            html += `<div id="cadSvgViewport" class="cad-svg-viewport" title="滚轮缩放 · 拖拽平移">`;
            html += `<div id="cadSvgStage" class="cad-svg-stage"><div id="cadPreviewSvg" class="svg-preview-container">加载中...</div></div>`;
            html += `</div>`;
            html += `</div>`;

            html += `<div class="detail-card"><h3>CAD 图层列表</h3>`;
            html += `<div class="chart-container"><canvas id="cadChart"></canvas></div>`;
            html += `<ul class="detail-list">
                <li><span class="label">建筑轮廓数</span><span class="value">${cad.building_outlines_count || 0}</span></li>
                <li><span class="label">用地红线</span><span class="value">${cad.site_boundary || "无"}</span></li>
                <li><span class="label">数据完整度</span><span class="value">${pct(cad.data_completeness || 0)}</span></li>
                <li><span class="label">天正版本</span><span class="value">${cad.tarch_version || "无"}</span></li>
            </ul></div>`;
            // 图层明细表
            html += `<div class="detail-card"><h3>图层明细</h3><table class="case-table"><thead><tr><th>标准图层</th><th>原始名称</th><th>实体数</th><th>类型</th></tr></thead><tbody>`;
            for (const [k, v] of Object.entries(layers)) {
                html += `<tr><td>${k}</td><td>${(v.original_names || []).join(", ")}</td><td>${v.entity_count}</td><td>${JSON.stringify(v.entity_types || {})}</td></tr>`;
            }
            html += `</tbody></table></div>`;
        }

        // Meta
        const meta = c.meta || {};
        html += `<div class="detail-card"><h3>元信息</h3><ul class="detail-list">`;
        if (meta.ifc_schema) html += `<li><span class="label">IFC Schema</span><span class="value">${meta.ifc_schema}</span></li>`;
        if (meta.authoring_tool) html += `<li><span class="label">创作工具</span><span class="value">${meta.authoring_tool}</span></li>`;
        if (meta.dxf_version) html += `<li><span class="label">DXF 版本</span><span class="value">${meta.dxf_version}</span></li>`;
        html += `<li><span class="label">解析模式</span><span class="value">${meta.parse_mode || "—"}</span></li>`;
        if (meta.file_hash) html += `<li><span class="label">文件哈希</span><span class="value" style="font-family:monospace">${meta.file_hash}</span></li>`;
        if (meta.warnings && meta.warnings.length) {
            html += `<li><span class="label">警告</span><span class="value" style="color:var(--warning)">${meta.warnings.join("; ")}</span></li>`;
        }
        html += `</ul></div>`;

        body.innerHTML = html;
        modal.classList.remove("hidden");

        // 渲染图表 + SVG 预览
        setTimeout(() => {
            // BIM 平面图 SVG（前端生成）
            if (c.has_bim) {
                renderBimPlanSvg(c);

                // 2D/3D/GLTF 切换
                const toggle3d = document.getElementById("toggleBim3d");
                const toggle2d = document.getElementById("toggleBim2d");
                const toggleGltf = document.getElementById("toggleBimGltf");
                const svgContainer = document.getElementById("bimPlanSvg");
                const d3Container = document.getElementById("bimPlan3d");
                const gltfContainer = document.getElementById("bimGltfContainer");
                const hintEl = document.getElementById("bimHint");
                let d3Rendered = false;
                let gltfRendered = false;

                // 隐藏所有视图并取消激活所有按钮
                const hideAllViews = () => {
                    svgContainer.classList.add("hidden");
                    d3Container.classList.add("hidden");
                    if (gltfContainer) gltfContainer.classList.add("hidden");
                    toggle2d.classList.remove("active");
                    toggle3d.classList.remove("active");
                    if (toggleGltf) toggleGltf.classList.remove("active");
                };

                if (toggle3d) {
                    toggle3d.addEventListener("click", () => {
                        hideAllViews();
                        toggle3d.classList.add("active");
                        d3Container.classList.remove("hidden");
                        if (hintEl) hintEl.textContent = "基于 IFC 构件类型计数生成 3D 建筑体量（拖拽旋转 · 滚轮缩放）";
                        if (!d3Rendered) {
                            d3Rendered = true;
                            const t0 = Date.now();
                            const tryRender3D = () => {
                                if (window.renderBimPlan3D) {
                                    try {
                                        window.renderBimPlan3D(c, d3Container);
                                    } catch (e) {
                                        console.error('3D 渲染失败:', e);
                                        d3Rendered = false;
                                        d3Container.innerHTML = '<p style="color:#ef4444;padding:12px">3D 渲染失败: ' + (e && e.message ? e.message : e) + '</p>';
                                    }
                                    return;
                                }
                                // 兜底：动态加载 bim-3d 模块（暴露真实错误，便于定位）
                                if (!window.__bim3dLoadPromise) {
                                    window.__bim3dLoadPromise = import('/static/bim-3d.js').catch((err) => err);
                                }
                                if (Date.now() - t0 > 10000) {
                                    window.__bim3dLoadPromise.then((res) => {
                                        const msg = res instanceof Error ? res.message : '模块加载超时';
                                        d3Container.innerHTML = '<p style="color:#ef4444;padding:12px">3D 模块加载失败：' + msg + '<br>请按 F12 打开 Console 查看详细错误。</p>';
                                    });
                                    return;
                                }
                                setTimeout(tryRender3D, 100);
                            };
                            requestAnimationFrame(tryRender3D);
                        }
                    });
                }

                if (toggle2d) {
                    toggle2d.addEventListener("click", () => {
                        hideAllViews();
                        toggle2d.classList.add("active");
                        svgContainer.classList.remove("hidden");
                        if (hintEl) hintEl.textContent = "基于 IFC 构件类型计数生成简化平面图（墙体=矩形/柱=方块/门=弧线/窗=细线）";
                    });
                }

                if (toggleGltf) {
                    toggleGltf.addEventListener("click", () => {
                        hideAllViews();
                        toggleGltf.classList.add("active");
                        gltfContainer.classList.remove("hidden");
                        if (hintEl) hintEl.textContent = "加载示例 GLTF/GLB 建筑模型（支持动画 · 拖拽旋转 · 滚轮缩放）";
                        if (!gltfRendered) {
                            gltfRendered = true;
                            const t0 = Date.now();
                            const tryLoadGLTF = () => {
                                if (window.loadGLTFModel) {
                                    try {
                                        window.loadGLTFModel('/static/models/sample-building.glb', gltfContainer);
                                    } catch (e) {
                                        console.error('GLTF 加载失败:', e);
                                        gltfRendered = false;
                                        gltfContainer.innerHTML = '<p style="color:#ef4444;padding:12px">GLTF 加载失败: ' + (e && e.message ? e.message : e) + '</p>';
                                    }
                                    return;
                                }
                                if (!window.__bim3dLoadPromise) {
                                    window.__bim3dLoadPromise = import('/static/bim-3d.js').catch((err) => err);
                                }
                                if (Date.now() - t0 > 10000) {
                                    window.__bim3dLoadPromise.then((res) => {
                                        const msg = res instanceof Error ? res.message : '模块加载超时';
                                        gltfContainer.innerHTML = '<p style="color:#ef4444;padding:12px">GLTF 模块加载失败：' + msg + '<br>请按 F12 打开 Console 查看详细错误。</p>';
                                    });
                                    return;
                                }
                                setTimeout(tryLoadGLTF, 100);
                            };
                            requestAnimationFrame(tryLoadGLTF);
                        }
                    });
                }
                const ctx = document.getElementById("bimChart");
                if (ctx) {
                    const counts = c.bim_elements.element_type_counts || {};
                    new Chart(ctx, {
                        type: "doughnut",
                        data: {
                            labels: Object.keys(counts),
                            datasets: [{
                                data: Object.values(counts),
                                backgroundColor: [
                                    "#8b5cf6", "#ec4899", "#f97316", "#10b981",
                                    "#3b82f6", "#f59e0b", "#ef4444", "#06b6d4",
                                    "#84cc16", "#a855f7",
                                ],
                            }],
                        },
                        options: {
                            responsive: true,
                            maintainAspectRatio: false,
                            plugins: {
                                legend: { position: "right", labels: { font: { size: 11 } } },
                            },
                        },
                    });
                }
            }
            // CAD SVG（调用后端 API）
            if (c.has_cad) {
                loadCadPreviewSvg(c.case_id);
                setupCadSvgZoom();
                const ctx = document.getElementById("cadChart");
                if (ctx) {
                    const layers = c.cad_indicators.layers || {};
                    new Chart(ctx, {
                        type: "bar",
                        data: {
                            labels: Object.keys(layers),
                            datasets: [{
                                label: "实体数",
                                data: Object.values(layers).map(v => v.entity_count),
                                backgroundColor: "#f97316",
                            }],
                        },
                        options: {
                            responsive: true,
                            maintainAspectRatio: false,
                            indexAxis: "y",
                            plugins: { legend: { display: false } },
                        },
                    });
                }
            }

            // 自动滚动到图形预览区（由 renderBimPlanSvg/loadCadPreviewSvg 完成后触发）
        }, 50);
    };

    // ===========================================================================
    // 图形预览 — BIM 平面图（前端 SVG 生成）
    // ===========================================================================

    function renderBimPlanSvg(c) {
        const container = document.getElementById("bimPlanSvg");
        if (!container) return;

        const bim = c.bim_elements || {};
        const counts = bim.element_type_counts || {};
        const wallCount = (counts.IfcWall || 0) + (counts.IfcWallStandardCase || 0);
        const columnCount = counts.IfcColumn || 0;
        const doorCount = counts.IfcDoor || 0;
        const windowCount = counts.IfcWindow || 0;
        const slabCount = counts.IfcSlab || 0;
        const storeys = Object.keys(bim.storey_heights || {});
        const storeyCount = storeys.length || 1;

        // 计算 SVG 尺寸
        const svgW = 600;
        const svgH = 400;

        // 建筑外轮廓（简化为矩形，根据楼层数估算）
        const bldgW = Math.min(500, Math.max(200, wallCount * 1.5));
        const bldgH = Math.min(300, Math.max(150, Math.sqrt(slabCount || 1) * 12));
        const offsetX = (svgW - bldgW) / 2;
        const offsetY = (svgH - bldgH) / 2;

        let svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${svgW} ${svgH}" style="width:100%;height:auto;background:#fafafa;font-family:sans-serif;font-size:10px">`;
        svg += `<rect width="${svgW}" height="${svgH}" fill="#fafafa"/>`;

        // 标题
        svg += `<text x="${svgW / 2}" y="20" font-size="12" font-weight="600" fill="#1f2937" text-anchor="middle">${c.case_name}</text>`;
        svg += `<text x="${svgW / 2}" y="36" font-size="10" fill="#6b7280" text-anchor="middle">${storeyCount} 层 · 墙 ${wallCount} · 柱 ${columnCount} · 门 ${doorCount} · 窗 ${windowCount}</text>`;

        // 外墙（粗线）
        svg += `<rect x="${offsetX}" y="${offsetY}" width="${bldgW}" height="${bldgH}" fill="none" stroke="#374151" stroke-width="3"/>`;

        // 内墙分隔（根据 wallCount 决定密度）
        const wallDivisions = Math.min(8, Math.max(2, Math.floor(wallCount / 40)));
        for (let i = 1; i < wallDivisions; i++) {
            const x = offsetX + (bldgW / wallDivisions) * i;
            svg += `<line x1="${x}" y1="${offsetY}" x2="${x}" y2="${offsetY + bldgH}" stroke="#6b7280" stroke-width="1.2"/>`;
        }
        // 横向分隔
        const hDivisions = Math.min(4, Math.max(1, Math.floor(storeyCount / 3)));
        for (let i = 1; i < hDivisions; i++) {
            const y = offsetY + (bldgH / hDivisions) * i;
            svg += `<line x1="${offsetX}" y1="${y}" x2="${offsetX + bldgW}" y2="${y}" stroke="#9ca3af" stroke-width="0.8" stroke-dasharray="4 2"/>`;
        }

        // 柱子（方块阵列）
        const cols = Math.min(6, Math.max(2, Math.ceil(Math.sqrt(columnCount / storeyCount || 1))));
        const rows = Math.min(4, Math.max(2, Math.ceil(columnCount / (cols * storeyCount) || 1)));
        for (let r = 0; r < rows; r++) {
            for (let cc = 0; cc < cols; cc++) {
                const cx = offsetX + (bldgW / (cols + 1)) * (cc + 1);
                const cy = offsetY + (bldgH / (rows + 1)) * (r + 1);
                svg += `<rect x="${cx - 3}" y="${cy - 3}" width="6" height="6" fill="#3b82f6" stroke="#1e40af" stroke-width="0.5"/>`;
            }
        }

        // 门（弧线，底部）
        const doorPositions = Math.min(4, Math.max(1, Math.floor(doorCount / storeyCount / 10)));
        for (let i = 0; i < doorPositions; i++) {
            const dx = offsetX + (bldgW / (doorPositions + 1)) * (i + 1);
            const dy = offsetY + bldgH;
            svg += `<path d="M ${dx - 8} ${dy} A 8 8 0 0 1 ${dx} ${dy - 8}" fill="none" stroke="#10b981" stroke-width="1.5"/>`;
            svg += `<line x1="${dx}" y1="${dy}" x2="${dx}" y2="${dy - 8}" stroke="#10b981" stroke-width="1.5"/>`;
        }

        // 窗（双线，两侧）
        const winPerSide = Math.min(3, Math.max(1, Math.floor(windowCount / storeyCount / 15)));
        for (let i = 0; i < winPerSide; i++) {
            const wy = offsetY + (bldgH / (winPerSide + 1)) * (i + 1);
            // 左侧窗
            svg += `<line x1="${offsetX}" y1="${wy}" x2="${offsetX}" y2="${wy + 12}" stroke="#3b82f6" stroke-width="2"/>`;
            svg += `<line x1="${offsetX - 2}" y1="${wy}" x2="${offsetX + 2}" y2="${wy}" stroke="#3b82f6" stroke-width="0.5"/>`;
            svg += `<line x1="${offsetX - 2}" y1="${wy + 12}" x2="${offsetX + 2}" y2="${wy + 12}" stroke="#3b82f6" stroke-width="0.5"/>`;
            // 右侧窗
            svg += `<line x1="${offsetX + bldgW}" y1="${wy}" x2="${offsetX + bldgW}" y2="${wy + 12}" stroke="#3b82f6" stroke-width="2"/>`;
            svg += `<line x1="${offsetX + bldgW - 2}" y1="${wy}" x2="${offsetX + bldgW + 2}" y2="${wy}" stroke="#3b82f6" stroke-width="0.5"/>`;
            svg += `<line x1="${offsetX + bldgW - 2}" y1="${wy + 12}" x2="${offsetX + bldgW + 2}" y2="${wy + 12}" stroke="#3b82f6" stroke-width="0.5"/>`;
        }

        // 楼层标高（左侧）
        const floorLabels = storeys.slice(0, Math.min(storeys.length, 5));
        floorLabels.forEach((name, i) => {
            const y = offsetY + (bldgH / (floorLabels.length + 1)) * (i + 1);
            svg += `<text x="${offsetX - 5}" y="${y + 3}" font-size="9" fill="#9ca3af" text-anchor="end">${name}</text>`;
        });

        // 图例
        const legendY = svgH - 20;
        svg += `<g font-size="9" fill="#4b5563">`;
        svg += `<rect x="20" y="${legendY - 3}" width="6" height="6" fill="#3b82f6"/><text x="30" y="${legendY + 3}">柱</text>`;
        svg += `<path d="M 60 ${legendY} A 6 6 0 0 1 66 ${legendY - 6}" fill="none" stroke="#10b981" stroke-width="1.2"/><text x="72" y="${legendY + 3}">门</text>`;
        svg += `<line x1="100" y1="${legendY - 3}" x2="100" y2="${legendY + 3}" stroke="#3b82f6" stroke-width="2"/><text x="106" y="${legendY + 3}">窗</text>`;
        svg += `<line x1="140" y1="${legendY}" x2="160" y2="${legendY}" stroke="#374151" stroke-width="3"/><text x="166" y="${legendY + 3}">外墙</text>`;
        svg += `<line x1="210" y1="${legendY}" x2="230" y2="${legendY}" stroke="#6b7280" stroke-width="1.2"/><text x="236" y="${legendY + 3}">内墙</text>`;
        svg += `</g>`;

        svg += `</svg>`;
        container.innerHTML = svg;
        // SVG 生成后滚动到预览区域
        _scrollToPreview(container);
    }

    // ===========================================================================
    // 图形预览 — CAD SVG（调用后端 API）
    // ===========================================================================

    async function loadCadPreviewSvg(caseId) {
        const container = document.getElementById("cadPreviewSvg");
        if (!container) return;

        try {
            const res = await fetch(`/api/cad/preview-by-case/${encodeURIComponent(caseId)}`);
            if (!res.ok) {
                const err = await res.json().catch(() => ({ detail: res.statusText }));
                container.innerHTML = `<div class="svg-error">无法加载 CAD 图形：${err.detail || res.status}</div>`;
                return;
            }
            const svg = await res.text();
            container.innerHTML = svg;
            // SVG 加载后滚动到预览区域
            _scrollToPreview(container);
        } catch (e) {
            container.innerHTML = `<div class="svg-error">加载失败：${e.message}</div>`;
        }
    }

    // CAD 图形缩放 / 平移视图
    // 让 CAD 图形充满固定高度的显示框，并提供 放大/缩小/适应/重置 与滚轮缩放、拖拽平移。
    function setupCadSvgZoom() {
        const viewport = document.getElementById("cadSvgViewport");
        const stage = document.getElementById("cadSvgStage");
        const label = document.getElementById("cadZoomLabel");
        if (!viewport || !stage) return;

        let zoom = 1, tx = 0, ty = 0;
        const MIN_ZOOM = 0.2, MAX_ZOOM = 12;

        const apply = () => {
            stage.style.transform = `translate(${tx}px, ${ty}px) scale(${zoom})`;
            if (label) label.textContent = Math.round(zoom * 100) + "%";
            viewport.dataset.zoom = String(zoom);
        };

        // 以视口内某点 (cx, cy) 为锚点缩放，保持该点下的内容位置稳定
        const zoomAt = (factor, cx, cy) => {
            const rect = viewport.getBoundingClientRect();
            const ox = cx != null ? cx : rect.width / 2;
            const oy = cy != null ? cy : rect.height / 2;
            const newZoom = Math.min(MAX_ZOOM, Math.max(MIN_ZOOM, zoom * factor));
            const k = newZoom / zoom;
            tx = ox - (ox - tx) * k;
            ty = oy - (oy - ty) * k;
            zoom = newZoom;
            apply();
        };

        const fit = () => { zoom = 1; tx = 0; ty = 0; apply(); };

        // 工具栏按钮
        viewport.querySelectorAll("[data-zoom]").forEach((btn) => {
            btn.addEventListener("click", () => {
                const action = btn.dataset.zoom;
                if (action === "in") zoomAt(1.25);
                else if (action === "out") zoomAt(0.8);
                else if (action === "fit") fit();
                else if (action === "reset") { zoom = 1; tx = 0; ty = 0; apply(); }
            });
        });

        // 滚轮缩放（无论是否按住 Ctrl/⌘ 都缩放，避免页面滚动）
        viewport.addEventListener("wheel", (e) => {
            e.preventDefault();
            const rect = viewport.getBoundingClientRect();
            zoomAt(e.deltaY < 0 ? 1.1 : 0.9, e.clientX - rect.left, e.clientY - rect.top);
        }, { passive: false });

        // 拖拽平移（指针捕获，避免污染 window 事件）
        let dragging = false, startX = 0, startY = 0;
        viewport.addEventListener("pointerdown", (e) => {
            if (e.target.closest(".cad-zoom-controls")) return; // 点在按钮上不触发平移
            if (e.button !== 0) return;
            dragging = true;
            startX = e.clientX - tx;
            startY = e.clientY - ty;
            viewport.classList.add("grabbing");
            try { viewport.setPointerCapture(e.pointerId); } catch (_) {}
        });
        viewport.addEventListener("pointermove", (e) => {
            if (!dragging) return;
            tx = e.clientX - startX;
            ty = e.clientY - startY;
            apply();
        });
        const endDrag = (e) => {
            if (!dragging) return;
            dragging = false;
            viewport.classList.remove("grabbing");
            try { viewport.releasePointerCapture(e.pointerId); } catch (_) {}
        };
        viewport.addEventListener("pointerup", endDrag);
        viewport.addEventListener("pointercancel", endDrag);

        apply();
    }

    // 滚动到图形预览区域（内部工具函数）
    function _scrollToPreview(target) {
        const modalBody = document.querySelector(".modal-body");
        if (!modalBody || !target) return;
        const targetRect = target.getBoundingClientRect();
        const bodyRect = modalBody.getBoundingClientRect();
        const offset = targetRect.top - bodyRect.top + modalBody.scrollTop - 20;
        modalBody.scrollTo({ top: Math.max(0, offset), behavior: "smooth" });
    }

    // ===========================================================================
    // 检索配置（用户自定义指标项与权重，系统仅给建议值）
    // ===========================================================================

    // 从后端拉取系统建议项并渲染面板
    async function loadRetrieveConfig() {
        try {
            const res = await api("/retrieval/weights");
            const d = res.data || {};
            const dims = d.dim_indicators || [];
            const inds = d.attribute_indicators || [];
            const enabled = d.enabled_by_default || inds.map(i => i.key);
            RET_CFG.dims = {};
            dims.forEach(x => { RET_CFG.dims[x.key] = x.default_weight; });
            RET_CFG.indicators = {};
            inds.forEach(x => {
                RET_CFG.indicators[x.key] = {
                    label: x.label,
                    enabled: enabled.includes(x.key),
                    weight: x.default_weight,
                    min: x.min,
                    max: x.max,
                };
            });
            renderIndicatorList();
            renderDimList();
        } catch (e) {
            toast("加载检索配置失败: " + e.message, "error");
        }
    }

    function renderIndicatorList() {
        const el = document.getElementById("indicatorList");
        if (!el) return;
        el.innerHTML = Object.entries(RET_CFG.indicators).map(([key, v]) => `
            <div class="indicator-row">
                <label class="indicator-check">
                    <input type="checkbox" data-ind="${key}" ${v.enabled ? "checked" : ""}>
                    <span class="indicator-label">${v.label}</span>
                </label>
                <input type="number" class="indicator-weight" data-indw="${key}"
                       value="${v.weight}" step="0.05" min="0" max="1">
            </div>
        `).join("");
        el.querySelectorAll('input[type="checkbox"][data-ind]').forEach(cb => {
            cb.addEventListener("change", () => {
                RET_CFG.indicators[cb.dataset.ind].enabled = cb.checked;
            });
        });
        el.querySelectorAll('input[data-indw]').forEach(inp => {
            inp.addEventListener("input", () => {
                const val = parseFloat(inp.value);
                RET_CFG.indicators[inp.dataset.indw].weight = isNaN(val) ? 0 : val;
            });
        });
    }

    function renderDimList() {
        const el = document.getElementById("dimList");
        if (!el) return;
        const labels = { attr: "属性相似度", bim: "BIM 构件构成", cad: "CAD 图层相似度" };
        el.innerHTML = Object.keys(RET_CFG.dims).map(key => `
            <div class="dim-row">
                <span class="dim-label">${labels[key] || key}</span>
                <input type="number" class="dim-weight" data-dim="${key}"
                       value="${RET_CFG.dims[key]}" step="0.05" min="0" max="1">
            </div>
        `).join("");
        el.querySelectorAll('input[data-dim]').forEach(inp => {
            inp.addEventListener("input", () => {
                const val = parseFloat(inp.value);
                RET_CFG.dims[inp.dataset.dim] = isNaN(val) ? 0 : val;
            });
        });
    }

    // 构建请求 payload：仅包含用户勾选的指标及其权重
    function buildRetrieveConfig() {
        const indicator_weights = {};
        Object.entries(RET_CFG.indicators).forEach(([key, v]) => {
            if (v.enabled) indicator_weights[key] = v.weight;
        });
        return {
            indicator_weights,
            weights: { ...RET_CFG.dims },
        };
    }

    // ===========================================================================
    // 检索视图
    // ===========================================================================

    async function retrieveByBuiltin() {
        const caseId = document.getElementById("builtinCaseSelect").value;
        if (!caseId) return toast("请选择查询案例", "error");
        showLoading("检索中...");
        try {
            const res = await api("/retrieval/by-case-id", {
                method: "POST",
                body: { case_id: caseId, top_k: 5, ...buildRetrieveConfig() },
            });
            renderResults(res);
        } catch (e) {
            toast("检索失败: " + e.message, "error");
        } finally {
            hideLoading();
        }
    }

    async function retrieveByManual() {
        const body = {
            plot_ratio: parseFloat(document.getElementById("m-plot-ratio").value),
            building_density: parseFloat(document.getElementById("m-density").value),
            green_ratio: parseFloat(document.getElementById("m-green").value),
            total_floor_area_m2: parseFloat(document.getElementById("m-area").value),
            height_m: parseFloat(document.getElementById("m-height").value),
            storeys: parseInt(document.getElementById("m-storeys").value),
            building_count: parseInt(document.getElementById("m-count").value),
            top_k: parseInt(document.getElementById("m-topk").value),
        };
        showLoading("检索中...");
        try {
            const res = await api("/retrieval/by-manual", {
                method: "POST",
                body: { ...body, ...buildRetrieveConfig() },
            });
            renderResults(res);
        } catch (e) {
            toast("检索失败: " + e.message, "error");
        } finally {
            hideLoading();
        }
    }

    async function retrieveByUpload() {
        if (!state.uploadedCase) return toast("请先上传文件", "error");
        // 用上传的案例作为查询案例，检索内置案例库
        showLoading("检索中...");
        try {
            // 将上传案例作为查询案例，调用 by-case-id 风格的检索
            // 由于上传案例不在案例库，我们走 ab-compare 或独立的检索路径
            // 简化：使用上传案例的 attribute_value 做手工检索
            const attr = state.uploadedCase.attribute_value || {};
            const res = await api("/retrieval/by-manual", {
                method: "POST",
                body: {
                    plot_ratio: attr.plot_ratio || 0.5,
                    building_density: attr.building_density || 0.5,
                    green_ratio: attr.green_ratio || 0.5,
                    total_floor_area_m2: attr.total_floor_area_m2 || 0.5,
                    height_m: attr.height_m || 0.5,
                    storeys: attr.storeys || 1,
                    building_count: attr.building_count || 1,
                    top_k: 5,
                    ...buildRetrieveConfig(),
                },
            });
            // 在结果前面展示上传案例信息
            renderResults(res, state.uploadedCase);
        } catch (e) {
            toast("检索失败: " + e.message, "error");
        } finally {
            hideLoading();
        }
    }

    async function abCompare() {
        const caseId = document.getElementById("builtinCaseSelect").value;
        if (!caseId) return toast("请选择查询案例", "error");
        showLoading("A/B 对比中...");
        try {
            const res = await api("/retrieval/ab-compare", {
                method: "POST",
                body: { case_id: caseId, top_k: 5 },
            });
            renderABResults(res);
        } catch (e) {
            toast("对比失败: " + e.message, "error");
        } finally {
            hideLoading();
        }
    }

    function renderResults(res, queryCaseOverride) {
        const container = document.getElementById("resultsContainer");
        const modeBadge = document.getElementById("resultsMode");
        const title = document.getElementById("resultsTitle");

        const mode = res.meta?.mode || "fallback";
        modeBadge.className = "mode-badge " + (mode === "cbrkit" ? "cbrkit" : "");
        modeBadge.textContent = mode === "cbrkit" ? "CBRkit" : "降级模式";
        const cfgEl = document.getElementById("resultsConfig");
        if (cfgEl) {
            const iw = res.meta && res.meta.indicator_weights;
            if (iw) {
                const active = Object.keys(iw).filter(k => iw[k] > 0);
                cfgEl.textContent = `指标 ${active.length} 项（已自定义）`;
            } else {
                cfgEl.textContent = "";
            }
        }

        const queryCase = queryCaseOverride || res.query_case;
        title.innerHTML = `Top-${res.results.length} 检索结果`;

        if (!res.results || res.results.length === 0) {
            container.innerHTML = `<div class="empty-state"><p>未找到相似案例</p></div>`;
            return;
        }

        let html = "";
        // 展示查询案例
        if (queryCase) {
            html += `<div class="result-card" style="border-left:4px solid var(--primary)">
                <div class="result-card-header">
                    <span><strong>查询案例</strong> ${sourceBadge(queryCase.source || "manual")}</span>
                </div>
                <div><strong>${queryCase.case_name || "手工查询"}</strong></div>
                <div class="result-meta">
                    <div class="result-meta-item"><span class="result-meta-label">容积率</span><span class="result-meta-value">${fmt(queryCase.attribute_value?.plot_ratio)}</span></div>
                    <div class="result-meta-item"><span class="result-meta-label">密度</span><span class="result-meta-value">${pct(queryCase.attribute_value?.building_density)}</span></div>
                    <div class="result-meta-item"><span class="result-meta-label">总建面</span><span class="result-meta-value">${fmt(queryCase.attribute_value?.total_floor_area_m2, 0)}</span></div>
                    <div class="result-meta-item"><span class="result-meta-label">高度</span><span class="result-meta-value">${fmt(queryCase.attribute_value?.height_m, 1)}m</span></div>
                </div>
            </div>`;
        }

        // 展示 Top-N
        res.results.forEach((r, i) => {
            const attr = r.attribute_value || {};
            const sim = r.similarity_detail || {};
            html += `<div class="result-card" onclick="window.__showDetail('${r.case_id}')">
                <div class="result-card-header">
                    <span>
                        <span class="result-rank">${i + 1}</span>
                        <span class="result-name">${r.case_name}</span>
                        ${sourceBadge(r.source)}
                    </span>
                    <span class="result-score">${(r.score * 100).toFixed(2)}%</span>
                </div>
                <div class="result-meta">
                    <div class="result-meta-item"><span class="result-meta-label">容积率</span><span class="result-meta-value">${fmt(attr.plot_ratio)}</span></div>
                    <div class="result-meta-item"><span class="result-meta-label">密度</span><span class="result-meta-value">${pct(attr.building_density)}</span></div>
                    <div class="result-meta-item"><span class="result-meta-label">总建面</span><span class="result-meta-value">${fmt(attr.total_floor_area_m2, 0)}</span></div>
                    <div class="result-meta-item"><span class="result-meta-label">高度</span><span class="result-meta-value">${fmt(attr.height_m, 1)}m</span></div>
                </div>`;
            // 相似度明细（分维度条形可视化，含增强维度 geo/struct/space）
            const detailHtml = renderSimilarityDetail(sim);
            if (detailHtml) {
                html += `<div class="sim-detail">${detailHtml}</div>`;
            }
            html += `</div>`;
        });

        container.innerHTML = html;
    }

    // 分维度相似度条形：仅渲染 active 的维度（attr/bim/cad 恒显，geo/struct/space 按需）
    function renderSimilarityDetail(sim) {
        if (!sim) return '';
        const dims = [
            { key: 'attr', label: '属性' },
            { key: 'bim', label: 'BIM' },
            { key: 'cad', label: 'CAD' },
            { key: 'struct', label: '结构' },
            { key: 'geo', label: '几何' },
            { key: 'space', label: '空间' },
        ];
        const colorByKey = {
            attr: 'var(--primary)', bim: '#8b5cf6', cad: '#f97316',
            struct: '#0ea5e9', geo: '#22c55e', space: '#eab308',
        };
        const rows = dims.map(d => {
            const v = sim[d.key];
            if (!v || v.active === false) return '';
            const score = (typeof v === 'number') ? v : (v.score || 0);
            const pctVal = Math.round(score * 100);
            return `<div class="sim-row">
                <span class="sim-label">${d.label}</span>
                <div class="sim-bar"><div class="sim-fill" style="width:${pctVal}%;background:${colorByKey[d.key]}"></div></div>
                <span class="sim-pct">${pctVal}%</span>
            </div>`;
        }).filter(Boolean).join('');
        return rows;
    }

    function renderABResults(res) {
        const container = document.getElementById("resultsContainer");
        const modeBadge = document.getElementById("resultsMode");
        modeBadge.className = "mode-badge";
        modeBadge.textContent = "A/B 对比";

        let html = `<div class="result-card" style="background:#fef3c7;border-color:#fcd34d">
            <strong>A/B 对比结果</strong><br>
            <small>CBRkit 可用: ${res.cbrkit_available ? "✓" : "✗"}</small><br>
            ${res.cbrkit_error ? `<small style="color:var(--danger)">错误: ${res.cbrkit_error}</small><br>` : ""}
            <small>Spearman 等级相关: ${res.rank_correlation != null ? res.rank_correlation : "N/A"}</small>
        </div>`;

        const colStyle = "grid-template-columns: 1fr 1fr; gap:12px;";
        html += `<div style="display:grid;${colStyle}">`;

        // CBRkit 列
        html += `<div><h3 style="margin-bottom:8px;color:var(--primary)">CBRkit</h3>`;
        if (res.cbrkit_results && res.cbrkit_results.length) {
            res.cbrkit_results.forEach((r, i) => {
                html += `<div class="result-card" style="padding:8px;margin-bottom:8px">
                    <div style="display:flex;justify-content:space-between">
                        <span><span class="result-rank" style="width:20px;height:20px;font-size:11px">${i + 1}</span>${r.case_name}</span>
                        <span class="result-score">${(r.score * 100).toFixed(2)}%</span>
                    </div>
                </div>`;
            });
        } else {
            html += `<p style="color:var(--text-light);font-size:12px">N/A</p>`;
        }
        html += `</div>`;

        // Fallback 列
        html += `<div><h3 style="margin-bottom:8px;color:var(--warning)">降级模式</h3>`;
        if (res.fallback_results && res.fallback_results.length) {
            res.fallback_results.forEach((r, i) => {
                html += `<div class="result-card" style="padding:8px;margin-bottom:8px">
                    <div style="display:flex;justify-content:space-between">
                        <span><span class="result-rank" style="width:20px;height:20px;font-size:11px">${i + 1}</span>${r.case_name}</span>
                        <span class="result-score">${(r.score * 100).toFixed(2)}%</span>
                    </div>
                </div>`;
            });
        }
        html += `</div></div>`;

        container.innerHTML = html;
    }

    // ===========================================================================
    // 文件上传
    // ===========================================================================

    function setupUpload() {
        const zone = document.getElementById("uploadZone");
        const input = document.getElementById("fileInput");
        const result = document.getElementById("uploadResult");
        const retrieveBtn = document.getElementById("retrieveByUploadBtn");

        zone.addEventListener("click", () => input.click());
        zone.addEventListener("dragover", e => {
            e.preventDefault();
            zone.classList.add("dragover");
        });
        zone.addEventListener("dragleave", () => zone.classList.remove("dragover"));
        zone.addEventListener("drop", e => {
            e.preventDefault();
            zone.classList.remove("dragover");
            if (e.dataTransfer.files.length) {
                input.files = e.dataTransfer.files;
                handleUpload(input.files[0]);
            }
        });
        input.addEventListener("change", () => {
            if (input.files.length) handleUpload(input.files[0]);
        });

        async function handleUpload(file) {
            showLoading("解析文件中...");
            const isIFC = /\.(ifc|ifczip|ifcxml)$/i.test(file.name);
            const isDXF = /\.(dxf|dwg)$/i.test(file.name);
            if (!isIFC && !isDXF) {
                hideLoading();
                toast("不支持的文件类型", "error");
                return;
            }

            const fd = new FormData();
            fd.append("file", file);
            try {
                const endpoint = isIFC ? "/bim/upload" : "/cad/upload";
                const res = await api(endpoint, { method: "POST", body: fd });
                state.uploadedCase = res.case;
                result.classList.remove("hidden");
                result.innerHTML = `
                    <strong>✓ 解析成功</strong><br>
                    <small>来源: ${res.source.toUpperCase()}</small><br>
                    <small>解析模式: ${res.parse_mode}</small><br>
                    <small>案例 ID: ${res.case_id}</small><br>
                    ${res.warnings && res.warnings.length ? `<small style="color:var(--warning)">警告: ${res.warnings.join("; ")}</small><br>` : ""}
                    <small>构件数: ${res.case.bim_elements?.total_elements || "—"}</small>
                `;
                retrieveBtn.disabled = false;
                toast("文件解析成功", "success");
            } catch (e) {
                result.classList.remove("hidden");
                result.style.background = "#fef2f2";
                result.style.borderColor = "#fecaca";
                result.innerHTML = `<strong>✗ 解析失败</strong><br><small>${e.message}</small>`;
                toast("解析失败: " + e.message, "error");
            } finally {
                hideLoading();
            }
        }
    }

    // ===========================================================================
    // 历史档案视图
    // ===========================================================================

    let _archiveSelectedFile = null;

    async function loadOcrStatus() {
        const el = document.getElementById("ocrStatus");
        if (!el) return;
        try {
            const res = await api("/ocr/status");
            const data = res.data || res;
            const ocrOk = data.ocr_available;
            const pdfOk = data.pymupdf_available;
            el.innerHTML = `
                <span class="status-dot ${ocrOk ? "ok" : "error"}"></span>
                OCR 服务: <strong>${ocrOk ? "可用" : "不可用（降级 Mock）"}</strong>
                · PDF 解析: <strong>${pdfOk ? "可用" : "不可用"}</strong>
                · 模型: <code>${data.ocr_model || "Unlimited-OCR"}</code>
            `;
        } catch (e) {
            el.innerHTML = `<span class="status-dot error"></span>状态检查失败: ${e.message}`;
        }
    }

    function setupArchiveUpload() {
        const zone = document.getElementById("archiveUploadZone");
        const input = document.getElementById("archiveFileInput");
        const ingestBtn = document.getElementById("archiveIngestBtn");

        if (!zone || !input || !ingestBtn) return;

        zone.addEventListener("click", () => input.click());
        zone.addEventListener("dragover", e => {
            e.preventDefault();
            zone.classList.add("dragover");
        });
        zone.addEventListener("dragleave", () => zone.classList.remove("dragover"));
        zone.addEventListener("drop", e => {
            e.preventDefault();
            zone.classList.remove("dragover");
            if (e.dataTransfer.files.length) {
                _archiveSelectedFile = e.dataTransfer.files[0];
                _updateArchiveZoneDisplay();
            }
        });
        input.addEventListener("change", () => {
            if (input.files.length) {
                _archiveSelectedFile = input.files[0];
                _updateArchiveZoneDisplay();
            }
        });

        // 示例档案按钮
        document.querySelectorAll("[data-sample]").forEach(btn => {
            btn.addEventListener("click", async () => {
                const sampleType = btn.dataset.sample;
                const fileMap = {
                    residential: "sample_archive_residential.txt",
                    commercial: "sample_archive_commercial.txt",
                    school: "sample_archive_school.txt",
                };
                const filename = fileMap[sampleType];
                if (!filename) return;
                try {
                    // 离线示例档案走 /api/ocr/samples 端点（无需真实 OCR 服务）
                    const res = await fetch(`/api/ocr/samples/${filename}`);
                    if (!res.ok) {
                        toast("示例档案下载失败", "error");
                        return;
                    }
                    const blob = await res.blob();
                    _archiveSelectedFile = new File([blob], filename, { type: "text/plain" });
                    _updateArchiveZoneDisplay();
                    toast(`已加载示例档案: ${filename}`, "success");
                } catch (e) {
                    toast("加载示例失败: " + e.message, "error");
                }
            });
        });

        ingestBtn.addEventListener("click", () => {
            if (!_archiveSelectedFile) {
                toast("请先选择档案文件", "error");
                return;
            }
            archiveIngest(_archiveSelectedFile);
        });
    }

    function _updateArchiveZoneDisplay() {
        const zone = document.getElementById("archiveUploadZone");
        const ingestBtn = document.getElementById("archiveIngestBtn");
        if (!zone || !ingestBtn) return;
        if (_archiveSelectedFile) {
            zone.querySelector(".upload-prompt").innerHTML = `
                <span class="upload-icon">📄</span>
                <p><strong>${_archiveSelectedFile.name}</strong></p>
                <p class="upload-hint">${(_archiveSelectedFile.size / 1024).toFixed(1)} KB · 点击重新选择</p>
            `;
            ingestBtn.disabled = false;
        } else {
            ingestBtn.disabled = true;
        }
    }

    function _resetArchiveSteps() {
        document.querySelectorAll(".archive-step").forEach(s => {
            s.classList.remove("active", "done", "error");
            s.querySelector(".step-status").textContent = "待开始";
        });
    }

    function _updateArchiveStep(step, status, message) {
        const el = document.querySelector(`.archive-step[data-step="${step}"]`);
        if (!el) return;
        el.classList.remove("active", "done", "error");
        if (status === "processing") {
            el.classList.add("active");
            el.querySelector(".step-status").textContent = message || "处理中...";
        } else if (status === "done") {
            el.classList.add("done");
            el.querySelector(".step-status").textContent = message || "完成";
        } else if (status === "error") {
            el.classList.add("error");
            el.querySelector(".step-status").textContent = message || "失败";
        }
    }

    async function archiveIngest(file) {
        _resetArchiveSteps();
        _updateArchiveStep("upload", "processing", "上传中...");
        const resultEl = document.getElementById("archiveResult");
        resultEl.innerHTML = `<p class="empty-state">正在处理 ${file.name}...</p>`;

        const fd = new FormData();
        fd.append("file", file);

        try {
            _updateArchiveStep("upload", "done", "已上传");
            _updateArchiveStep("ocr", "processing", "OCR 识别中...");
            resultEl.innerHTML = `<p class="empty-state">OCR 识别中（Mock 模式即时返回，真实 OCR 可能需要 1-3 分钟）...</p>`;

            const res = await fetch("/api/ocr/ingest", { method: "POST", body: fd });
            if (!res.ok) {
                const err = await res.json().catch(() => ({ detail: res.statusText }));
                throw new Error(err.detail || `HTTP ${res.status}`);
            }
            const json = await res.json();
            const data = json.data || json;
            const caseData = data.case;

            _updateArchiveStep("ocr", "done", caseData.meta?.parse_mode === "mock" ? "Mock 模式" : "真实 OCR");
            _updateArchiveStep("extract", "processing", "抽取属性中...");

            // 短暂延迟让 UI 更新
            await new Promise(r => setTimeout(r, 300));
            _updateArchiveStep("extract", "done", "已抽取");

            _updateArchiveStep("classify", "processing", "分类中...");
            await new Promise(r => setTimeout(r, 300));
            _updateArchiveStep("classify", "done", `分类为 ${caseData.source.toUpperCase()}`);

            _updateArchiveStep("ingest", "processing", "入库中...");
            await new Promise(r => setTimeout(r, 300));
            _updateArchiveStep("ingest", "done", `入库成功（${data.total_cases} 个案例）`);

            renderArchiveResult(caseData, data);
            toast("档案入库成功", "success");

            // 刷新案例库
            loadCases();
        } catch (e) {
            _updateArchiveStep("ocr", "error", e.message);
            resultEl.innerHTML = `<div class="svg-error">入库失败：${e.message}</div>`;
            toast("入库失败: " + e.message, "error");
        }
    }

    function renderArchiveResult(caseData, ingestData) {
        const container = document.getElementById("archiveResult");
        if (!container) return;

        const attr = caseData.attribute_value || {};
        const meta = caseData.meta || {};
        const bim = caseData.bim_elements;
        const cad = caseData.cad_indicators;
        const graphical = meta.graphical_assets || {};

        let html = `<div class="archive-result-card">`;
        html += `<div class="archive-result-header">
            <h3>✓ 入库成功</h3>
            <span class="source-badge ${caseData.source}">${caseData.source.toUpperCase()}</span>
        </div>`;
        html += `<div class="archive-result-meta">
            <div><strong>案例 ID</strong>: <code>${caseData.case_id}</code></div>
            <div><strong>案例名称</strong>: ${caseData.case_name}</div>
            <div><strong>解析模式</strong>: ${meta.parse_mode || "—"}</div>
            <div><strong>页数</strong>: ${meta.page_count || "—"}</div>
            ${meta.archive_id ? `<div><strong>档案编号</strong>: ${meta.archive_id}</div>` : ""}
        </div>`;

        // 经济技术指标
        html += `<div class="detail-card"><h3>抽取的经济技术指标</h3><ul class="detail-list">`;
        html += `<li><span class="label">容积率</span><span class="value">${fmt(attr.plot_ratio)}</span></li>`;
        html += `<li><span class="label">建筑密度</span><span class="value">${pct(attr.building_density)}</span></li>`;
        html += `<li><span class="label">绿地率</span><span class="value">${pct(attr.green_ratio)}</span></li>`;
        html += `<li><span class="label">总建筑面积</span><span class="value">${fmt(attr.total_floor_area_m2, 0)} m²</span></li>`;
        html += `<li><span class="label">建筑高度</span><span class="value">${fmt(attr.height_m, 1)} m</span></li>`;
        html += `<li><span class="label">楼层数</span><span class="value">${attr.storeys || "—"}</span></li>`;
        html += `<li><span class="label">建筑栋数</span><span class="value">${attr.building_count || "—"}</span></li>`;
        html += `</ul></div>`;

        // BIM 构件信息
        if (bim && bim.element_type_counts && Object.keys(bim.element_type_counts).length) {
            html += `<div class="detail-card"><h3>BIM 构件信息</h3><ul class="detail-list">`;
            html += `<li><span class="label">总构件数</span><span class="value">${bim.total_elements}</span></li>`;
            for (const [k, v] of Object.entries(bim.element_type_counts)) {
                html += `<li><span class="label">${k}</span><span class="value">${v} 个</span></li>`;
            }
            html += `</ul></div>`;
        }

        // CAD 图层信息
        if (cad && cad.layers && Object.keys(cad.layers).length) {
            html += `<div class="detail-card"><h3>CAD 图层信息</h3><ul class="detail-list">`;
            for (const [k, v] of Object.entries(cad.layers)) {
                html += `<li><span class="label">${k}</span><span class="value">${v.entity_count} 个实体</span></li>`;
            }
            html += `<li><span class="label">数据完整度</span><span class="value">${pct(cad.data_completeness)}</span></li>`;
            html += `</ul></div>`;
        }

        // 图形资产提示
        html += `<div class="detail-card"><h3>图形关联</h3><p class="svg-hint">${graphical.render_hint || "无图形关联信息"}</p>`;
        if (graphical.can_render) {
            html += `<p style="color:var(--success)">✓ 可在案例详情中查看图形预览</p>`;
        } else {
            html += `<p style="color:var(--text-light)">⚠ ${graphical.preview_type === "none" ? "纯文档档案无可渲染图形" : "需要补充 DXF 文件才能渲染 CAD 图形"}</p>`;
        }
        html += `</div>`;

        // 操作按钮
        html += `<div class="archive-actions" style="margin-top:12px">
            <button class="btn btn-primary" onclick="window.location.href='/casebase'">前往案例库查看</button>
            <button class="btn btn-secondary" onclick="window.__showDetail('${caseData.case_id}')">查看详情</button>
        </div>`;

        html += `</div>`;
        container.innerHTML = html;
    }

    // ===========================================================================
    // 地图视图懒加载 + 行政区筛选
    // ===========================================================================

    async function initMapViewIfNeeded() {
        if (window.__mapInitialized) return;
        window.__mapInitialized = true;
        try {
            const mod = await import('/static/map-view.js');
            window.__mapModule = mod;
            mod.activateMapView('mapContainer');
            setupDistrictFilter();
            setupPlotRatioFilter();
        } catch (e) {
            console.error('地图视图加载失败:', e);
        }
    }

    // 行政区筛选下拉：动态填充选项并绑定到地图视图的 filterByDistrict
    function setupDistrictFilter() {
        const sel = document.getElementById('districtFilter');
        if (!sel || sel.dataset.bound) return;
        sel.dataset.bound = '1';
        sel.addEventListener('change', () => {
            if (window.__mapModule && window.__mapModule.filterByDistrict) {
                window.__mapModule.filterByDistrict(sel.value);
            }
        });
        let tries = 0;
        const fill = () => {
            if (window.__mapModule && window.__mapModule.getDistricts) {
                const ds = window.__mapModule.getDistricts();
                if (ds.length && sel.dataset.filled !== '1') {
                    ds.forEach(d => {
                        const o = document.createElement('option');
                        o.value = d;
                        o.textContent = d;
                        sel.appendChild(o);
                    });
                    sel.dataset.filled = '1';
                    return;
                }
            }
            if (!sel.dataset.filled && tries < 8) {
                tries++;
                setTimeout(fill, 600);
            }
        };
        fill();
    }

    // 容积率图例：可点击切换各区间的显示/隐藏（多选）
    function setupPlotRatioFilter() {
        const legend = document.getElementById('mapLegend');
        if (!legend || legend.dataset.prBound) return;
        legend.dataset.prBound = '1';
        const swatches = Array.from(legend.querySelectorAll('.legend-swatch'));
        const active = new Set(swatches.map(s => s.dataset.range));
        swatches.forEach((sw) => {
            sw.addEventListener('click', () => {
                const key = sw.dataset.range;
                if (active.has(key)) {
                    active.delete(key);
                    sw.classList.remove('legend-active');
                    sw.classList.add('legend-inactive');
                } else {
                    active.add(key);
                    sw.classList.add('legend-active');
                    sw.classList.remove('legend-inactive');
                }
                if (window.__mapModule && window.__mapModule.setPlotRatioFilter) {
                    window.__mapModule.setPlotRatioFilter(Array.from(active));
                }
            });
        });
    }
    // 路由
    // ===========================================================================

    function handleRoute() {
        const path = window.location.pathname.replace(/^\//, "");
        if (path === "" || path === "/") {
            showView("casebase");
        } else if (path.startsWith("casebase")) {
            showView("casebase");
        } else if (path.startsWith("archive")) {
            showView("archive");
            loadOcrStatus();
        } else if (path.startsWith("retrieve")) {
            showView("retrieve");
        } else if (path.startsWith("narrative")) {
            showView("narrative");
            initNarrative();
        } else if (path.startsWith("map")) {
            showView("map");
            initMapViewIfNeeded();
            if (window.__mapModule && window.__mapModule.resizeMap) {
                window.__mapModule.resizeMap();
            }
        } else if (path.startsWith("about")) {
            showView("about");
        } else {
            showView("casebase");
        }
    }

    // ===========================================================================
    // 初始化
    // ===========================================================================

    document.addEventListener("DOMContentLoaded", async () => {
        // 绑定导航
        document.querySelectorAll(".nav a").forEach(a => {
            a.addEventListener("click", e => {
                e.preventDefault();
                const route = a.dataset.route;
                history.pushState({}, "", `/${route}`);
                handleRoute();
            });
        });

        // 绑定 Tabs
        document.querySelectorAll(".tab").forEach(t => {
            t.addEventListener("click", () => {
                document.querySelectorAll(".tab").forEach(x => x.classList.remove("active"));
                document.querySelectorAll(".tab-content").forEach(x => x.classList.remove("active"));
                t.classList.add("active");
                document.getElementById(`tab-${t.dataset.tab}`).classList.add("active");
            });
        });

        // 绑定按钮
        document.getElementById("retrieveByBuiltinBtn").addEventListener("click", retrieveByBuiltin);
        document.getElementById("retrieveByManualBtn").addEventListener("click", retrieveByManual);
        document.getElementById("retrieveByUploadBtn").addEventListener("click", retrieveByUpload);
        document.getElementById("abCompareBtn").addEventListener("click", abCompare);
        document.getElementById("resetConfigBtn").addEventListener("click", () => {
            loadRetrieveConfig();
            toast("已恢复系统建议值", "success");
        });

        // 加载 CBR 检索配置（系统建议项，用户可自行调整）
        loadRetrieveConfig();

        // 关闭模态框
        document.getElementById("modalClose").addEventListener("click", () => {
            document.getElementById("caseDetailModal").classList.add("hidden");
        });
        document.getElementById("caseDetailModal").addEventListener("click", e => {
            if (e.target.id === "caseDetailModal") {
                e.target.classList.add("hidden");
            }
        });

        // 过滤器
        ["filter-bim", "filter-cad", "filter-manual"].forEach(id => {
            document.getElementById(id).addEventListener("change", renderCaseTable);
        });

        // 路由
        window.addEventListener("popstate", handleRoute);

        // 上传
        setupUpload();
        // 历史档案上传
        setupArchiveUpload();

        // 加载初始数据
        await loadHealth();
        await loadCases();
        initOverview3dToggle();
        handleRoute();

    });

})();
