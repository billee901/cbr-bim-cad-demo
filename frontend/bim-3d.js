// BIM 3D 体量可视化 — 基于 Three.js 程序化生成建筑体量
// 数据源：caseData.bim_elements.element_type_counts + storey_heights
// 零构建，通过 importmap 加载 Three.js ES Module

import * as THREE from '/static/vendor/three.module.js';
import { OrbitControls } from '/static/vendor/OrbitControls.js';

// 全局状态：保存当前 3D 实例以便清理
let _currentScene = null;

/**
 * 渲染 BIM 3D 建筑体量
 * @param {Object} caseData - 案例数据（含 bim_elements）
 * @param {HTMLElement} container - 3D 渲染容器
 */
function renderBimPlan3D(caseData, container) {
    if (!container) return;

    // 清理旧的 3D 场景
    if (_currentScene) {
        _currentScene.dispose();
        _currentScene = null;
    }

    // 清空容器
    while (container.firstChild) {
        container.removeChild(container.firstChild);
    }

    const bim = caseData.bim_elements || {};
    const counts = bim.element_type_counts || {};
    const wallCount = (counts.IfcWall || 0) + (counts.IfcWallStandardCase || 0);
    const columnCount = counts.IfcColumn || 0;
    const doorCount = counts.IfcDoor || 0;
    const windowCount = counts.IfcWindow || 0;
    const slabCount = counts.IfcSlab || 0;
    const storeyHeights = bim.storey_heights || {};
    const storeys = Object.keys(storeyHeights);
    const storeyCount = storeys.length || 1;

    // 计算建筑尺寸（与 SVG 版本类似的估算逻辑，放大到 3D 尺度）
    const bldgW = Math.min(20, Math.max(8, wallCount * 0.08));
    const bldgD = Math.min(15, Math.max(6, Math.sqrt(slabCount || 1) * 0.4));
    const avgFloorHeight = storeys.length > 0
        ? Object.values(storeyHeights).reduce((a, b) => a + parseFloat(b), 0) / storeys.length
        : 3.5;
    const totalHeight = avgFloorHeight * storeyCount;

    // === 场景 ===
    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0xf0f0f3);
    scene.fog = new THREE.Fog(0xf0f0f3, 35, 90);

    // === 相机 ===
    const w = container.clientWidth || 600;
    const h = container.clientHeight || 400;
    const camera = new THREE.PerspectiveCamera(50, w / h, 0.1, 200);
    camera.position.set(bldgW * 1.8, totalHeight * 1.2 + 5, bldgD * 2.5);
    camera.lookAt(0, totalHeight / 2, 0);

    // === 渲染器 ===
    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setSize(w, h);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    container.appendChild(renderer.domElement);

    // === 控制器 ===
    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.08;
    controls.target.set(0, totalHeight / 2, 0);
    controls.minDistance = 8;
    controls.maxDistance = 60;
    controls.maxPolarAngle = Math.PI / 2 - 0.05;

    // === 光照 ===
    const ambient = new THREE.AmbientLight(0xffffff, 0.55);
    scene.add(ambient);

    const dirLight = new THREE.DirectionalLight(0xffffff, 0.85);
    dirLight.position.set(15, 25, 10);
    dirLight.castShadow = true;
    dirLight.shadow.mapSize.width = 1024;
    dirLight.shadow.mapSize.height = 1024;
    dirLight.shadow.camera.left = -25;
    dirLight.shadow.camera.right = 25;
    dirLight.shadow.camera.top = 25;
    dirLight.shadow.camera.bottom = -25;
    dirLight.shadow.camera.near = 0.5;
    dirLight.shadow.camera.far = 80;
    dirLight.shadow.bias = -0.0005;
    scene.add(dirLight);

    // 补光（背面）
    const fillLight = new THREE.DirectionalLight(0xb0c4de, 0.3);
    fillLight.position.set(-10, 15, -10);
    scene.add(fillLight);

    // === 地面 ===
    const groundGeo = new THREE.PlaneGeometry(60, 60);
    const groundMat = new THREE.MeshStandardMaterial({
        color: 0xe5e7eb,
        roughness: 0.9,
        metalness: 0
    });
    const ground = new THREE.Mesh(groundGeo, groundMat);
    ground.rotation.x = -Math.PI / 2;
    ground.receiveShadow = true;
    scene.add(ground);

    // 网格辅助线
    const grid = new THREE.GridHelper(60, 30, 0xb0b0b8, 0xc8c8d0);
    grid.position.y = 0.01;
    scene.add(grid);

    // === 建筑组 ===
    const building = new THREE.Group();

    // 材质定义（颜色与 SVG 版本一致）
    const wallMat = new THREE.MeshStandardMaterial({
        color: 0x9ca3af,
        roughness: 0.8,
        transparent: true,
        opacity: 0.82
    });
    const slabMat = new THREE.MeshStandardMaterial({
        color: 0xd1d5db,
        roughness: 0.9
    });
    const columnMat = new THREE.MeshStandardMaterial({
        color: 0x3b82f6,
        roughness: 0.5,
        metalness: 0.3
    });
    const doorMat = new THREE.MeshStandardMaterial({
        color: 0x10b981,
        roughness: 0.6
    });
    const windowMat = new THREE.MeshStandardMaterial({
        color: 0x60a5fa,
        roughness: 0.2,
        metalness: 0.4,
        transparent: true,
        opacity: 0.65,
        emissive: 0x3b82f6,
        emissiveIntensity: 0.12
    });

    // 楼板（每层一个）
    for (let i = 0; i < storeyCount; i++) {
        const floorHeight = storeys.length > 0
            ? (parseFloat(storeyHeights[storeys[i]]) || avgFloorHeight)
            : avgFloorHeight;
        const y = i * floorHeight;

        const slabGeo = new THREE.BoxGeometry(bldgW, 0.15, bldgD);
        const slab = new THREE.Mesh(slabGeo, slabMat);
        slab.position.y = y;
        slab.castShadow = true;
        slab.receiveShadow = true;
        building.add(slab);
    }

    // 外墙（四面，每层）
    const wallThickness = 0.15;
    for (let i = 0; i < storeyCount; i++) {
        const floorHeight = storeys.length > 0
            ? (parseFloat(storeyHeights[storeys[i]]) || avgFloorHeight)
            : avgFloorHeight;
        const y = i * floorHeight + floorHeight / 2;
        const wallH = floorHeight - 0.15;

        // 前后墙
        const wallFrontGeo = new THREE.BoxGeometry(bldgW, wallH, wallThickness);
        const wallFront = new THREE.Mesh(wallFrontGeo, wallMat);
        wallFront.position.set(0, y, bldgD / 2);
        wallFront.castShadow = true;
        wallFront.receiveShadow = true;
        building.add(wallFront);

        const wallBack = new THREE.Mesh(wallFrontGeo, wallMat);
        wallBack.position.set(0, y, -bldgD / 2);
        wallBack.castShadow = true;
        wallBack.receiveShadow = true;
        building.add(wallBack);

        // 左右墙
        const wallSideGeo = new THREE.BoxGeometry(wallThickness, wallH, bldgD);
        const wallLeft = new THREE.Mesh(wallSideGeo, wallMat);
        wallLeft.position.set(-bldgW / 2, y, 0);
        wallLeft.castShadow = true;
        wallLeft.receiveShadow = true;
        building.add(wallLeft);

        const wallRight = new THREE.Mesh(wallSideGeo, wallMat);
        wallRight.position.set(bldgW / 2, y, 0);
        wallRight.castShadow = true;
        wallRight.receiveShadow = true;
        building.add(wallRight);
    }

    // 柱子阵列（边缘分布）
    const colsPerSide = Math.min(4, Math.max(2, Math.ceil(Math.sqrt(columnCount / storeyCount || 1))));
    const colRadius = 0.2;
    const colHeight = avgFloorHeight * 0.85;
    for (let i = 0; i < storeyCount; i++) {
        const floorHeight = storeys.length > 0
            ? (parseFloat(storeyHeights[storeys[i]]) || avgFloorHeight)
            : avgFloorHeight;
        const y = i * floorHeight + floorHeight / 2;

        for (let cx = 0; cx < colsPerSide; cx++) {
            for (let cz = 0; cz < colsPerSide; cz++) {
                const xPos = colsPerSide > 1
                    ? -bldgW / 2 + (bldgW / (colsPerSide - 1)) * cx
                    : 0;
                const zPos = colsPerSide > 1
                    ? -bldgD / 2 + (bldgD / (colsPerSide - 1)) * cz
                    : 0;

                // 只在边缘放柱子
                if (cx === 0 || cx === colsPerSide - 1 || cz === 0 || cz === colsPerSide - 1) {
                    const colGeo = new THREE.CylinderGeometry(colRadius, colRadius, colHeight, 12);
                    const col = new THREE.Mesh(colGeo, columnMat);
                    col.position.set(xPos, y, zPos);
                    col.castShadow = true;
                    building.add(col);
                }
            }
        }
    }

    // 窗户（每层均匀分布，前后两面）
    const windowsPerSide = Math.min(4, Math.max(1, Math.floor(windowCount / storeyCount / 5)));
    for (let i = 0; i < storeyCount; i++) {
        const floorHeight = storeys.length > 0
            ? (parseFloat(storeyHeights[storeys[i]]) || avgFloorHeight)
            : avgFloorHeight;
        const y = i * floorHeight + floorHeight / 2;

        for (let w = 0; w < windowsPerSide; w++) {
            const wOffset = -bldgW / 2 + (bldgW / (windowsPerSide + 1)) * (w + 1);
            const winGeo = new THREE.BoxGeometry(0.8, 0.9, 0.08);

            // 前面窗户
            const winFront = new THREE.Mesh(winGeo, windowMat);
            winFront.position.set(wOffset, y, bldgD / 2 + 0.02);
            building.add(winFront);

            // 后面窗户
            const winBack = new THREE.Mesh(winGeo, windowMat);
            winBack.position.set(wOffset, y, -bldgD / 2 - 0.02);
            building.add(winBack);
        }
    }

    // 门（底层入口）
    const doorGeo = new THREE.BoxGeometry(1.2, 2.0, 0.08);
    const door = new THREE.Mesh(doorGeo, doorMat);
    door.position.set(0, 1.0, bldgD / 2 + 0.02);
    door.castShadow = true;
    building.add(door);

    scene.add(building);

    // === 动画循环 ===
    let animationId = null;
    function animate() {
        animationId = requestAnimationFrame(animate);
        controls.update();
        renderer.render(scene, camera);
    }
    animate();

    // === 响应式 ===
    function onResize() {
        if (!container.clientWidth || !container.clientHeight) return;
        camera.aspect = container.clientWidth / container.clientHeight;
        camera.updateProjectionMatrix();
        renderer.setSize(container.clientWidth, container.clientHeight);
    }

    const resizeObserver = new ResizeObserver(onResize);
    resizeObserver.observe(container);

    // === 保存场景实例以便清理 ===
    _currentScene = {
        dispose() {
            if (animationId) cancelAnimationFrame(animationId);
            resizeObserver.disconnect();
            controls.dispose();
            renderer.dispose();
            // 清理几何体和材质
            scene.traverse((obj) => {
                if (obj.geometry) obj.geometry.dispose();
                if (obj.material) {
                    if (Array.isArray(obj.material)) {
                        obj.material.forEach(m => m.dispose());
                    } else {
                        obj.material.dispose();
                    }
                }
            });
            if (renderer.domElement.parentNode) {
                renderer.domElement.parentNode.removeChild(renderer.domElement);
            }
        }
    };
}

