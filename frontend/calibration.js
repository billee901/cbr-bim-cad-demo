/**
 * 坐标较准面板 — 老广州独立坐标系 -> 广州2000 -> WGS84 的四参数校准.
 *
 * 依赖后端 /api/calibration/* 与 /api/map/cases。
 * 由 app.js 动态 import 后调用 initCalibration()。
 */

let _cases = [];        // [{approval_id, case_name}]
let _status = null;

function $(id) { return document.getElementById(id); }

async function api(path, opts) {
  const resp = await fetch(path, opts);
  const data = await resp.json().catch(() => ({}));
  if (!resp.ok) throw new Error(data.detail || `请求失败 ${resp.status}`);
  return data;
}

function haversineM(lon1, lat1, lon2, lat2) {
  const R = 6371000;
  const toRad = d => d * Math.PI / 180;
  const dLat = toRad(lat2 - lat1);
  const dLon = toRad(lon2 - lon1);
  const a = Math.sin(dLat / 2) ** 2 +
    Math.cos(toRad(lat1)) * Math.cos(toRad(lat2)) * Math.sin(dLon / 2) ** 2;
  return Math.round(R * 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a)));
}

async function loadCases() {
  try {
    const r = await api('/api/map/cases?limit=500');
    const feats = (r.data && r.data.features) || [];
    _cases = feats.map(f => ({
      approval_id: f.properties.approval_id,
      case_name: f.properties.case_name || f.properties.approval_id,
    }));
    const sel = $('calibCaseSelect');
    sel.innerHTML = '';
    _cases.forEach(c => {
      const o = document.createElement('option');
      o.value = c.approval_id;
      o.textContent = `${c.case_name} (${c.approval_id})`;
      sel.appendChild(o);
    });
  } catch (e) {
    console.warn('加载案例列表失败:', e);
  }
}

async function loadStatus() {
  try {
    _status = await api('/api/calibration/status');
  } catch (e) {
    _status = { calibrated: false, control_points: 0, residuals: [], rmse_m: null };
  }
  renderStatus();
  renderPoints();
}

function renderStatus() {
  const el = $('calibStatus');
  if (!el || !_status) return;
  if (_status.calibrated) {
    const p = _status.params;
    el.className = 'calib-status ok';
    el.innerHTML = `状态：<strong>已较准</strong> · 控制点 ${_status.control_points} 个 · ` +
      `RMSE ${_status.rmse_m != null ? _status.rmse_m + ' m' : '—'} · ` +
      `参数 ΔX=${p.dx?.toFixed(2)} ΔY=${p.dy?.toFixed(2)} 旋转=${(p.rotation * 180 / Math.PI).toFixed(6)}° 尺度=${p.scale?.toFixed(6)}`;
  } else {
    el.className = 'calib-status warn';
    el.innerHTML = `状态：<strong>未较准</strong>（当前按错误换算，案例整体偏移）· 已登记控制点 ${_status.control_points} 个`;
  }
}

async function renderPoints() {
  const el = $('calibPoints');
  if (!el || !_status) return;
  // 控制点列表从 status 里拿不到明细，单独请求
  try {
    const r = await api('/api/calibration/status');
    const cps = r.control_points_detail || [];
    if (!cps.length) {
      el.innerHTML = '<p class="calib-empty">尚未登记控制点。</p>';
      return;
    }
    el.innerHTML = cps.map((c, i) =>
      `<div class="calib-point"><span>${i + 1}. ${c.case_id}</span>` +
      `<span>lon ${c.lon} / lat ${c.lat}</span>` +
      `<button class="calib-del" data-id="${c.case_id}" type="button">删除</button></div>`
    ).join('');
    el.querySelectorAll('.calib-del').forEach(b => {
      b.addEventListener('click', () => removePoint(b.dataset.id));
    });
  } catch (e) {
    el.innerHTML = '<p class="calib-empty">无法读取控制点。</p>';
  }
}

