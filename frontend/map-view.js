/**
 * 地图视图 — 使用 Leaflet 将案例轮廓落到广州地图上
 *
 * 依赖:
 *   - Leaflet CSS/JS (CDN, 在 index.html 中加载)
 *   - /api/map/* 后端 API
 *
 * ❄️ 状态：本文件功能已固定（FROZEN），2026-07-25 经调试后稳定。
 *    地图服务相关逻辑（底图、GeoJSON 渲染、popup、筛选、invalidateSize）
 *    请勿再改动；如需调整请先与负责人确认，避免破坏已验证的行为。
 */

// ---------------------------------------------------------------
// 状态与配置
// ---------------------------------------------------------------

const MAP_CONFIG = {
  // 默认中心（广州）
  center: [23.13, 113.26],
  zoom: 12,
  minZoom: 9,
  maxZoom: 18,
  // 颜色按容积率分级
  plotRatioColors: [
    { max: 1.0, color: '#4ade80', fillOpacity: 0.5, label: '≤ 1.0' },
    { max: 2.0, color: '#22d3ee', fillOpacity: 0.5, label: '1.0-2.0' },
    { max: 3.0, color: '#facc15', fillOpacity: 0.5, label: '2.0-3.0' },
    { max: 4.0, color: '#fb923c', fillOpacity: 0.5, label: '3.0-4.0' },
    { max: 999, color: '#f87171', fillOpacity: 0.5, label: '> 4.0' },
  ],
};

let map = null;
let featureLayer = null;
let isMapViewActive = false;

// 筛选状态：行政区 + 容积率区间（按图例索引 0..4；null 表示不过滤）
let activeDistrict = 'all';
let activePlotRatioIdx = null;

// 缓存：案例名称列表（用于搜索过滤）
let allCaseNames = [];

// 缓存：最近一次加载的 GeoJSON（用于行政区筛选下拉）
let lastGeojson = null;

// ---------------------------------------------------------------
// 初始化地图
// ---------------------------------------------------------------

export function initMapView(containerId) {
  const container = document.getElementById(containerId);
  if (!container) {
    console.error('Map container not found:', containerId);
    return;
  }

  // 如果已有地图实例，重置 view
  if (map) {
    map.invalidateSize();
    return;
  }

  map = L.map(containerId, {
    center: MAP_CONFIG.center,
    zoom: MAP_CONFIG.zoom,
    minZoom: MAP_CONFIG.minZoom,
    maxZoom: MAP_CONFIG.maxZoom,
    zoomControl: true,
  });

  // 高德中文底图（GCJ-02，与落点坐标同一坐标系）
  // 注意：Leaflet 子域占位符必须是 {s}，配合 subdomains 选项展开为 wprd01~wprd04
  L.tileLayer(
    'https://wprd0{s}.is.autonavi.com/appmaptile?lang=zh_cn&size=1&scl=1&style=7&x={x}&y={y}&z={z}',
    {
      subdomains: '1234',
      attribution: '© 高德地图 AutoNavi',
      maxZoom: 18,
    }
  ).addTo(map);

  // 副底图：若高德瓦片不可达，回退到 OSM（保证至少有可见底图）
  const fallback = L.tileLayer(
    'https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png',
    {
      attribution: '&copy; OpenStreetMap contributors',
      maxZoom: 19,
      opacity: 0,
    }
  );
  fallback.addTo(map);
  fallback.on('tileerror', () => {});
  // 高德瓦片加载失败则淡入回退底图
  map.on('tileerror', (e) => {
    if (e.tile && e.tile.indexOf('autonavi') !== -1) {
      fallback.setOpacity(1);
    }
  });

  // 添加比例尺
  L.control.scale({ imperial: false, metric: true }).addTo(map);

  // popup 内按钮事件委托：取消 / 查看详情
  // （popup 内容为 innerHTML 注入，无法在生成时绑定事件，需在容器上委托）
  const mapContainerEl = document.getElementById(containerId);
  if (mapContainerEl && !mapContainerEl.dataset.popupDelegated) {
    mapContainerEl.dataset.popupDelegated = '1';
    mapContainerEl.addEventListener('click', (e) => {
      const closeBtn = e.target.closest('.popup-close-btn');
      if (closeBtn) {
        map.closePopup();
        return;
      }
      const link = e.target.closest('.popup-link');
      if (link) {
        e.preventDefault();
        const id = link.dataset.caseId;
        map.closePopup();
        if (typeof window.__showDetail === 'function') {
          window.__showDetail(id);
        }
      }
    });
  }

  // 加载案例数据
  loadMapData();

  // 容器从隐藏切换为可见后，需重新计算尺寸（否则瓦片/标记不显示）
  setTimeout(() => {
    if (map) map.invalidateSize();
  }, 200);
  map.on('load', () => map.invalidateSize());

  // resize 时刷新
  window.addEventListener('resize', () => {
    if (map) map.invalidateSize();
  });

  isMapViewActive = true;
}