// 挂载到全局
window.renderBimPlan3D = renderBimPlan3D;

// ===========================================================================
// 案例库 3D 总览 — 所有案例建筑并排排列，数字城市风格鸟瞰
// 数据源：案例 brief 数组（含 attribute_value.storeys / height_m / total_floor_area_m2）
// ===========================================================================

/**
 * 渲染案例库 3D 总览
 * @param {Array} cases - 案例数组（brief 级别）
 * @param {HTMLElement} container - 3D 渲染容器
 */
function renderCaseOverview3D(cases, container) {
    if (!container) return;

    // 清理旧场景
    if (_currentScene) {
        _currentScene.dispose();
        _currentScene = null;
    }
    while (container.firstChild) container.removeChild(container.firstChild);

    const validCases = (cases || []).filter(c => {
        const a = c.attribute_value || {};
        return a.storeys && a.storeys > 0;
    });
    if (validCases.length === 0) {
        container.innerHTML = '<p style="color:#6b7280;padding:24px;text-align:center">无可用案例数据</p>';
        return;
    }

    // === 场景 ===
    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0xf0f0f3);
    scene.fog = new THREE.Fog(0xf0f0f3, 60, 160);

    // === 相机 ===
    const w = container.clientWidth || 800;
    const h = container.clientHeight || 400;
    const camera = new THREE.PerspectiveCamera(45, w / h, 0.1, 300);
    const totalWidth = validCases.length * 14; // 估算总宽度
    camera.position.set(totalWidth * 0.3, 35, totalWidth * 0.6);
    camera.lookAt(0, 8, 0);

    // === 渲染器 ===
    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setSize(w, h);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    container.appendChild(renderer.domElement);

    // === 控制器 ===
    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.08;
    controls.target.set(0, 5, 0);
    controls.minDistance = 15;
    controls.maxDistance = 120;
    controls.maxPolarAngle = Math.PI / 2 - 0.05;

    // === 光照 ===
    scene.add(new THREE.AmbientLight(0xffffff, 0.55));

    const dirLight = new THREE.DirectionalLight(0xffffff, 0.85);
    dirLight.position.set(30, 50, 20);
    dirLight.castShadow = true;
    dirLight.shadow.mapSize.width = 2048;
    dirLight.shadow.mapSize.height = 2048;
    dirLight.shadow.camera.left = -totalWidth;
    dirLight.shadow.camera.right = totalWidth;
    dirLight.shadow.camera.top = 40;
    dirLight.shadow.camera.bottom = -10;
    dirLight.shadow.camera.near = 0.5;
    dirLight.shadow.camera.far = 120;
    dirLight.shadow.bias = -0.0005;
    scene.add(dirLight);

    const fillLight = new THREE.DirectionalLight(0xb0c4de, 0.3);
    fillLight.position.set(-20, 25, -15);
    scene.add(fillLight);

    // === 地面 ===
    const groundGeo = new THREE.PlaneGeometry(totalWidth * 2 + 20, 80);
    const groundMat = new THREE.MeshStandardMaterial({
        color: 0xe5e7eb,
        roughness: 0.9,
        metalness: 0
    });
    const ground = new THREE.Mesh(groundGeo, groundMat);
    ground.rotation.x = -Math.PI / 2;
    ground.receiveShadow = true;
    scene.add(ground);

    const grid = new THREE.GridHelper(totalWidth * 2 + 20, 40, 0xb0b0b8, 0xc8c8d0);
    grid.position.y = 0.01;
    scene.add(grid);

    // === 按来源区分材质 ===
    const sourceMats = {
        bim: new THREE.MeshStandardMaterial({ color: 0x8b5cf6, roughness: 0.6, metalness: 0.2, transparent: true, opacity: 0.88 }),
        cad: new THREE.MeshStandardMaterial({ color: 0xf97316, roughness: 0.6, metalness: 0.2, transparent: true, opacity: 0.88 }),
        manual: new THREE.MeshStandardMaterial({ color: 0x6b7280, roughness: 0.7, metalness: 0.1, transparent: true, opacity: 0.85 })
    };
    const slabMat = new THREE.MeshStandardMaterial({ color: 0xd1d5db, roughness: 0.9 });

    // === 建筑生成 ===
    const spacing = 14;
    const startX = -((validCases.length - 1) * spacing) / 2;

    validCases.forEach((c, idx) => {
        const attr = c.attribute_value || {};
        const storeys = attr.storeys || 10;
        const heightM = attr.height_m || storeys * 3.5;
        const areaM2 = attr.total_floor_area_m2 || 5000;
        const bldgCount = attr.building_count || 1;

        // 按面积估算建筑宽深（缩放到 3D 尺度）
        const footprint = Math.sqrt(areaM2 / bldgCount) * 0.04;
        const bldgW = Math.min(6, Math.max(2, footprint));
        const bldgD = Math.min(5, Math.max(2, footprint * 0.8));
        const floorHeight = heightM / storeys;
        const totalH = Math.min(heightM * 0.15, 25); // 缩放高度到 3D 尺度

        const xPos = startX + idx * spacing;
        const mat = sourceMats[c.source] || sourceMats.manual;

        const group = new THREE.Group();

        // 基座楼板
        const baseGeo = new THREE.BoxGeometry(bldgW + 0.3, 0.2, bldgD + 0.3);
        const base = new THREE.Mesh(baseGeo, slabMat);
        base.position.y = 0.1;
        base.castShadow = true;
        base.receiveShadow = true;
        group.add(base);

        // 主体（按楼层数分层）
        const floorsPerBlock = storeys;
        const blockH = totalH;
        const bodyGeo = new THREE.BoxGeometry(bldgW, blockH, bldgD);
        const body = new THREE.Mesh(bodyGeo, mat);
        body.position.y = blockH / 2 + 0.2;
        body.castShadow = true;
        body.receiveShadow = true;
        group.add(body);

        // 楼层分割线（每 5 层一条）
        const lineMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.8 });
        const lineCount = Math.floor(storeys / 5);
        for (let li = 1; li <= lineCount; li++) {
            const lineY = (li * 5 / storeys) * blockH + 0.2;
            const lineGeo = new THREE.BoxGeometry(bldgW + 0.02, 0.06, bldgD + 0.02);
            const line = new THREE.Mesh(lineGeo, lineMat);
            line.position.y = lineY;
            group.add(line);
        }

        // 顶部
        const topGeo = new THREE.BoxGeometry(bldgW + 0.1, 0.15, bldgD + 0.1);
        const top = new THREE.Mesh(topGeo, slabMat);
        top.position.y = blockH + 0.275;
        top.castShadow = true;
        group.add(top);

        group.position.x = xPos;
        scene.add(group);

        // 文字标签（使用 Canvas 纹理贴在 Sprite 上）
        const label = makeTextSprite(c.case_name || c.case_id, c.source);
        label.position.set(xPos, blockH + 2.5, 0);
        label.scale.set(8, 1.6, 1);
        scene.add(label);

        // 来源颜色指示标（地面小方块）
        const indicatorGeo = new THREE.BoxGeometry(1.5, 0.08, 0.3);
        const indicatorMat = new THREE.MeshStandardMaterial({
            color: c.source === 'bim' ? 0x8b5cf6 : c.source === 'cad' ? 0xf97316 : 0x6b7280,
            emissive: c.source === 'bim' ? 0x8b5cf6 : c.source === 'cad' ? 0xf97316 : 0x6b7280,
            emissiveIntensity: 0.3
        });
        const indicator = new THREE.Mesh(indicatorGeo, indicatorMat);
        indicator.position.set(xPos, 0.05, bldgD / 2 + 1);
        scene.add(indicator);
    });

    // === 动画循环 ===
    let animationId = null;
    function animate() {
        animationId = requestAnimationFrame(animate);
        controls.update();
        renderer.render(scene, camera);
    }
    animate();

    // === 响应式 ===
    function onResize() {
        if (!container.clientWidth || !container.clientHeight) return;
        camera.aspect = container.clientWidth / container.clientHeight;
        camera.updateProjectionMatrix();
        renderer.setSize(container.clientWidth, container.clientHeight);
    }
    const resizeObserver = new ResizeObserver(onResize);
    resizeObserver.observe(container);

    _currentScene = {
        dispose() {
            if (animationId) cancelAnimationFrame(animationId);
            resizeObserver.disconnect();
            controls.dispose();
            renderer.dispose();
            scene.traverse((obj) => {
                if (obj.geometry) obj.geometry.dispose();
                if (obj.material) {
                    if (Array.isArray(obj.material)) {
                        obj.material.forEach(m => m.dispose());
                    } else {
                        obj.material.dispose();
                    }
                }
                // 清理 Sprite 纹理
                if (obj.isSprite && obj.material.map) {
                    obj.material.map.dispose();
                }
            });
            if (renderer.domElement.parentNode) {
                renderer.domElement.parentNode.removeChild(renderer.domElement);
            }
        }
    };
}