async function addPoint() {
  const aid = $('calibCaseSelect').value;
  const lon = parseFloat($('calibLon').value);
  const lat = parseFloat($('calibLat').value);
  if (!aid || isNaN(lon) || isNaN(lat)) {
    alert('请选择案例并填写真实经纬度');
    return;
  }
  try {
    await api('/api/calibration/control-points', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ case_id: aid, lon, lat }),
    });
    $('calibLon').value = '';
    $('calibLat').value = '';
    await loadStatus();
  } catch (e) {
    alert('添加失败：' + e.message);
  }
}

async function removePoint(aid) {
  try {
    await api('/api/calibration/control-points/' + encodeURIComponent(aid), { method: 'DELETE' });
    await loadStatus();
  } catch (e) {
    alert('删除失败：' + e.message);
  }
}

async function fit() {
  try {
    const r = await api('/api/calibration/fit', { method: 'POST' });
    _status = r;
    renderStatus();
    alert(`拟合完成：控制点 ${r.control_points} 个，RMSE = ${r.rmse_m} m。地图已可刷新。`);
    refreshMap();
  } catch (e) {
    alert('拟合失败：' + e.message + '（至少需要 3 个控制点）');
  }
}

async function preview() {
  const aid = $('calibCaseSelect').value;
  if (!aid) return;
  try {
    const r = await api('/api/calibration/preview/' + encodeURIComponent(aid));
    const el = $('calibPreview');
    el.classList.remove('hidden');
    let html = `<p>案例 <strong>${aid}</strong> · 老广州坐标 (${r.gz_coord[0]}, ${r.gz_coord[1]})</p>`;
    html += `<p>较准前（错误落点）：lon ${r.before_lonlat[0]}, lat ${r.before_lonlat[1]}</p>`;
    if (r.after_lonlat) {
      const shift = haversineM(r.before_lonlat[0], r.before_lonlat[1], r.after_lonlat[0], r.after_lonlat[1]);
      html += `<p>较准后（正确落点）：lon ${r.after_lonlat[0]}, lat ${r.after_lonlat[1]}</p>`;
      html += `<p class="calib-shift">整体修正偏移约 <strong>${shift} m</strong></p>`;
    } else {
      html += `<p class="calib-shift">（尚未较准，较准后此处显示正确落点）</p>`;
    }
    el.innerHTML = html;
  } catch (e) {
    alert('预览失败：' + e.message);
  }
}

async function reset() {
  if (!confirm('确认清空所有控制点与较准参数？')) return;
  try {
    await api('/api/calibration/reset', { method: 'POST' });
    await loadStatus();
    refreshMap();
  } catch (e) {
    alert('重置失败：' + e.message);
  }
}

async function applyParams() {
  const dx = parseFloat($('calibDx').value);
  const dy = parseFloat($('calibDy').value);
  const rot = parseFloat($('calibRot').value);
  const scale = parseFloat($('calibScale').value);
  if ([dx, dy, rot, scale].some(v => isNaN(v))) {
    alert('请完整填写四个参数');
    return;
  }
  try {
    const r = await api('/api/calibration/params', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ dx, dy, rotation_deg: rot, scale }),
    });
    _status = r;
    renderStatus();
    alert('官方参数已应用。');
    refreshMap();
  } catch (e) {
    alert('应用失败：' + e.message);
  }
}

function refreshMap() {
  if (window.__mapModule && window.__mapModule.refreshMapData) {
    window.__mapModule.refreshMapData();
  }
}

function openModal() {
  $('calibrateModal').classList.remove('hidden');
  loadCases();
  loadStatus();
}

function closeModal() {
  $('calibrateModal').classList.add('hidden');
}

export function initCalibration() {
  const openBtn = $('openCalibrateBtn');
  if (!openBtn || openBtn.dataset.bound) return;
  openBtn.dataset.bound = '1';
  openBtn.addEventListener('click', openModal);
  $('calibrateClose').addEventListener('click', closeModal);
  $('calibAddBtn').addEventListener('click', addPoint);
  $('calibFitBtn').addEventListener('click', fit);
  $('calibPreviewBtn').addEventListener('click', preview);
  $('calibResetBtn').addEventListener('click', reset);
  $('calibParamsBtn').addEventListener('click', applyParams);
  // 点击遮罩关闭
  $('calibrateModal').addEventListener('click', (e) => {
    if (e.target === $('calibrateModal')) closeModal();
  });
}