// ---------------------------------------------------------------
// 加载案例数据
// ---------------------------------------------------------------

async function loadMapData() {
  try {
    const resp = await fetch('/api/map/cases?limit=200');
    const result = await resp.json();
    if (result.status !== 'ok') {
      showMapError('加载地图数据失败: ' + (result.detail || 'unknown'));
      return;
    }

    const geojson = result.data;
    if (!geojson.features || geojson.features.length === 0) {
      showMapError('暂无案例坐标数据。坐标提取脚本可能仍在运行。');
      return;
    }

    lastGeojson = geojson;

    // 缓存案例名称
    allCaseNames = geojson.features.map(f => ({
      name: f.properties.case_name,
      caseId: f.properties.case_id,
    }));

    // 渲染 GeoJSON
    renderCaseFeatures(geojson);

    // 更新统计信息
    updateMapStats(geojson);

    // 自适应缩放
    if (featureLayer && featureLayer.getLayers().length > 0) {
      const bounds = featureLayer.getBounds();
      if (bounds.isValid()) {
        map.fitBounds(bounds, { padding: [30, 30], maxZoom: 14 });
      }
    }

    console.log(`加载了 ${geojson.features.length} 个案例坐标`);
  } catch (err) {
    console.error('加载地图数据失败:', err);
    showMapError('网络错误，无法加载地图数据');
  }
}

// ---------------------------------------------------------------
// 渲染案例图层
// ---------------------------------------------------------------

function renderCaseFeatures(geojson) {
  if (featureLayer) {
    map.removeLayer(featureLayer);
  }

  featureLayer = L.geoJSON(geojson, {
    pointToLayer: (feature, latlng) => {
      return L.circleMarker(latlng, {
        radius: 8,
        fillColor: getColorByPlotRatio(feature.properties.plot_ratio),
        color: '#333',
        weight: 1,
        fillOpacity: 0.7,
      });
    },
    style: (feature) => {
      const pr = feature.properties.plot_ratio;
      return {
        color: '#1f2937',
        weight: 1.5,
        fillColor: getColorByPlotRatio(pr),
        fillOpacity: 0.4,
      };
    },
    onEachFeature: (feature, layer) => {
      const p = feature.properties;
      const popupContent = buildPopupContent(p);
      layer.bindPopup(popupContent, { maxWidth: 350, className: 'case-popup' });

      // 鼠标悬停高亮
      layer.on('mouseover', () => {
        layer.setStyle({
          weight: 3,
          color: '#000',
          fillOpacity: 0.6,
        });
        layer.bringToFront();
      });
      layer.on('mouseout', () => {
        featureLayer.resetStyle(layer);
      });
    },
  }).addTo(map);

  // 应用已设定的筛选（行政区 / 容积率）
  applyFilters();
}

// ---------------------------------------------------------------
// 辅助函数
// ---------------------------------------------------------------

// 将容积率映射到图例区间索引（与 MAP_CONFIG.plotRatioColors 对齐）
function bucketIndexOfPlotRatio(pr) {
  if (pr === undefined || pr === null) return -1; // 未知，不参与区间筛选
  const levels = MAP_CONFIG.plotRatioColors;
  for (let i = 0; i < levels.length; i++) {
    if (pr <= levels[i].max) return i;
  }
  return levels.length - 1;
}

// 同时考虑行政区与容积率区间的可见性
function applyFilters() {
  if (!featureLayer || !map) return;
  featureLayer.eachLayer((layer) => {
    const p = layer.feature.properties;
    const bIdx = bucketIndexOfPlotRatio(p.plot_ratio);
    const plotOk = activePlotRatioIdx === null || activePlotRatioIdx.includes(bIdx) || bIdx === -1;
    const distOk = !activeDistrict || activeDistrict === 'all' || p['行政区'] === activeDistrict;
    const visible = plotOk && distOk;
    if (visible) {
      if (!map.hasLayer(layer)) layer.addTo(map);
    } else if (map.hasLayer(layer)) {
      map.removeLayer(layer);
    }
  });
}