// 创建文字标签 Sprite
function makeTextSprite(text, source) {
    const canvas = document.createElement('canvas');
    canvas.width = 512;
    canvas.height = 96;
    const ctx = canvas.getContext('2d');
    ctx.fillStyle = 'rgba(255, 255, 255, 0.92)';
    ctx.fillRect(0, 0, 512, 96);
    ctx.strokeStyle = source === 'bim' ? '#8b5cf6' : source === 'cad' ? '#f97316' : '#6b7280';
    ctx.lineWidth = 4;
    ctx.strokeRect(2, 2, 508, 92);
    ctx.fillStyle = '#1f2937';
    ctx.font = 'bold 32px -apple-system, "PingFang SC", "Microsoft YaHei", sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    // 截断长文本
    const maxLen = 14;
    const displayText = text.length > maxLen ? text.substring(0, maxLen) + '…' : text;
    ctx.fillText(displayText, 256, 48);

    const texture = new THREE.CanvasTexture(canvas);
    texture.minFilter = THREE.LinearFilter;
    const material = new THREE.SpriteMaterial({ map: texture, depthTest: false });
    const sprite = new THREE.Sprite(material);
    return sprite;
}

window.renderCaseOverview3D = renderCaseOverview3D;

// ===========================================================================
// GLTF 模型加载 — 支持加载外部 .glb/.gltf 建筑模型
// ===========================================================================

