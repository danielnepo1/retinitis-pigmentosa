// Anatomia esquemática. Nenhuma coordenada indica uma amostra ou célula observada.
import * as THREE from "./three.module.min.js";

const layers = {
  rpe: ["EPR", "#6bbaef"],
  rods: ["Bastonetes", "#59e4e3"],
  cones: ["Cones", "#ffc07d"],
  glia: ["Glia de Müller", "#8ee6b3"],
  neural: ["Circuito neural", "#b9b0ff"],
};
const clamp = (n, a, b) => Math.max(a, Math.min(b, n));
const TAU = 2 * Math.PI;
const rows = 6,
  dx = 0.35,
  dz = 0.53,
  columns = 32;
const curvature = (x, z) => 0.013 * x * x + 0.019 * z * z;
const xyz = (x, y, z) => [x, y + curvature(x, z), z];
function seededRandom() {
  // Fluxo exclusivo do desenho, sem vínculo com o RNG dos experimentos.
  let seed = 71932;
  return () => (seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296;
}

// Um objeto por camada e fileira anatômica. Cada parte descreve as seções de um
// corpo de revolução ou de uma fibra, tanto no WebGL como no corte de reserva.
function anatomy() {
  const rand = seededRandom(),
    jitter = (a) => (rand() * 2 - 1) * a;
  const batches = [];
  for (let row = 0; row < rows; row++) {
    const byLayer = {},
      targets = {};
    for (const key of Object.keys(layers)) {
      const batch = { key, row, parts: [], targets: [] };
      byLayer[key] = batch.parts;
      targets[key] = batch.targets;
      batches.push(batch);
    }
    const mark = (key, point) => targets[key].push(point);
    const add = (key, color, path, sides = 6, rib = 0) => byLayer[key].push({ color, path, sides, rib });
    const Z = (row - (rows - 1) / 2) * dz;
    const body = (key, color, x, y, z, w, h, n = 10) =>
      add(
        key,
        color,
        [-1, -0.84, -0.42, 0, 0.42, 0.84, 1].map((t) => [
          x,
          y + t * h,
          z,
          Math.max(0.0001, Math.sqrt(1 - t * t) * w),
        ]),
        n,
      );
    const shape = (key, color, x, y, z, profile, sides = 12, rib = 0) =>
      add(
        key,
        color,
        profile.map(([height, w]) => [x, y + height, z, w]),
        sides,
        rib,
      );

    for (let i = 0; i < 19; i++) {
      const x = (i - 9) * 0.594 + ((row % 2) - 0.5) * 0.284;
      const base = -2.41;
      mark("rpe", [x, base, Z]);
      shape(
        "rpe",
        rand() < 0.45 ? 0x185779 : 0x246589,
        x,
        base,
        Z,
        [
          [-0.17, 0],
          [-0.17, 0.314],
          [-0.145, 0.337],
          [0.095, 0.337],
          [0.14, 0.298],
          [0.14, 0],
        ],
        6,
      );
      body("rpe", 0x0d3558, x, base + 0.14, Z, 0.117, 0.114, 8);
      for (let k = 0; k < 6; k++) {
        const theta = (k / 6) * TAU;
        const px = x + 0.224 * Math.sin(theta),
          pz = Z + 0.224 * Math.cos(theta);
        add(
          "rpe",
          0x228094,
          [
            [px, base + 0.12, pz, 0.045],
            [px, base + 0.25, pz, 0.031],
            [px + jitter(0.053), base + 0.4 + jitter(0.07), pz, 0.009],
          ],
          5,
        );
      }
    }
    for (let i = 0; i < columns; i++) {
      const x = (i - (columns - 1) / 2) * dx + jitter(0.025) + ((row % 2) - 0.5) * dx * 0.51;
      const z = Z + jitter(0.065);
      const cone = (i + row * 2) % 5 === 2;
      const key = cone ? "cones" : "rods";
      const t = cone ? 0xffa458 : rand() > 0.5 ? 0x37cad4 : 0x1aabbc;
      // Segmentos externo e interno, cílio de conexão e corpo celular.
      const y = -2.22 + (cone ? 0.17 : 0) + jitter(0.055);
      const h = (cone ? 0.84 : 1.02) + jitter(0.039);
      mark(key, [x, y + h * 0.5, z]);
      shape(
        key,
        t,
        x,
        y,
        z,
        [
          [0, 0.001],
          [0.016, cone ? 0.037 : 0.07],
          [0.065, cone ? 0.058 : 0.109],
          [h - 0.06, cone ? 0.152 : 0.103],
          [h - 0.02, cone ? 0.142 : 0.08],
          [h, 0.034],
        ],
        10,
        cone ? 18 : 24,
      );
      shape(
        key,
        cone ? 0xffd184 : 0x86e1db,
        x,
        y + h,
        z,
        [
          [0, 0.036],
          [0.066, 0.046],
          [0.12, cone ? 0.142 : 0.118],
          [0.2, cone ? 0.157 : 0.131],
          [0.39, cone ? 0.125 : 0.09],
          [0.49, 0.035],
        ],
        10,
      );
      const somaY = -0.39 + jitter(0.127),
        somaX = x + jitter(0.047);
      add(key, t, [
        [x, y + h + 0.48, z, 0.044],
        [somaX, somaY, z, 0.04],
      ]);
      body(key, t, somaX, somaY, z, cone ? 0.164 : 0.126, cone ? 0.233 : 0.189);

      const terminal = 0.019 + jitter(0.047);
      add(key, t, [
        [somaX, somaY + 0.11, z, 0.047],
        [x, terminal - 0.06, z, 0.031],
        [x, terminal, z, 0.088],
        [x, terminal + 0.04, z, 0.002],
      ]);
    }

    // Silhuetas distintas de células de suporte, bipolares e ganglionares.
    for (let i = 0; i < 6; i++) {
      const x = (i - 2.5) * 1.79 + jitter(0.22),
        z = Z + jitter(0.1),
        t = 0x4dd69a;
      const pivot = x + jitter(0.25);
      mark("glia", [pivot, 0.78, z]);
      add(
        "glia",
        t,
        [
          [x - 0.09, -0.92, z, 0.001],
          [x - 0.09, -0.9, z, 0.12],
          [x, -0.81, z, 0.046],
          [x + 0.08, -0.12, z, 0.089],
          [pivot, 0.44, z, 0.06],
          [pivot, 0.76, z, 0.181],
          [pivot, 1.08, z, 0.113],
          [x, 1.65, z, 0.038],
          [x, 2.18, z, 0.067],
          [x, 2.29, z, 0.142],
          [x, 2.36, z, 0.32],
          [x, 2.4, z, 0.279],
          [x, 2.415, z, 0.182],
          [x, 2.42, z, 0.005],
        ],
        9,
      );
      body("glia", 0x9beeb3, pivot, 0.78, z, 0.171, 0.251, 9);
      for (let sign of [-1, 1]) {
        for (let k = 0; k < 5; k++) {
          const y = k * 0.5 - 0.5;
          add(
            "glia",
            t,
            [
              [k === 2 || k === 3 ? pivot : x, y, z, 0.037],
              [x + sign * 0.18, y + 0.074, z, 0.031],
              [x + sign * 0.285, y + jitter(0.13), z + 0.05, 0.016],
              [x + sign * 0.45, y + jitter(0.19), z + 0.03, 0.002],
            ],
            5,
          );
        }
      }
    }
    for (let i = 0; i < 21; i++) {
      const x = (i - 10) * 0.519 + jitter(0.13),
        z = Z + jitter(0.13);
      const y = 0.71 + jitter(0.235),
        t = i % 2 ? 0x918bd3 : 0x7b8dd2;
      body("neural", t, x, y, z, 0.171 + jitter(0.025), 0.208 + jitter(0.026));

      for (const d of [-1, 1]) {
        const X = x + jitter(0.24),
          Y = d === 1 ? 1.308 : 0.177;
        add("neural", t, [
          [x, y, z, 0.086],
          [x, y + d * 0.195, z, 0.048],
          [X, Y, z, 0.025],
        ]);
        for (let k = 0; k < 4; k++) {
          const u = X + (k - 1.5) * 0.163,
            v = Y + d * (0.14 + jitter(0.085));
          add(
            "neural",
            t,
            [
              [X, Y, z, 0.032],
              [u, Y + jitter(0.06), z + 0.025, 0.018],
              [u, v, z + 0.051, 0.009],
            ],
            5,
          );
          body("neural", 0xb1c8ec, u, v, z + 0.051, 0.032, 0.03, 5);
        }
      }
    }
    for (let i = 0; i < 12; i++) {
      const x = (i - 5.5) * 0.91 + jitter(0.1),
        z = Z + jitter(0.07),
        y = 1.811 + jitter(0.14);
      const t = rand() < 0.5 ? 0xaa98db : 0xbb91d7;
      mark("neural", [x, y, z]);
      body("neural", t, x, y, z, 0.241 + jitter(0.032), 0.248 + jitter(0.014), 12);

      for (let k = 0; k < 6; k++) {
        const offset = (k - 2.5) * 0.33;
        add(
          "neural",
          t,
          [
            [x, y - 0.15, z, 0.048],
            [x + 0.17 * offset, y - 0.29, z, 0.031],
            [x + 0.62 * offset, 1.49 + jitter(0.12), z, 0.026],
            [x + offset, 1.365 + jitter(0.17), z + jitter(0.13), 0.004],
          ],
          6,
        );
      }
      const fiber = [
        [x, y + 0.107, z, 0.055],
        [x + 0.062, y + 0.25, z, 0.044],
      ];
      for (let j = 0; j < 10; j++) {
        const xf = x + ((5.62 - x) * j) / 9;
        fiber.push([
          xf + 0.1,
          2.126 + 0.014 * i + 0.069 * Math.sin(xf * 1.7 + z * 3 + i * 0.35),
          z + 0.013 * i,
          0.028,
        ]);
      }
      add("neural", 0xbcb1fd, fiber, 6);
    }
  }
  return batches;
}

// Transporte paralelo do referencial de cada fibra. A malha compartilhada
// reduz o número de chamadas ao WebGL em dispositivos móveis.
function geometry(batch) {
  const points = [],
    normals = [],
    tints = [],
    ribs = [],
    indices = [];
  const vec = (p) => new THREE.Vector3(...xyz(...p));
  const color = new THREE.Color();
  const u = new THREE.Vector3(),
    v = new THREE.Vector3(),
    dir = new THREE.Vector3();
  for (const { path, color: t, sides, rib } of batch.parts) {
    color.setHex(t);
    const start = points.length / 3,
      centers = path.map(vec);
    for (let j = 0; j < path.length; j++) {
      const a = Math.max(0, j - 1),
        b = Math.min(j + 1, path.length - 1);
      dir.subVectors(centers[b], centers[a]);
      if (dir.lengthSq() < 1e-10) dir.set(0, 1e-6, 0);
      const length = dir.length();
      dir.normalize();
      if (!j || Math.abs(u.dot(dir)) > 0.98) {
        if (Math.abs(dir.x) < 0.9) u.set(1, 0, 0);
        else u.set(0, 0, 1);
      }
      v.crossVectors(dir, u).normalize();
      u.crossVectors(v, dir).normalize();
      const slope = (path[b][3] - path[a][3]) / Math.max(0.00001, length);
      const center = centers[j],
        radius = path[j][3];
      for (let k = 0; k < sides; k++) {
        const theta = (TAU * (k + (batch.key === "rpe" && sides === 6 ? 0.5 : 0))) / sides;
        const normal = u.clone().multiplyScalar(Math.cos(theta)).addScaledVector(v, Math.sin(theta));
        points.push(
          center.x + normal.x * radius,
          center.y + normal.y * radius,
          center.z + normal.z * radius,
        );
        normal.addScaledVector(dir, -slope).normalize();
        normals.push(normal.x, normal.y, normal.z);
        tints.push(color.r, color.g, color.b);
        ribs.push((center.y - centers[0].y) * rib);
        if (j) {
          const p = start + j * sides + k,
            q = start + j * sides + ((k + 1) % sides);
          indices.push(p - sides, q - sides, p, p, q - sides, q);
        }
      }
    }
  }
  const geom = new THREE.BufferGeometry();
  geom.setIndex(indices);
  for (const [name, data, size] of [
    ["position", points, 3],
    ["normal", normals, 3],
    ["color", tints, 3],
    ["rib", ribs, 1],
  ]) {
    geom.setAttribute(name, new THREE.Float32BufferAttribute(data, size));
  }
  return geom;
}
function material() {
  return new THREE.ShaderMaterial({
    vertexShader: `
      attribute vec3 color;
      attribute float rib;
      varying vec3 vTint,vNormal;
      varying float vDepth,vRib;
      void main(){
        vec4 cameraPos=modelViewMatrix*vec4(position,1.);
        vDepth=cameraPos.z;
        vNormal=normalMatrix*normal;vTint=color;vRib=rib;
        gl_Position=projectionMatrix*cameraPos;
      }`,
    fragmentShader: `
      varying vec3 vTint,vNormal;
      varying float vDepth,vRib;
      uniform float opacity;
      void main(){
        vec3 n=normalize(vNormal);
        float light=max(0.,dot(n,normalize(vec3(-.5,.75,.65))));
        float spec=pow(max(0.,dot(n,normalize(vec3(-.36,.54,1.)))),24.);
        float rim=pow(1.-clamp(n.z,0.,1.),2.);
        float strip=1.-.31*smoothstep(.35,.9,-cos(vRib*6.283));
        float attenuation=exp(-.34*max(0.,-vDepth-18.15));
        vec3 c=vTint*(.175+1.1*light)*strip+vec3(.48)*spec + (.38*vTint+vec3(.057,.093,.136))*rim;
        float grain=fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453);
        c*=.938+grain*.124;
        gl_FragColor=vec4(mix(vec3(.004,.036,.065),c,attenuation),opacity);
        #include <colorspace_fragment>
      }`,
    uniforms: { opacity: { value: 1 } },
  });
}
const ns = "http://www.w3.org/2000/svg";
const svg = (tag, attributes) => {
  const node = document.createElementNS(ns, tag);
  for (const [key, value] of Object.entries(attributes)) node.setAttribute(key, value);
  return node;
};
function mount(parent, tag, style) {
  const el = document.createElement(tag);
  parent.append(el);
  el.style.cssText = style;
  return el;
}
function sceneBackdrop(host) {
  const bg = mount(
    host,
    "canvas",
    "position:absolute;inset:0;width:100%;height:100%;pointer-events:none",
  );
  bg.width = 1400;
  bg.height = 650;
  const ctx = bg.getContext("2d"),
    rand = seededRandom();
  for (let i = 0; i < 1150; i++) {
    const x = rand() * bg.width,
      y = rand() * bg.height,
      r = 0.4 + rand() ** 6 * 1.8;
    ctx.fillStyle = "rgba(109,221,233," + (0.1 + rand() * 0.32) + ")";
    ctx.beginPath();
    ctx.arc(x, y, r, 0, TAU);
    ctx.fill();
  }
  for (let x = 55; x < bg.width; x += 86) {
    for (let y = 30; y < bg.height; y += 86) {
      ctx.fillStyle = "rgba(163,237,242,.155)";
      ctx.fillRect(x - 3, y, 7, 1);
      ctx.fillRect(x, y - 3, 1, 7);
    }
  }
}
function annotate(host, onSelect, batches) {
  const overlay = svg("svg", { width: "100%", height: "100%", "aria-hidden": "true" });
  overlay.style.cssText = "position:absolute;inset:0;pointer-events:none";
  host.append(overlay);
  const nodes = Object.entries(layers).map(([key, [label, color]]) => {
    const line = svg("path", { fill: "none", stroke: color, opacity: ".76", "stroke-width": 1 });
    const dot = svg("circle", { r: 3.25, fill: color, stroke: "#123447", "stroke-width": "1.3" });
    overlay.append(line, dot);
    const badge = mount(
      host,
      "button",
      `position:absolute;font:550 11px/1.2 Inter,system-ui,sans-serif;color:${color};background:#062334db;backdrop-filter:blur(6px);border-radius:6px;padding:6px 9px;border:1px solid ${color}50;cursor:pointer;box-shadow:0 2px 12px #06172422;`,
    );
    badge.textContent = label;
    badge.type = "button";
    badge.onclick = () => onSelect(key);
    const [side, rowY] = {
      rpe: [1, 0.84],
      rods: [-1, 0.71],
      cones: [1, 0.64],
      glia: [-1, 0.39],
      neural: [1, 0.21],
    }[key];
    return { key, line, dot, badge, side, rowY };
  });
  return (width, height, project, active, yaw, pitch, gap) => {
    const flat =
      width >= 750 && height >= 306 && Math.abs(Math.cos(yaw)) > 0.58 && Math.abs(pitch) < 0.56;
    for (const { key, line, dot, badge, side, rowY } of nodes) {
      const faces = batches.filter((b) => b.visible && b.key === key);
      const targets = faces[Math.cos(yaw) > 0 ? faces.length - 1 : 0].targets.map(project);
      const cost = (p) => Math.abs(p.x - width * (0.5 + side * 0.263));
      const p = targets.reduce((a, b) => (cost(a) < cost(b) ? a : b));
      const visible = flat && p.x > 60 && p.x < width - 60 && p.y > 30 && p.y < height - 22 - gap;
      badge.style.display = visible ? "block" : "none";
      line.style.display = dot.style.display = visible ? "" : "none";
      if (!visible) continue;
      const current = active === key;
      badge.setAttribute("aria-pressed", String(current));
      badge.style.opacity = active === "all" || current ? "1" : ".64";
      const x = side < 0 ? 18 : width - 18;
      const y = (height - gap) * rowY;
      badge.style.left = (side < 0 ? x : x - badge.offsetWidth) + "px";
      badge.style.top = y - badge.offsetHeight / 2 + "px";
      const start = x - side * badge.offsetWidth;
      line.setAttribute("d", `M${start} ${y} H${start - side * 16} L${p.x} ${p.y}`);
      dot.setAttribute("cx", p.x);
      dot.setAttribute("cy", p.y);
    }
  };
}
function showStats(el, values) {
  el.replaceChildren();
  el.style.display = values ? "flex" : "none";
  if (!values) return;
  const caption = mount(
    el,
    "div",
    "align-self:center;display:grid;gap:3px;font-size:11px;white-space:nowrap;",
  );
  caption.textContent = "IDUA";
  const source = mount(caption, "span", "font-size:10px");
  source.textContent = "EPR";
  for (const [region, label] of [
    ["macula", "Mácula"],
    ["temporal", "Periferia temporal"],
  ]) {
    const value = values[region];
    const cell = mount(
      el,
      "div",
      "border-radius:7px;background:#0c3243fa;border:1px solid #42778b77;padding:5px 8px;display:grid;gap:3px;min-width:0;",
    );
    const text = mount(cell, "span", "font-size:10px;white-space:nowrap;color:#cae6f1");
    text.textContent = label;
    const v = mount(cell, "strong", "font-weight:600;color:#9aeee7");
    v.textContent = Number.isFinite(value)
      ? value.toLocaleString("pt-BR", { maximumFractionDigits: 3 }) + " CPM"
      : "Ausente";
  }
}

// Corte vetorial usando os mesmos perfis de geometria. Funciona sem aceleração 3D.
function draw2D(ctx, width, height, batches, project, scale, layer, screen) {
  ctx.clearRect(0, 0, width, height);
  const parts = [];
  for (const batch of batches) {
    if (!batch.visible) continue;
    for (const { path, color } of batch.parts) {
      const line = path.map(project);
      parts.push({
        key: batch.key,
        line,
        color: "#" + color.toString(16).padStart(6, "0"),
        z: line[line.length >> 1].z,
      });
    }
  }
  parts.sort((a, b) => b.z - a.z);
  screen.length = 0;
  ctx.lineJoin = ctx.lineCap = "round";
  for (const { line, color, key } of parts) {
    ctx.globalAlpha = key === layer || layer === "all" ? 0.95 : layer === "rpe" ? 0.06 : 0.13;
    const radius = Math.max(...line.map((p) => p.radius * scale));
    // Seções de largura variável. Os pés gliais são mais largos que a haste.
    if (radius < 2) {
      ctx.strokeStyle = color;
      ctx.lineWidth = Math.max(0.6, radius);
      ctx.beginPath();
      for (const p of line) ctx.lineTo(p.x, p.y);
      ctx.stroke();
    } else {
      const left = [],
        right = [];
      for (let i = 0; i < line.length; i++) {
        const p = line[i],
          before = line[Math.max(i - 1, 0)],
          after = line[Math.min(i + 1, line.length - 1)];
        const theta = Math.atan2(after.y - before.y, after.x - before.x);
        const ox = Math.sin(theta) * p.radius * scale,
          oy = -Math.cos(theta) * p.radius * scale;
        left.push([p.x + ox, p.y + oy]);
        right.push([p.x - ox, p.y - oy]);
      }
      function ribbon(shift, amount) {
        ctx.beginPath();
        for (const [points, direction] of [
          [left, 1],
          [right, -1],
        ]) {
          for (let i = 0; i < line.length; i++) {
            const j = direction === 1 ? i : line.length - 1 - i;
            const p = line[j],
              v = points[j];
            ctx.lineTo(p.x + (v[0] - p.x) * amount + shift, p.y + (v[1] - p.y) * amount);
          }
        }
        ctx.fill();
      }
      ctx.fillStyle = color;
      ribbon(0, 1);
      ctx.fillStyle = "#00061942";
      ribbon(0.22 * radius, 0.68);
      ctx.fillStyle = "#ffffff49";
      ribbon(-0.38 * radius, 0.24);
    }
    screen.push([line[line.length >> 1], radius, key]);
  }
  ctx.globalAlpha = 1;
}

export function createRetina(container, onSelect = () => {}) {
  const host = mount(
    container,
    "div",
    `position:relative;isolation:isolate;overflow:hidden;width:100%;height:100%;background:radial-gradient(ellipse at 50% 52%,#0e5265 0%,#042735 54%,#031724 100%);`,
  );
  sceneBackdrop(host);
  let canvas = mount(
    host,
    "canvas",
    "position:absolute;inset:0;touch-action:none;cursor:grab;width:100%;height:100%;",
  );
  canvas.tabIndex = 0;
  canvas.setAttribute(
    "aria-label",
    "Retina em corte esquemático. Arraste para girar, use a roda, a pinça ou as teclas + e − para aproximar. Use as setas para girar. Home restaura a câmera.",
  );
  const caption = mount(
    host,
    "div",
    "position:absolute;bottom:12px;left:50%;width:max-content;max-width:100%;transform:translateX(-50%);color:#a6cecf;font:12px/1.2 Inter,system-ui,sans-serif;gap:7px;pointer-events:none;",
  );

  let width = 1,
    height = 1,
    gap = 0,
    zoom = 1,
    yaw = -0.47,
    pitch = 0.226,
    raf = 0,
    disposed = false;
  let layer = "all",
    cut = 0,
    time = 0,
    values = null;
  const camera = new THREE.OrthographicCamera(-1, 1, 1, -1, 0.1, 55);
  camera.position.z = 20;
  camera.updateMatrixWorld();
  const scene = new THREE.Scene(),
    group = new THREE.Group();
  scene.add(group);
  const canvasPoints = [],
    batches = anatomy();
  const drawLabels = annotate(host, onSelect, batches);
  let renderer = null,
    ctx;
  try {
    const gl = canvas.getContext("webgl2", {
      alpha: true,
      antialias: true,
      powerPreference: "low-power",
    });
    if (gl) renderer = new THREE.WebGLRenderer({ canvas, context: gl, alpha: true, antialias: true });
  } catch {
    // Um canvas que já recebeu contexto GL não permite mudar para 2D.
    const fresh = canvas.cloneNode(false);
    canvas.replaceWith(fresh);
    canvas = fresh;
    renderer = null;
  }
  if (renderer) {
    for (const batch of batches) {
      const obj = new THREE.Mesh(geometry(batch), material());
      obj.userData.layer = batch.key;
      batch.obj = obj;
      group.add(obj);
    }
    renderer.setClearColor(0x000000, 0);
    host.dataset.mode = "webgl2";
  } else {
    ctx = canvas.getContext("2d");
    host.dataset.mode = "2d";
    mount(
      host,
      "span",
      "position:absolute;right:12px;top:12px;color:#ddebfa;font:11px system-ui;pointer-events:none;",
    ).textContent = "Corte 2D";
  }
  const project = ([x, y, z, radius]) => {
    const v = new THREE.Vector3(...xyz(x, y, z)).applyMatrix4(group.matrixWorld).project(camera);
    return { x: (v.x + 1) * width * 0.5, y: (1 - v.y) * height * 0.5, z: v.z, radius };
  };
  function repaint() {
    if (disposed) return;
    const bounds = host.getBoundingClientRect();
    if (!bounds.width || !bounds.height) return;
    if (width !== bounds.width || height !== bounds.height) {
      width = bounds.width;
      height = bounds.height;
      const ratio = Math.min(devicePixelRatio || 1, width > 600 ? 1.5 : 2);
      if (renderer) {
        renderer.setPixelRatio(ratio);
        renderer.setSize(width, height, false);
      } else {
        canvas.width = width * ratio;
        canvas.height = height * ratio;
        ctx.scale(ratio, ratio);
      }
    }
    gap = values ? 58 : 0;
    const scale = Math.min(width / (width >= 750 ? 15 : 12.8), (height - gap) / 7.1) * zoom;
    camera.left = -width / (scale * 2);
    camera.right = -camera.left;
    camera.top = (height - gap) / (scale * 2);
    camera.bottom = -(height + gap) / (scale * 2);
    camera.updateProjectionMatrix();
    group.rotation.set(pitch, yaw, -0.022, "XYZ");
    group.position.set(0, -0.21, 0);
    group.updateMatrixWorld();
    for (const batch of batches) {
      batch.visible = batch.row <= Math.round((1 - cut) * (rows - 1));
      if (!renderer) continue;
      const active = layer === "all" || batch.key === layer;
      const obj = batch.obj;
      obj.visible = batch.visible;
      const mat = obj.material;
      mat.uniforms.opacity.value = active ? 1 : layer === "rpe" ? 0.06 : 0.12;
      mat.transparent = !active;
      mat.depthWrite = active;
    }
    if (renderer) renderer.render(scene, camera);
    else draw2D(ctx, width, height, batches, project, scale, layer, canvasPoints);
    drawLabels(width, height, project, layer, yaw, pitch, gap);
  }
  function request() {
    if (!raf && !disposed)
      raf = requestAnimationFrame(() => {
        raf = 0;
        repaint();
      });
  }
  function select(point) {
    const r = canvas.getBoundingClientRect();
    const x = point.clientX - r.left,
      y = point.clientY - r.top;
    if (renderer) {
      const ray = new THREE.Raycaster();
      ray.setFromCamera({ x: (2 * x) / r.width - 1, y: 1 - (2 * y) / r.height }, camera);
      const hits = ray.intersectObjects(
        group.children.filter((m) => m.visible),
        false,
      );
      const hit = hits.find((v) => v.object.userData.layer === layer) || hits[0];
      if (hit) onSelect(hit.object.userData.layer);
    } else {
      for (let i = canvasPoints.length - 1; i >= 0; i--) {
        const [p, radius, k] = canvasPoints[i];
        if (Math.hypot(x - p.x, y - p.y) < Math.max(5, radius + 2)) {
          onSelect(k);
          return;
        }
      }
    }
  }
  function reset() {
    zoom = 1;
    yaw = -0.47;
    pitch = 0.226;
    request();
  }
  function adjust(dX, dY, z) {
    zoom = clamp(zoom * z, 0.52, 3.75);
    yaw = (yaw + dX) % TAU;
    pitch = clamp(pitch + dY, -1.48, 1.48);
    request();
  }
  const touches = new Map();
  let down = null;
  const distance = () => {
    const [a, b] = touches.values();
    return Math.max(1, Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY));
  };
  canvas.onpointerdown = (e) => {
    if (e.button !== 0) return;
    canvas.setPointerCapture(e.pointerId);
    touches.set(e.pointerId, e);
    canvas.style.cursor = "grabbing";
    down = touches.size === 1 ? e : null;
  };
  canvas.onpointermove = (e) => {
    if (!touches.has(e.pointerId)) return;
    if (down && Math.hypot(e.clientX - down.clientX, e.clientY - down.clientY) > 4) down = null;
    const prev = touches.get(e.pointerId),
      d = touches.size === 2 ? distance() : 0;
    touches.set(e.pointerId, e);
    if (touches.size === 1)
      adjust((e.clientX - prev.clientX) * 0.009, (e.clientY - prev.clientY) * 0.008, 1);
    if (d) adjust(0, 0, distance() / d);
  };
  canvas.onpointerup =
    canvas.onpointercancel =
    canvas.onlostpointercapture =
      (e) => {
        if (!touches.delete(e.pointerId)) return;
        if (!touches.size) canvas.style.cursor = "grab";
        if (down && e.type === "pointerup") select(e);
        down = null;
      };
  canvas.onwheel = (e) => {
    e.preventDefault();
    adjust(0, 0, Math.exp(clamp(-e.deltaY * (e.deltaMode ? 0.045 : 0.0017), -0.35, 0.35)));
  };
  canvas.onkeydown = (e) => {
    const args = {
      "+": [0, 0, 1.1],
      "=": [0, 0, 1.1],
      "-": [0, 0, 0.9],
      ArrowUp: [0, -0.1, 1],
      ArrowDown: [0, 0.1, 1],
      ArrowLeft: [-0.1, 0, 1],
      ArrowRight: [0.1, 0, 1],
    }[e.key];
    if (args) {
      e.preventDefault();
      adjust(...args);
    }
    if (e.key === "Home") {
      e.preventDefault();
      reset();
    }
  };
  canvas.addEventListener("webglcontextrestored", request);
  const observer = new ResizeObserver(request);
  observer.observe(host);
  repaint();
  return {
    set(change = {}) {
      if (disposed) return;
      if (change.layer === "all" || Object.prototype.hasOwnProperty.call(layers, change.layer))
        layer = change.layer;
      if (Number.isFinite(change.cut)) cut = clamp(change.cut, 0, 1);
      if (Number.isFinite(change.time)) time = clamp(change.time, 0, 4);
      host.dataset.time = String(time);
      if ("values" in change) {
        values = change.values;
        showStats(caption, values);
      }
      // A figura de anatomia não é uma série temporal, o tempo seleciona dados medidos.
      request();
    },
    reset,
    dispose() {
      if (disposed) return;
      disposed = true;
      observer.disconnect();
      cancelAnimationFrame(raf);
      touches.clear();
      for (const obj of group.children) {
        obj.geometry.dispose();
        obj.material.dispose();
      }
      renderer?.dispose();
      renderer?.forceContextLoss();
      host.remove();
    },
  };
}