function getColorByPlotRatio(pr) {
  if (!pr && pr !== 0) return '#9ca3af';
  for (const level of MAP_CONFIG.plotRatioColors) {
    if (pr <= level.max) return level.color;
  }
  return '#f87171';
}

function buildPopupContent(p) {
  const pr = p.plot_ratio !== undefined && p.plot_ratio !== null
    ? (typeof p.plot_ratio === 'number' ? p.plot_ratio.toFixed(2) : p.plot_ratio)
    : '—';
  const area = p.total_floor_area_m2
    ? (typeof p.total_floor_area_m2 === 'number'
      ? p.total_floor_area_m2.toLocaleString()
      : p.total_floor_area_m2)
    : '—';
  const height = p.height_m
    ? (typeof p.height_m === 'number' ? p.height_m.toFixed(1) + 'm' : p.height_m)
    : '—';

  return `
    <div class="popup-content">
      <h4 class="popup-title">${p.case_name || p.approval_id}</h4>
      <p class="popup-id">${p.case_id}</p>
      <table class="popup-table">
        <tr><td>容积率</td><td>${pr}</td></tr>
        <tr><td>总建面</td><td>${area} m²</td></tr>
        <tr><td>高度</td><td>${height}</td></tr>
        <tr><td>建筑栋数</td><td>${p.building_count || '—'}</td></tr>
        <tr><td>行政区</td><td>${p['行政区'] || '—'}</td></tr>
        <tr><td>落点方式</td><td>${p.coord_source === 'district_center' ? '行政区中心（估算）' : 'CAD 真实坐标'}</td></tr>
      </table>
      <div class="popup-actions">
        <button type="button" class="popup-btn popup-link" data-case-id="${p.case_id}">查看详情 →</button>
        <button type="button" class="popup-btn popup-close-btn">取消</button>
      </div>
    </div>
  `;
}

function updateMapStats(geojson) {
  const total = geojson.total_count || geojson.features.length;
  const statEl = document.getElementById('mapStats');
  if (statEl) {
    statEl.innerHTML = `
      <span class="stat-item">🏗️ ${(geojson.total_count || geojson.features.length)} 个案例</span>
      <span class="stat-item">📍 高德中文底图</span>
      <span class="stat-item">🗺️ GCJ-02 坐标系</span>
    `;
  }
}

function showMapError(msg) {
  const el = document.getElementById('mapError');
  if (el) {
    el.textContent = msg;
    el.classList.remove('hidden');
  }
  console.warn(msg);
}

// ---------------------------------------------------------------
// 公共方法
// ---------------------------------------------------------------

export function refreshMapData() {
  if (map) {
    loadMapData();
  }
}

export function resizeMap() {
  if (map) {
    setTimeout(() => map.invalidateSize(), 50);
  }
}

export function zoomToCase(caseId) {
  if (!featureLayer) return;
  let found = false;
  featureLayer.eachLayer((layer) => {
    if (layer.feature && layer.feature.properties.case_id === caseId) {
      map.fitBounds(layer.getBounds(), { padding: [50, 50], maxZoom: 16 });
      layer.openPopup();
      found = true;
    }
  });
  if (!found) {
    console.warn('未找到案例:', caseId);
  }
}

export function filterByDistrict(district) {
  activeDistrict = district || 'all';
  applyFilters();
}

// 设置容积率区间筛选：indices 为图例索引数组（如 [0,2,4]）；null/空表示不过滤
export function setPlotRatioFilter(indices) {
  const nums = (indices || []).map(Number).filter((n) => !Number.isNaN(n));
  activePlotRatioIdx = nums.length ? nums : null;
  applyFilters();
}

export function destroyMap() {
  if (map) {
    map.remove();
    map = null;
    featureLayer = null;
    isMapViewActive = false;
  }
}

// 返回所有案例的行政区列表（去重、排序），供前端筛选下拉使用
export function getDistricts() {
  if (!lastGeojson || !lastGeojson.features) return [];
  const set = new Set();
  lastGeojson.features.forEach(f => {
    const d = f.properties['行政区'];
    if (d && d !== '—') set.add(d);
  });
  return Array.from(set).sort();
}

/**
 * 初始化和清理的入口 — 由 app.js 调用
 */
export function activateMapView(containerId) {
  destroyMap();
  initMapView(containerId);
}

export function deactivateMapView() {
  destroyMap();
}
