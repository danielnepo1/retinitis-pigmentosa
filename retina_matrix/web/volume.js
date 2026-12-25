import * as T from "/studio/three.module.min.js";
export const palette = ["#42e0cd", "#6eaaff", "#ab92ed", "#ffaf79", "#ef778e"];
export function createVolume(host, onLayer) {
  const canvas = document.createElement("canvas");
  canvas.tabIndex = 0;
  canvas.setAttribute(
    "aria-label",
    "Volume OCT. Arraste para girar, use as setas, + e − para zoom e Home para restaurar.",
  );
  host.appendChild(canvas);
  const scene = new T.Scene(),
    center = new T.Group(),
    camera = new T.OrthographicCamera(-1, 1, 1, -1, 0.01, 150);
  scene.add(center);
  camera.position.set(0, 0, 32);
  let render = null;
  try {
    const gl = canvas.getContext("webgl2", { alpha: true, antialias: true });
    if (gl)
      render = new T.WebGLRenderer({
        canvas,
        context: gl,
        alpha: true,
        antialias: true,
      });
  } catch {}
  const ctx = render ? null : canvas.getContext("2d");
  host.dataset.mode = render ? "webgl2" : "canvas";
  scene.add(new T.HemisphereLight(0xe5fcff, 0x496283, 1.5));
  const key = new T.DirectionalLight(0xffffff, 2.3);
  key.position.set(-6, 9, 5);
  scene.add(key);
  const rim = new T.DirectionalLight(0xcce6ff, 1.1);
  rim.position.set(2, 4, -6);
  scene.add(rim);
  let data,
    settings = {},
    pitch = 0.42,
    yaw = -0.42,
    zoom = 1,
    pan = 0,
    raf = 0,
    stopped = false,
    rows = [],
    sheets = [],
    width = 1,
    height = 1;
  const ray = new T.Raycaster();
  function clear() {
    center.traverse((o) => {
      o.geometry?.dispose();
      o.material?.dispose();
    });
    center.clear();
    rows = [];
    sheets = [];
  }
  const col = (i) => palette[data.length == 2 && i == 1 ? 4 : i];
  function line(points, color, alpha) {
    const geometry = new T.BufferGeometry().setFromPoints(points);
    const o = new T.Line(
      geometry,
      new T.LineBasicMaterial({
        color,
        opacity: alpha,
        transparent: true,
        depthWrite: false,
      }),
    );
    center.add(o);
  }
  function build(arr) {
    clear();
    data = arr;
    const n = data[0].length,
      w = data[0][0].length,
      mid = (data.length - 1) / 2;
    const mean =
      data
        .flat(2)
        .filter(Number.isFinite)
        .reduce((sum, v) => sum + v, 0) /
      data.flat(2).filter(Number.isFinite).length;
    const extent = Math.min(8.6, 6.8 * (n / 19) ** 0.3);
    const step = extent / (n - 1);
    for (const [i, grid] of data.entries()) {
      const alpha = settings.focus < 0 || settings.focus === i ? 1 : 0.12;
      const g = new T.BufferGeometry(),
        positions = [],
        indices = [],
        colors = [];
      let coords = [];
      for (let j = 0; j < n; j++) {
        const path = [];
        for (let x = 0; x < w; x++) {
          const h = grid[j][x],
            point = new T.Vector3(
              (x / (w - 1) - 0.5) * 11.3,
              (mean - (h ?? mean)) * 0.023 + (mid - i) * settings.spread,
              extent / 2 - j * step,
            );
          positions.push(...point.toArray());
          path.push(point);
          const c = new T.Color(col(i));
          if (settings.heat) {
            const v = settings.errors[j][x];
            if (v == null || j % 2 === 0) c.set("#243e54");
            else
              c.set("#218e99")
                .lerp(new T.Color("#ffe27f"), Math.min(1, v / 3))
                .lerp(
                  new T.Color("#fe6143"),
                  Math.min(1, Math.max(0, v - 3) / 4),
                );
          } else
            c.multiplyScalar(
              0.74 +
                0.19 * Math.cos((x / w - 0.5) * Math.PI) +
                0.04 * Math.cos(j * 0.8),
            );
          colors.push(...c.toArray());
          if (
            x + 1 < w &&
            j + 1 < n &&
            [h, grid[j + 1][x], grid[j][x + 1], grid[j + 1][x + 1]].every(
              Number.isFinite,
            )
          ) {
            const a = j * w + x;
            indices.push(a, a + 1, a + w, a + w, a + 1, a + w + 1);
          }
        }
        coords.push(path);
      }
      rows.push(coords);
      if (!render) continue;
      g.setAttribute("position", new T.Float32BufferAttribute(positions, 3));
      g.setAttribute("color", new T.Float32BufferAttribute(colors, 3));
      g.setIndex(indices);
      g.computeVertexNormals();
      const mat = new T.MeshStandardMaterial({
        vertexColors: true,
        side: T.DoubleSide,
        transparent: alpha < 1,
        opacity: alpha,
        depthWrite: alpha === 1,
        metalness: 0.09,
        roughness: 0.63,
        polygonOffset: true,
        polygonOffsetFactor: 2,
        polygonOffsetUnits: 1,
      });
      const mesh = new T.Mesh(g, mat);
      mesh.userData.layer = i;
      center.add(mesh);
      sheets.push(mesh);
      for (let j = 0; j < n; j++) {
        const chosen = j === settings.cut;
        line(
          coords[j],
          chosen ? "#fff6b9" : j === 0 || j === n - 1 ? col(i) : "#122e46",
          chosen ? 1 : (j === 0 || j === n - 1 ? 0.95 : 0.29) * alpha,
        );
        if (chosen) {
          const tube = new T.TubeGeometry(
            new T.CatmullRomCurve3(coords[j]),
            110,
            0.022,
            5,
            false,
          );
          const edge = new T.Mesh(
            tube,
            new T.MeshBasicMaterial({
              color: "#fff3bc",
              transparent: alpha < 1,
              opacity: alpha,
            }),
          );
          center.add(edge);
        }
      }
      for (let x = 0; x < w; x += 5)
        line(
          coords.map((r) => r[x]),
          "#143e58",
          0.16 * alpha,
        );
    }
    if (render) {
      const z = extent / 2 - settings.cut * step;
      const plane = new T.Mesh(
        new T.PlaneGeometry(11.46, 7.6),
        new T.MeshBasicMaterial({
          color: 0xffeda4,
          side: T.DoubleSide,
          transparent: true,
          opacity: 0.075,
          depthWrite: false,
        }),
      );
      plane.position.z = z;
      center.add(plane);
      for (let x of [-5.74, 5.74])
        line(
          [new T.Vector3(x, -3.8, z), new T.Vector3(x, 3.8, z)],
          "#ffe295",
          0.85,
        );
    }
    request();
  }
  function draw() {
    if (stopped || !data) return;
    const bounds = host.getBoundingClientRect();
    if (!bounds.width || !bounds.height) return;
    const ratio = Math.min(devicePixelRatio || 1, 1.75);
    if (width !== bounds.width || height !== bounds.height) {
      width = bounds.width;
      height = bounds.height;
      if (render) {
        render.setPixelRatio(ratio);
        render.setSize(width, height, false);
      } else {
        canvas.width = width * ratio;
        canvas.height = height * ratio;
        ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
      }
    }
    const scale =
      Math.min(width / 15.6, height / (9.15 + settings.spread * 1.6)) * zoom;
    camera.left = -width / (2 * scale);
    camera.right = -camera.left;
    camera.top = height / (2 * scale);
    camera.bottom = -camera.top;
    camera.updateProjectionMatrix();
    camera.updateMatrixWorld();
    center.rotation.set(pitch, yaw, 0, "XYZ");
    center.position.y = pan;
    center.updateMatrixWorld();
    if (render) {
      render.render(scene, camera);
      return;
    }
    ctx.clearRect(0, 0, width, height);
    const project = (v) => {
      const u = v.clone().applyMatrix4(center.matrixWorld).project(camera);
      return [((u.x + 1) * width) / 2, ((1 - u.y) * height) / 2];
    };
    for (let i = rows.length - 1; i >= 0; i--) {
      const coords = rows[i];
      ctx.globalAlpha = settings.focus < 0 || settings.focus === i ? 1 : 0.15;
      for (let j = coords.length - 1; j >= 0; j--) {
        const pts = coords[j].map(project);
        if (j) {
          ctx.beginPath();
          for (const p of [...pts, ...coords[j - 1].map(project).reverse()])
            ctx.lineTo(...p);
          ctx.fillStyle = settings.heat ? "#243e54" : col(i);
          ctx.fill();
        }
        ctx.beginPath();
        for (const p of pts) ctx.lineTo(...p);
        ctx.lineWidth = j === settings.cut ? 2 : 0.7;
        ctx.strokeStyle = j === settings.cut ? "#fff9c4" : "#124b6890";
        ctx.stroke();
        if (settings.heat && j % 2) {
          for (let k = 1; k < pts.length; k++) {
            const v = settings.errors[j][k];
            if (v == null) continue;
            ctx.strokeStyle = v < 3 ? "#218e99" : v < 7 ? "#ffe27f" : "#fe6143";
            ctx.lineWidth = 2;
            ctx.beginPath();
            ctx.moveTo(...pts[k - 1]);
            ctx.lineTo(...pts[k]);
            ctx.stroke();
          }
        }
      }
    }
  }
  function request() {
    if (!raf && !stopped)
      raf = requestAnimationFrame(() => {
        raf = 0;
        draw();
      });
  }
  function reset() {
    pitch = 0.42;
    yaw = -0.42;
    pan = 0;
    zoom = 1;
    request();
  }
  function rotate(dx, dy) {
    yaw += dx;
    pitch = Math.max(-1.5, Math.min(1.5, pitch + dy));
    request();
  }
  function resize(v) {
    zoom = Math.max(0.45, Math.min(3.3, zoom * v));
    request();
  }
  const fingers = new Map();
  function distance() {
    let [a, b] = [...fingers.values()];
    return Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY);
  }
  let movement = 0;
  canvas.onpointerdown = (e) => {
    canvas.setPointerCapture(e.pointerId);
    fingers.set(e.pointerId, e);
    movement = fingers.size > 1 ? 10 : 0;
  };
  canvas.onpointermove = (e) => {
    if (!fingers.has(e.pointerId)) return;
    const f = fingers.get(e.pointerId),
      prev = fingers.size === 2 ? distance() : 0;
    fingers.set(e.pointerId, e);
    if (prev) {
      resize(distance() / prev);
      return;
    }
    const dx = e.clientX - f.clientX,
      dy = e.clientY - f.clientY;
    movement += Math.abs(dx) + Math.abs(dy);
    if (e.shiftKey) {
      pan = Math.max(-4, Math.min(4, pan - dy * 0.03));
      request();
    } else rotate(dx * 0.009, dy * 0.008);
  };
  canvas.onpointerup = (e) => {
    if (render && movement < 4 && fingers.size === 1) {
      let r = canvas.getBoundingClientRect();
      ray.setFromCamera(
        {
          x: (2 * (e.clientX - r.left)) / r.width - 1,
          y: 1 - (2 * (e.clientY - r.top)) / r.height,
        },
        camera,
      );
      let first = ray.intersectObjects(sheets)[0];
      if (first) onLayer(first.object.userData.layer);
    }
    fingers.delete(e.pointerId);
  };
  canvas.onlostpointercapture = canvas.onpointercancel = (e) =>
    fingers.delete(e.pointerId);
  canvas.onwheel = (e) => {
    e.preventDefault();
    resize(Math.exp(-e.deltaY * 0.0015));
  };
  canvas.onkeydown = (e) => {
    let k = e.key;
    if (
      ![
        "ArrowRight",
        "ArrowLeft",
        "ArrowDown",
        "ArrowUp",
        "Home",
        "=",
        "+",
        "-",
      ].includes(k)
    )
      return;
    e.preventDefault();
    if (k === "Home") reset();
    else if ("+-=".includes(k)) resize(k === "-" ? 0.87 : 1.15);
    else
      rotate(
        (+(k === "ArrowRight") - (k === "ArrowLeft")) * 0.1,
        (+(k === "ArrowDown") - (k === "ArrowUp")) * 0.1,
      );
  };
  const observer = new ResizeObserver(request);
  observer.observe(host);
  return {
    set(arr, opts) {
      settings = opts;
      build(arr);
    },
    reset,
    resize,
    dispose() {
      stopped = true;
      observer.disconnect();
      cancelAnimationFrame(raf);
      clear();
      render?.dispose();
      render?.forceContextLoss();
      canvas.remove();
    },
  };
}