import { GLTFLoader } from '/static/vendor/GLTFLoader.js';

/**
 * 加载并渲染 GLTF/GLB 模型
 * @param {string} url - GLTF/GLB 文件 URL
 * @param {HTMLElement} container - 渲染容器
 * @param {Object} options - 选项 { autoCenter, autoScale, onLoad, onError }
 */
function loadGLTFModel(url, container, options = {}) {
    if (!container) return;

    // 清理旧场景
    if (_currentScene) {
        _currentScene.dispose();
        _currentScene = null;
    }
    while (container.firstChild) container.removeChild(container.firstChild);

    // 显示加载中
    const loadingEl = document.createElement('div');
    loadingEl.style.cssText = 'position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);color:#6b7280;font-size:14px;';
    loadingEl.textContent = 'GLTF 模型加载中...';
    container.style.position = 'relative';
    container.appendChild(loadingEl);

    const { autoCenter = true, autoScale = true, onLoad, onError } = options;

    // === 场景 ===
    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0xf0f0f3);
    scene.fog = new THREE.Fog(0xf0f0f3, 30, 80);

    const w = container.clientWidth || 600;
    const h = container.clientHeight || 400;
    const camera = new THREE.PerspectiveCamera(45, w / h, 0.1, 200);
    camera.position.set(8, 6, 12);
    camera.lookAt(0, 2, 0);

    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setSize(w, h);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    container.appendChild(renderer.domElement);

    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.08;
    controls.target.set(0, 2, 0);
    controls.minDistance = 3;
    controls.maxDistance = 50;

    // 光照
    scene.add(new THREE.AmbientLight(0xffffff, 0.6));
    const dirLight = new THREE.DirectionalLight(0xffffff, 0.9);
    dirLight.position.set(15, 25, 10);
    dirLight.castShadow = true;
    dirLight.shadow.mapSize.width = 2048;
    dirLight.shadow.mapSize.height = 2048;
    dirLight.shadow.camera.left = -15;
    dirLight.shadow.camera.right = 15;
    dirLight.shadow.camera.top = 15;
    dirLight.shadow.camera.bottom = -15;
    dirLight.shadow.bias = -0.0005;
    scene.add(dirLight);
    const fillLight = new THREE.DirectionalLight(0xb0c4de, 0.3);
    fillLight.position.set(-10, 15, -10);
    scene.add(fillLight);

    // 地面
    const ground = new THREE.Mesh(
        new THREE.PlaneGeometry(40, 40),
        new THREE.MeshStandardMaterial({ color: 0xe5e7eb, roughness: 0.9 })
    );
    ground.rotation.x = -Math.PI / 2;
    ground.receiveShadow = true;
    scene.add(ground);
    const grid = new THREE.GridHelper(40, 20, 0xb0b0b8, 0xc8c8d0);
    grid.position.y = 0.01;
    scene.add(grid);

    // === GLTF 加载 ===
    const loader = new GLTFLoader();
    let model = null;
    let animationId = null;
    let mixer = null;

    loader.load(
        url,
        (gltf) => {
            model = gltf.scene;

            // 自动居中
            if (autoCenter) {
                const box = new THREE.Box3().setFromObject(model);
                const center = box.getCenter(new THREE.Vector3());
                const size = box.getSize(new THREE.Vector3());
                model.position.x -= center.x;
                model.position.z -= center.z;
                // 让模型底部贴地
                model.position.y -= box.min.y;
            }

            // 自动缩放到合适大小
            if (autoScale) {
                const box = new THREE.Box3().setFromObject(model);
                const size = box.getSize(new THREE.Vector3());
                const maxDim = Math.max(size.x, size.y, size.z);
                if (maxDim > 0) {
                    const scale = 10 / maxDim;
                    model.scale.setScalar(scale);
                }
            }

            // 启用阴影
            model.traverse((node) => {
                if (node.isMesh) {
                    node.castShadow = true;
                    node.receiveShadow = true;
                }
            });

            scene.add(model);

            // 动画
            if (gltf.animations && gltf.animations.length > 0) {
                mixer = new THREE.AnimationMixer(model);
                mixer.clipAction(gltf.animations[0]).play();
            }

            // 调整相机到合适位置
            const box = new THREE.Box3().setFromObject(model);
            const size = box.getSize(new THREE.Vector3());
            const center = box.getCenter(new THREE.Vector3());
            const maxDim = Math.max(size.x, size.y, size.z);
            const fitDistance = maxDim * 2.5;
            camera.position.set(fitDistance * 0.8, maxDim * 1.2, fitDistance);
            controls.target.copy(center);
            controls.update();

            // 移除加载提示
            if (loadingEl.parentNode) loadingEl.remove();

            if (onLoad) onLoad(gltf);
        },
        (progress) => {
            if (progress.lengthComputable) {
                const pct = Math.round((progress.loaded / progress.total) * 100);
                loadingEl.textContent = `GLTF 模型加载中... ${pct}%`;
            }
        },
        (error) => {
            console.error('GLTF 加载失败:', error);
            loadingEl.textContent = 'GLTF 模型加载失败';
            loadingEl.style.color = '#ef4444';
            if (onError) onError(error);
        }
    );

    // === 动画循环 ===
    const clock = new THREE.Clock();
    function animate() {
        animationId = requestAnimationFrame(animate);
        const delta = clock.getDelta();
        if (mixer) mixer.update(delta);
        controls.update();
        renderer.render(scene, camera);
    }
    animate();

    // === 响应式 ===
    function onResize() {
        if (!container.clientWidth || !container.clientHeight) return;
        camera.aspect = container.clientWidth / container.clientHeight;
        camera.updateProjectionMatrix();
        renderer.setSize(container.clientWidth, container.clientHeight);
    }
    const resizeObserver = new ResizeObserver(onResize);
    resizeObserver.observe(container);

    _currentScene = {
        dispose() {
            if (animationId) cancelAnimationFrame(animationId);
            resizeObserver.disconnect();
            controls.dispose();
            renderer.dispose();
            if (mixer) mixer.uncacheRoot(model);
            scene.traverse((obj) => {
                if (obj.geometry) obj.geometry.dispose();
                if (obj.material) {
                    if (Array.isArray(obj.material)) {
                        obj.material.forEach(m => m.dispose());
                    } else {
                        obj.material.dispose();
                    }
                }
            });
            if (renderer.domElement.parentNode) {
                renderer.domElement.parentNode.removeChild(renderer.domElement);
            }
        }
    };
}

window.loadGLTFModel = loadGLTFModel;

// ===========================================================================
// 滚动叙事 — 固定 3D 背景画布 + 滚动驱动相机飞行
// 参考 dragonir/3d 的 scroll-driven camera 模式
// ===========================================================================

/**
 * 渲染滚动叙事 3D 场景
 * @param {Array} cases - 案例数组
 * @param {HTMLElement} container - 固定定位的 canvas 容器
 */
function renderScrollNarrative(cases, container) {
    if (!container) return;
    if (_currentScene) { _currentScene.dispose(); _currentScene = null; }
    while (container.firstChild) container.removeChild(container.firstChild);

    const validCases = (cases || []).filter(c => {
        const a = c.attribute_value || {};
        return a.storeys && a.storeys > 0;
    });
    if (validCases.length === 0) {
        container.innerHTML = '<p style="color:#6b7280;padding:24px;text-align:center">无可用案例数据</p>';
        return;
    }

    // === 场景（深色背景，更有氛围感）===
    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x1a1a2e);
    scene.fog = new THREE.FogExp2(0x1a1a2e, 0.012);

    const w = window.innerWidth;
    const h = window.innerHeight;
    const camera = new THREE.PerspectiveCamera(50, w / h, 0.1, 300);
    camera.position.set(0, 20, 50);

    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setSize(w, h);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    renderer.toneMappingExposure = 1.2;
    container.appendChild(renderer.domElement);

    // === 光照 ===
    scene.add(new THREE.AmbientLight(0x4466aa, 0.4));
    const dirLight = new THREE.DirectionalLight(0xffeedd, 1.0);
    dirLight.position.set(20, 40, 15);
    dirLight.castShadow = true;
    dirLight.shadow.mapSize.width = 2048;
    dirLight.shadow.mapSize.height = 2048;
    dirLight.shadow.camera.left = -80;
    dirLight.shadow.camera.right = 80;
    dirLight.shadow.camera.top = 40;
    dirLight.shadow.camera.bottom = -10;
    dirLight.shadow.bias = -0.0005;
    scene.add(dirLight);
    const rimLight = new THREE.DirectionalLight(0x6688cc, 0.5);
    rimLight.position.set(-20, 30, -20);
    scene.add(rimLight);

    // === 地面 ===
    const groundGeo = new THREE.PlaneGeometry(300, 60);
    const groundMat = new THREE.MeshStandardMaterial({
        color: 0x16213e,
        roughness: 0.85
    });
    const ground = new THREE.Mesh(groundGeo, groundMat);
    ground.rotation.x = -Math.PI / 2;
    ground.receiveShadow = true;
    scene.add(ground);

    // 网格
    const grid = new THREE.GridHelper(300, 60, 0x2a2a4a, 0x2a2a4a);
    grid.position.y = 0.02;
    scene.add(grid);

    // === 材质（深色主题）===
    const sourceMats = {
        bim: new THREE.MeshStandardMaterial({ color: 0x8b5cf6, roughness: 0.5, metalness: 0.3, transparent: true, opacity: 0.9 }),
        cad: new THREE.MeshStandardMaterial({ color: 0xf97316, roughness: 0.5, metalness: 0.3, transparent: true, opacity: 0.9 }),
        manual: new THREE.MeshStandardMaterial({ color: 0x6b7280, roughness: 0.6, metalness: 0.2, transparent: true, opacity: 0.85 })
    };
    const edgeMat = new THREE.MeshStandardMaterial({ color: 0xd1d5db, roughness: 0.7, emissive: 0xd1d5db, emissiveIntensity: 0.08 });

    // === 建筑生成 ===
    const spacing = 28;
    const startX = -((validCases.length - 1) * spacing) / 2;
    const buildingPositions = []; // 存储每栋建筑的 X 位置和高度

    validCases.forEach((c, idx) => {
        const attr = c.attribute_value || {};
        const storeys = attr.storeys || 10;
        const heightM = attr.height_m || storeys * 3.5;
        const areaM2 = attr.total_floor_area_m2 || 5000;
        const bldgCount = attr.building_count || 1;

        const footprint = Math.sqrt(areaM2 / bldgCount) * 0.05;
        const bldgW = Math.min(8, Math.max(3, footprint));
        const bldgD = Math.min(6, Math.max(3, footprint * 0.7));
        const totalH = Math.min(heightM * 0.18, 30);

        const xPos = startX + idx * spacing;
        const mat = sourceMats[c.source] || sourceMats.manual;

        const group = new THREE.Group();

        // 底座
        const baseGeo = new THREE.BoxGeometry(bldgW + 0.5, 0.3, bldgD + 0.5);
        const base = new THREE.Mesh(baseGeo, edgeMat);
        base.position.y = 0.15;
        base.castShadow = true;
        base.receiveShadow = true;
        group.add(base);

        // 主体
        const bodyGeo = new THREE.BoxGeometry(bldgW, totalH, bldgD);
        const body = new THREE.Mesh(bodyGeo, mat);
        body.position.y = totalH / 2 + 0.3;
        body.castShadow = true;
        body.receiveShadow = true;
        group.add(body);

        // 楼层线
        const lineCount = Math.floor(storeys / 5);
        for (let li = 1; li <= lineCount; li++) {
            const lineY = (li * 5 / storeys) * totalH + 0.3;
            const lineGeo = new THREE.BoxGeometry(bldgW + 0.04, 0.08, bldgD + 0.04);
            const line = new THREE.Mesh(lineGeo, edgeMat);
            line.position.y = lineY;
            group.add(line);
        }

        // 顶部发光边
        const topGeo = new THREE.BoxGeometry(bldgW + 0.2, 0.2, bldgD + 0.2);
        const topMat = new THREE.MeshStandardMaterial({
            color: c.source === 'bim' ? 0x8b5cf6 : c.source === 'cad' ? 0xf97316 : 0x6b7280,
            emissive: c.source === 'bim' ? 0x8b5cf6 : c.source === 'cad' ? 0xf97316 : 0x6b7280,
            emissiveIntensity: 0.6
        });
        const top = new THREE.Mesh(topGeo, topMat);
        top.position.y = totalH + 0.4;
        group.add(top);

        group.position.x = xPos;
        scene.add(group);

        buildingPositions.push({
            x: xPos,
            h: totalH,
            center: new THREE.Vector3(xPos, totalH / 2 + 0.3, 0)
        });
    });

    // === 粒子点缀 ===
    const particleCount = 200;
    const particleGeo = new THREE.BufferGeometry();
    const positions = new Float32Array(particleCount * 3);
    for (let i = 0; i < particleCount; i++) {
        positions[i * 3] = (Math.random() - 0.5) * 200;
        positions[i * 3 + 1] = Math.random() * 30;
        positions[i * 3 + 2] = (Math.random() - 0.5) * 30;
    }
    particleGeo.setAttribute('position', new THREE.BufferAttribute(positions, 3));
    const particleMat = new THREE.PointsMaterial({ color: 0x6688cc, size: 0.15, transparent: true, opacity: 0.6 });
    const particles = new THREE.Points(particleGeo, particleMat);
    scene.add(particles);

    // === 相机动画 ===
    // 相机位置序列：开头远览 → 逐栋特写 → 结尾总览
    const cameraSequence = [];
    // 开头：鸟瞰全景
    cameraSequence.push({
        pos: new THREE.Vector3(0, 35, 60),
        target: new THREE.Vector3(0, 10, 0)
    });
    // 每栋建筑特写
    buildingPositions.forEach(bp => {
        cameraSequence.push({
            pos: new THREE.Vector3(bp.x + 12, bp.h * 0.7 + 5, 15),
            target: bp.center.clone()
        });
    });
    // 结尾：再次鸟瞰
    cameraSequence.push({
        pos: new THREE.Vector3(0, 40, 70),
        target: new THREE.Vector3(0, 8, 0)
    });

    // 根据滚动进度插值相机
    let currentCamPos = cameraSequence[0].pos.clone();
    let currentCamTarget = cameraSequence[0].target.clone();

    function updateCameraFromScroll(progress) {
        const totalSegments = cameraSequence.length - 1;
        const scaledProgress = Math.max(0, Math.min(1, progress * totalSegments));
        const segIndex = Math.min(Math.floor(scaledProgress), totalSegments - 1);
        const segProgress = scaledProgress - segIndex;

        const from = cameraSequence[segIndex];
        const to = cameraSequence[Math.min(segIndex + 1, cameraSequence.length - 1)];

        currentCamPos.lerpVectors(from.pos, to.pos, segProgress);
        currentCamTarget.lerpVectors(from.target, to.target, segProgress);
    }

    // === 动画循环 ===
    let animationId = null;
    function animate() {
        animationId = requestAnimationFrame(animate);
        camera.position.lerp(currentCamPos, 0.05);
        camera.lookAt(currentCamTarget);
        particles.rotation.y += 0.0003;
        renderer.render(scene, camera);
    }
    animate();

    // === 响应式 ===
    function onResize() {
        const w = window.innerWidth;
        const h = window.innerHeight;
        camera.aspect = w / h;
        camera.updateProjectionMatrix();
        renderer.setSize(w, h);
    }
    window.addEventListener('resize', onResize);

    // 暴露滚动更新函数
    _narrativeUpdateFn = updateCameraFromScroll;

    _currentScene = {
        dispose() {
            if (animationId) cancelAnimationFrame(animationId);
            window.removeEventListener('resize', onResize);
            renderer.dispose();
            scene.traverse((obj) => {
                if (obj.geometry) obj.geometry.dispose();
                if (obj.material) {
                    if (Array.isArray(obj.material)) {
                        obj.material.forEach(m => m.dispose());
                    } else {
                        obj.material.dispose();
                    }
                }
            });
            if (renderer.domElement.parentNode) {
                renderer.domElement.parentNode.removeChild(renderer.domElement);
            }
            _narrativeUpdateFn = null;
        }
    };
}

// 全局引用，供 app.js 调用
let _narrativeUpdateFn = null;

window.renderScrollNarrative = renderScrollNarrative;
window.__getNarrativeUpdateFn = () => _narrativeUpdateFn;
