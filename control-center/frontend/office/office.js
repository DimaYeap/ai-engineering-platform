// Reviewed excerpt from the deployed Agent Control Center 3D office view.
// Scene generated with Claude at the project owner's direction; integrated and deployed by Atlas.
// Originally developed November 2026 (ACC 0.3.0 through 0.7.2), then integrated
// into the deployed ACC platform. The scene is procedural: all geometry is built
// from Three.js primitives. There are no external 3D models, textures or fonts.
// Three.js is vendored locally under its MIT licence in ./vendor/three/.
// Code is unchanged from the deployed version. An excerpt for review, not a
// deployable service.
// 3D-Büro: ein Raum mit einer Zone je Rechner und einem Arbeitsplatz je Agent.
// Liest nur das neutrale Zustandsmodell (offline, idle, working, waiting, error) und ist
// damit unabhängig von der Agenten-Laufzeit. Der Zustand ist an Haltung, Bildschirm,
// Bodenring und Zeichen über dem Kopf erkennbar und steht zusätzlich als Text im Schild.
import * as THREE from "./vendor/three/three.module.js";

const DESK_DX = 3.0, DESK_DZ = 3.4, MAX_COLS = 2, ZONE_GAP = 1.4, ROW_WIDTH = 16, WALL_H = 2.9;
const css = (name) => getComputedStyle(document.documentElement).getPropertyValue(name).trim();
const isDark = () => true; // entspricht dem ACC-Dashboard
const reduceMotion = () => matchMedia("(prefers-reduced-motion: reduce)").matches;
const lerp = (a, b, t) => a + (b - a) * t;

function palette() {
  const dark = isDark();
  return {
    dark,
    floor: dark ? "#50525b" : "#e6e2d9", wall: dark ? "#62646f" : "#f5f2ec", trim: dark ? "#6a6c78" : "#d9d4c8",
    wood: dark ? "#9a7450" : "#b98d62", woodDark: dark ? "#77593c" : "#96704b", metal: dark ? "#8b8d96" : "#9a9ca4",
    chair: dark ? "#2e3038" : "#5d6270", device: dark ? "#15161a" : "#2b2d33", screenOff: "#101114",
    skin: "#d9bfa5", plant: dark ? "#3d8a57" : "#4fa069", pot: dark ? "#8f8a80" : "#c9c2b4", glass: dark ? "#5c7fa8" : "#bcd9f2",
    mug: dark ? "#c9c5bb" : "#ffffff", rack: dark ? "#1f2026" : "#3a3d45", off: dark ? "#3a3b42" : "#cfcbc2",
    state: { working: css("--s1"), idle: css("--good"), waiting: css("--warning"), error: css("--critical"), offline: css("--off") },
    agents: [1, 2, 3, 4, 5, 6, 7, 8].map((i) => css(`--s${i}`)),
  };
}

export function createOffice(container, { makeLabel, makeBoard, onSelect, onSelectNode }) {
  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.15;
  renderer.domElement.setAttribute("aria-hidden", "true");
  container.append(renderer.domElement);
  const layer = document.createElement("div");
  layer.className = "office-labels";
  container.append(layer);

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(36, 1, 0.1, 300);
  const hemi = new THREE.HemisphereLight(0xffffff, 0x444450, 1.0);
  const sun = new THREE.DirectionalLight(0xfff4e0, 2.4);
  sun.castShadow = true;
  sun.shadow.mapSize.set(2048, 2048);
  sun.shadow.bias = -0.0005;
  sun.shadow.normalBias = 0.03;
  scene.add(hemi, sun, sun.target);
  const root = new THREE.Group();
  scene.add(root);

  const view = { theta: 0.7, phi: 0.98, radius: 16, target: new THREE.Vector3() };   // Zielwerte
  const cam = { theta: 0.7, phi: 0.98, radius: 16, target: new THREE.Vector3() };    // gedämpfte Istwerte
  const home = { theta: 0.7, phi: 0.98, radius: 16, target: new THREE.Vector3() };
  let seats = new Map(), zones = new Map(), links = new Map(), pinned = [], layoutKey = "", running = false, raf = 0, dirty = true;
  const linkGroup = new THREE.Group();
  scene.add(linkGroup);
  let selected = null, hovered = null, lastT = 0, codeT = 0;
  const code = codeScreen();

  // ---- Bausteine ---------------------------------------------------------------
  const mat = (color, extra = {}) => new THREE.MeshStandardMaterial({ color, roughness: 0.8, ...extra });
  function mesh(geo, material, x = 0, y = 0, z = 0, shadow = true) {
    const m = new THREE.Mesh(geo, material);
    m.position.set(x, y, z);
    m.castShadow = shadow;
    m.receiveShadow = true;
    return m;
  }
  const box = (w, h, d, m, x, y, z, sh) => mesh(new THREE.BoxGeometry(w, h, d), m, x, y, z, sh);
  const cyl = (rt, rb, h, m, x, y, z, seg = 20) => mesh(new THREE.CylinderGeometry(rt, rb, h, seg), m, x, y, z);

  function badgeSprite(text, color) {
    const c = document.createElement("canvas");
    c.width = c.height = 128;
    const g = c.getContext("2d");
    g.fillStyle = color;
    g.beginPath(); g.arc(64, 64, 56, 0, Math.PI * 2); g.fill();
    g.fillStyle = "#ffffff";
    g.font = "bold 84px system-ui, sans-serif";
    g.textAlign = "center"; g.textBaseline = "middle";
    g.fillText(text, 64, 70);
    const tex = new THREE.CanvasTexture(c);
    tex.colorSpace = THREE.SRGBColorSpace;
    const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, depthTest: false }));
    sp.scale.set(0.42, 0.42, 1);
    sp.renderOrder = 5;
    return sp;
  }

  function codeScreen() {
    const c = document.createElement("canvas");
    c.width = 256; c.height = 144;
    const g = c.getContext("2d"), tex = new THREE.CanvasTexture(c);
    tex.colorSpace = THREE.SRGBColorSpace;
    const lines = Array.from({ length: 40 }, (_, i) => ({ indent: [0, 1, 1, 2, 2, 3][i % 6], len: 30 + ((i * 37) % 120), hue: [205, 150, 40, 205, 280][i % 5] }));
    let offset = 0;
    function draw(advance) {
      offset += advance;
      g.fillStyle = "#0c1a2c";
      g.fillRect(0, 0, 256, 144);
      const first = Math.floor(offset / 13);
      for (let r = 0; r < 12; r++) {
        const l = lines[(first + r) % lines.length], y = 8 + r * 13 - (offset % 13);
        g.fillStyle = `hsl(${l.hue} 70% 68%)`;
        g.fillRect(10 + l.indent * 14, y, Math.min(l.len, 230 - l.indent * 14), 5);
      }
      tex.needsUpdate = true;
    }
    draw(0);
    return { tex, draw };
  }

  /** Gibt Geometrien, Materialien und Texturen eines Teilbaums frei (das gemeinsame Monitorbild bleibt). */
  function dispose(obj) {
    obj.traverse((o) => {
      o.geometry?.dispose();
      for (const m of [].concat(o.material || [])) {
        for (const key of ["map", "emissiveMap"]) if (m[key] && m[key] !== code.tex) m[key].dispose();
        m.dispose();
      }
    });
  }

  function plant(pal, x, z, s = 1) {
    const g = new THREE.Group();
    g.add(cyl(0.2 * s, 0.15 * s, 0.34 * s, mat(pal.pot), 0, 0.17 * s, 0));
    const leaf = mat(pal.plant, { roughness: 0.9 });
    g.add(mesh(new THREE.SphereGeometry(0.3 * s, 14, 10), leaf, 0, 0.62 * s, 0));
    g.add(mesh(new THREE.SphereGeometry(0.22 * s, 14, 10), leaf, 0.16 * s, 0.9 * s, 0.05 * s));
    g.add(mesh(new THREE.SphereGeometry(0.2 * s, 14, 10), leaf, -0.14 * s, 0.86 * s, -0.08 * s));
    g.position.set(x, 0, z);
    return g;
  }

  /** Rechnerschrank einer Zone: Leuchtband zeigt, ob der Rechner Messwerte liefert. */
  function rack(pal) {
    const g = new THREE.Group();
    g.add(box(0.7, 1.5, 0.7, mat(pal.rack, { roughness: 0.5, metalness: 0.3 }), 0, 0.75, 0));
    for (let i = 0; i < 4; i++) g.add(box(0.56, 0.02, 0.02, mat(pal.metal), 0, 0.35 + i * 0.3, 0.36, false));
    const led = box(0.5, 0.05, 0.02, new THREE.MeshStandardMaterial({ color: pal.off, emissive: pal.off, emissiveIntensity: 0 }), 0, 1.38, 0.36, false);
    g.add(led);
    const top = new THREE.Object3D();
    top.position.set(0, 1.5, 0);
    g.add(top);
    const sign = new THREE.Object3D();
    sign.position.set(0, 1.75, 0);
    g.add(sign);
    return { g, led, top, sign };
  }

  function desk(pal) {
    const g = new THREE.Group();
    g.add(box(1.9, 0.06, 0.95, mat(pal.wood, { roughness: 0.6 }), 0, 0.75, 0));
    g.add(box(0.05, 0.72, 0.85, mat(pal.metal, { metalness: 0.4 }), -0.88, 0.36, 0));
    g.add(box(0.05, 0.72, 0.85, mat(pal.metal, { metalness: 0.4 }), 0.88, 0.36, 0));
    g.add(box(0.5, 0.5, 0.75, mat(pal.woodDark), 0.58, 0.47, 0));                 // Schubladen
    g.add(box(0.42, 0.02, 0.02, mat(pal.metal), 0.58, 0.58, 0.385, false));
    g.add(box(0.42, 0.02, 0.02, mat(pal.metal), 0.58, 0.38, 0.385, false));
    g.add(box(0.26, 0.02, 0.2, mat(pal.device), 0, 0.79, -0.25));                 // Monitorfuß
    g.add(box(0.05, 0.26, 0.04, mat(pal.device), 0, 0.92, -0.28));
    g.add(box(1.0, 0.6, 0.045, mat(pal.device), 0, 1.3, -0.27));
    g.add(box(0.5, 0.02, 0.17, mat(pal.device), -0.05, 0.79, 0.2, false));        // Tastatur
    g.add(cyl(0.045, 0.04, 0.1, mat(pal.mug), -0.68, 0.83, 0.18, 14));            // Tasse
    return g;
  }

  function chair(pal) {
    const g = new THREE.Group(), m = mat(pal.chair);
    g.add(box(0.5, 0.08, 0.5, m, 0, 0.47, 0));
    g.add(box(0.48, 0.55, 0.07, m, 0, 0.8, 0.25));
    g.add(cyl(0.03, 0.03, 0.4, mat(pal.metal, { metalness: 0.5 }), 0, 0.25, 0, 10));
    g.add(cyl(0.26, 0.28, 0.04, mat(pal.metal, { metalness: 0.5 }), 0, 0.04, 0));
    return g;
  }

  function figure(pal, color) {
    const g = new THREE.Group(), cloth = mat(color, { roughness: 0.7 }), skin = mat(pal.skin, { roughness: 0.6 });
    g.add(mesh(new THREE.CapsuleGeometry(0.19, 0.36, 6, 16), cloth, 0, 0.36, 0));
    g.add(mesh(new THREE.SphereGeometry(0.16, 22, 16), skin, 0, 0.86, 0));
    const arms = [-1, 1].map((side) => {
      const pivot = new THREE.Group();
      pivot.position.set(side * 0.24, 0.55, 0);
      pivot.add(mesh(new THREE.CapsuleGeometry(0.055, 0.3, 4, 10), cloth, 0, -0.18, 0));
      pivot.add(mesh(new THREE.SphereGeometry(0.06, 10, 8), skin, 0, -0.38, 0));
      g.add(pivot);
      return pivot;
    });
    const legs = new THREE.Group();   // nur stehend sichtbar
    for (const side of [-1, 1]) legs.add(mesh(new THREE.CapsuleGeometry(0.075, 0.36, 4, 10), mat(pal.chair), side * 0.09, -0.24, 0));
    g.add(legs);
    return { g, arms, legs };
  }

  function buildSeat(agent, slot, pal) {
    const g = new THREE.Group();
    g.userData.agentId = agent.id;
    g.add(desk(pal));
    const screen = mesh(new THREE.PlaneGeometry(0.92, 0.52),
      new THREE.MeshStandardMaterial({ color: pal.screenOff, emissive: pal.screenOff }), 0, 1.3, -0.245, false);
    g.add(screen);
    const glow = new THREE.PointLight(0xffffff, 0, 2.2, 2);
    glow.position.set(0, 1.25, 0.15);
    g.add(glow);
    const ch = chair(pal);
    g.add(ch);
    const fig = figure(pal, pal.agents[slot] || pal.chair);    // ab dem neunten Agenten neutral
    g.add(fig.g);
    const ring = mesh(new THREE.RingGeometry(0.52, 0.62, 48),
      new THREE.MeshBasicMaterial({ color: pal.state.offline, transparent: true, opacity: 0.9, side: THREE.DoubleSide }),
      0, 0.012, 0.85, false);
    ring.rotation.x = -Math.PI / 2;
    ring.receiveShadow = false;
    g.add(ring);
    const marks = { waiting: badgeSprite("?", pal.state.waiting), error: badgeSprite("!", pal.state.error) };
    for (const m of Object.values(marks)) { m.visible = false; g.add(m); }
    const anchor = new THREE.Object3D();
    anchor.position.set(0, 2.05, 0.4);
    g.add(anchor);
    const label = document.createElement("button");
    label.type = "button";
    label.className = "office-label";
    label.addEventListener("click", (e) => { e.stopPropagation(); onSelect(agent.id); });
    layer.append(label);
    const pose = { x: 0, z: 0.85, lean: 0, chairZ: 0.85 };
    return { g, fig, ch, screen, glow, ring, marks, anchor, label, pal, state: null, pose, cur: { ...pose }, phase: Math.random() * 6 };
  }

  function applyState(s, state) {
    const pal = s.pal, col = new THREE.Color(pal.state[state] || pal.state.offline);
    s.state = state;
    const lit = { working: 1.5, idle: 0.5, waiting: 0.9, error: 1.0, offline: 0 }[state] ?? 0;
    const dim = state === "idle" ? 0.25 : 1;
    const sc = (lit ? new THREE.Color(state === "idle" ? pal.state.working : pal.state[state]) : new THREE.Color(pal.screenOff)).multiplyScalar(dim);
    const working = state === "working", m = s.screen.material;
    m.map = working ? code.tex : null;
    m.emissiveMap = working ? code.tex : null;
    m.color.copy(working ? new THREE.Color(0xffffff) : sc);
    m.emissive.copy(working ? new THREE.Color(0xffffff) : sc);
    m.emissiveIntensity = working ? 1.1 : lit || 1;
    m.needsUpdate = true;
    s.glow.color.copy(sc);
    s.glow.intensity = state === "working" ? 1.6 : state === "error" || state === "waiting" ? 0.8 : 0;
    s.ring.material.color.copy(col);
    s.ring.material.opacity = state === "offline" ? 0.35 : 0.9;
    s.fig.g.visible = state !== "offline" && state !== "unknown";
    s.fig.legs.visible = state === "waiting";
    s.marks.waiting.visible = state === "waiting";
    s.marks.error.visible = state === "error";
    s.pose = {
      working: { x: 0, z: 0.8, lean: -0.1, chairZ: 0.85 },
      idle: { x: 0, z: 1.0, lean: 0.3, chairZ: 1.02 },
      waiting: { x: 1.3, z: 0.75, lean: 0, chairZ: 1.15 },
      error: { x: 0, z: 0.85, lean: 0.05, chairZ: 0.85 },
      offline: { x: 0, z: 0.85, lean: 0, chairZ: 0.6 },
    }[state] || s.pose;
  }

  function pin(el, anchor) { layer.append(el); pinned.push({ el, anchor }); }

  // ---- Raum und Anordnung --------------------------------------------------------
  function layout(agents, nodes) {
    for (const s of seats.values()) s.label.remove();
    for (const p of pinned) p.el.remove();
    dispose(root);          // GPU-Speicher der alten Szene freigeben
    root.clear();
    seats = new Map();
    zones = new Map();
    pinned = [];
    clearLinks();
    const pal = palette();
    hemi.intensity = pal.dark ? 1.5 : 1.2;
    sun.intensity = pal.dark ? 2.2 : 2.5;

    const slot = new Map([...agents].sort((a, b) => a.created_ts - b.created_ts).map((a, i) => [a.id, i]));
    const groups = new Map(nodes.map((n) => [n.id, { name: n.name, list: [] }]));
    for (const a of agents) {
      const k = a.node || "";
      if (!groups.has(k)) groups.set(k, { name: k || "ohne Rechner", list: [] });
      groups.get(k).list.push(a);
    }
    let x0 = 0, z0 = 0, rowDepth = 0, maxX = 0, zi = 0;
    for (const [node, grp] of groups) {
      const places = Math.max(1, grp.list.length);
      const cols = Math.min(MAX_COLS, places), rows = Math.ceil(places / MAX_COLS);
      const w = cols * DESK_DX + 0.8, d = rows * DESK_DZ + 0.6;
      if (x0 > 0 && x0 + w > ROW_WIDTH) { x0 = 0; z0 += rowDepth + ZONE_GAP; rowDepth = 0; }
      const tint = new THREE.Color(pal.agents[zi++ % 8]).lerp(new THREE.Color(pal.floor), pal.dark ? 0.72 : 0.72);
      const rug = box(w, 0.03, d, mat(tint, { roughness: 1 }), x0 + w / 2, 0.015, z0 + d / 2, false);   // Teppich der Zone
      root.add(rug);
      const rk = rack(pal);
      rk.g.position.set(x0 + w - 0.55, 0, z0 + 0.5);
      rk.g.userData.nodeId = node;
      root.add(rk.g);
      const board = document.createElement("button");
      board.type = "button";
      board.className = "office-board";
      board.addEventListener("click", (e) => { e.stopPropagation(); onSelectNode(node); });
      pin(board, rk.sign);
      zones.set(node, { id: node, name: grp.name, rug, tint, rack: rk, board, pal, status: null });
      const at = (i) => [x0 + 0.4 + DESK_DX / 2 + (i % MAX_COLS) * DESK_DX, z0 + 1.0 + Math.floor(i / MAX_COLS) * DESK_DZ];
      grp.list.forEach((a, i) => {
        const s = buildSeat(a, slot.get(a.id), pal);
        const [x, z] = at(i);
        s.g.position.set(x, 0, z);
        root.add(s.g);
        seats.set(a.id, s);
      });
      x0 += w + ZONE_GAP;
      maxX = Math.max(maxX, x0 - ZONE_GAP);
      rowDepth = Math.max(rowDepth, d);
    }
    const W = Math.max(maxX, 6), D = Math.max(z0 + rowDepth, 5), M = 1.8;
    // Boden, zwei Rückwände mit Sockelleiste und Fenstern
    root.add(box(W + 2 * M, 0.2, D + 2 * M, mat(pal.floor, { roughness: 0.95 }), W / 2, -0.1, D / 2, false));
    const wall = mat(pal.wall, { roughness: 1 }), trim = mat(pal.trim);
    root.add(box(W + 2 * M, WALL_H, 0.16, wall, W / 2, WALL_H / 2, -M - 0.08, false));
    root.add(box(0.16, WALL_H, D + 2 * M, wall, -M - 0.08, WALL_H / 2, D / 2, false));
    root.add(box(W + 2 * M, 0.12, 0.04, trim, W / 2, 0.06, -M + 0.02, false));
    root.add(box(0.04, 0.12, D + 2 * M, trim, -M + 0.02, 0.06, D / 2, false));
    const glass = new THREE.MeshStandardMaterial({ color: pal.glass, emissive: pal.glass, emissiveIntensity: pal.dark ? 0.25 : 0.5, roughness: 0.2 });
    for (let x = 1.5; x < W - 0.5; x += 3.4) {
      root.add(box(1.9, 1.25, 0.05, trim, x, 1.75, -M + 0.01, false));
      root.add(box(1.7, 1.05, 0.06, glass, x, 1.75, -M + 0.02, false));
    }
    root.add(plant(pal, -M + 0.6, -M + 0.6, 1.5), plant(pal, W + M - 0.7, -M + 0.6, 1.2), plant(pal, -M + 0.6, D + M - 0.8, 1.2));

    sun.position.set(W / 2 + 7, 13, D / 2 + 9);
    sun.target.position.set(W / 2, 0, D / 2);
    const r = Math.max(W, D) / 2 + M + 3, sc = sun.shadow.camera;
    sc.left = -r; sc.right = r; sc.top = r; sc.bottom = -r; sc.near = 1; sc.far = 60;
    sc.updateProjectionMatrix();
    home.target.set(W / 2, 0.7, D / 2);
    home.radius = Math.max(9, Math.max(W, D) * 1.15 + 8);
    resetView(false);
  }

  function resetView(smooth = true) {
    view.theta = home.theta; view.phi = home.phi; view.radius = home.radius; view.target.copy(home.target);
    if (!smooth) { cam.theta = view.theta; cam.phi = view.phi; cam.radius = view.radius; cam.target.copy(view.target); }
    kick();
  }

  /** Erreichbarkeit eines Rechners laut Server (Sammler oder Prometheus); Leistungszustand und Messstelle stehen getrennt auf der Tafel. */
  const nodeStatus = (n) => ({ reachable: "online", unreachable: "offline" }[n?.reachability?.state] || "unknown");

  function applyNode(z, n) {
    const status = nodeStatus(n), pal = z.pal;
    z.board.replaceChildren(...makeBoard(n || { id: z.id, name: z.name }, status).childNodes);
    z.board.dataset.status = status;
    if (z.status === status) return;
    z.status = status;
    const led = z.rack.led.material, col = new THREE.Color(status === "online" ? pal.state.idle : pal.off);
    led.color.copy(col);
    led.emissive.copy(col);
    led.emissiveIntensity = status === "online" ? 1.6 : 0;
    // ausgeschalteter Rechner: Teppich entfärbt, damit die Zone als inaktiv erkennbar ist
    z.rug.material.color.copy(status === "offline" ? new THREE.Color(pal.off) : z.tint);
  }

  function clearLinks() {
    for (const l of links.values()) { dispose(l.g); linkGroup.remove(l.g); }
    links = new Map();
  }

  /** Verbindung vom Arbeitsplatz zum Rechner, der gerade für den Agenten rechnet. */
  function syncLinks(inference) {
    const wanted = new Map();
    for (const i of inference || []) if (seats.has(i.agent_id) && zones.has(i.node)) wanted.set(i.request_id, i);
    for (const [id, l] of links) if (!wanted.has(id)) { dispose(l.g); linkGroup.remove(l.g); links.delete(id); }
    for (const [id, i] of wanted) {
      if (links.has(id)) continue;
      const seat = seats.get(i.agent_id), z = zones.get(i.node);
      const a = seat.g.position.clone().add(new THREE.Vector3(0, 1.62, -0.27));
      const b = z.rack.top.getWorldPosition(new THREE.Vector3());
      const mid = a.clone().lerp(b, 0.5);
      mid.y = Math.max(a.y, b.y) + 0.8 + a.distanceTo(b) * 0.12;
      const curve = new THREE.QuadraticBezierCurve3(a, mid, b), color = seat.pal.state.working;
      const g = new THREE.Group();
      g.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints(curve.getPoints(40)),
        new THREE.LineBasicMaterial({ color, transparent: true, opacity: 0.55 })));
      const dots = [0, 1, 2].map((k) => {
        const m = new THREE.Mesh(new THREE.SphereGeometry(0.07, 12, 10), new THREE.MeshBasicMaterial({ color }));
        m.position.copy(curve.getPoint(k / 3));
        g.add(m);
        return m;
      });
      linkGroup.add(g);
      links.set(id, { g, curve, dots });
    }
  }

  function update(agents, nodes, inference) {
    const key = agents.map((a) => `${a.id}@${a.node || ""}`).join("|") + "#" + (nodes || []).map((n) => n.id).join(",") + "#" + isDark();
    if (key !== layoutKey) { layoutKey = key; layout(agents, nodes || []); }
    for (const a of agents) {
      const s = seats.get(a.id);
      if (!s) continue;
      if (s.state !== a.state) applyState(s, a.state);
      s.label.replaceChildren(...makeLabel(a).childNodes);
      s.size = null;
      s.label.setAttribute("aria-label", `${a.name}: Arbeitsplatz`);
    }
    const byId = new Map((nodes || []).map((n) => [n.id, n]));
    for (const z of zones.values()) applyNode(z, byId.get(z.id));
    syncLinks(inference);
    if (selected && !seats.has(selected)) { selected = null; onSelect(null); }
    kick();
  }

  // ---- Darstellung ---------------------------------------------------------------
  function project(anchor) {
    const v = anchor.getWorldPosition(new THREE.Vector3()).project(camera);
    return { x: ((v.x + 1) / 2) * container.clientWidth, y: ((1 - v.y) / 2) * container.clientHeight, visible: v.z >= -1 && v.z < 1 };
  }
  /** Schilder für Arbeitsplätze und Schränke gemeinsam kollisionsfrei platzieren. */
  function placeLabels() {
    const items = [];
    for (const s of seats.values()) {
      const p = project(s.anchor);
      if (!s.size) s.size = { w: s.label.offsetWidth, h: s.label.offsetHeight };
      items.push({ el: s.label, p, w: s.size.w, h: s.size.h });
    }
    for (const { el, anchor } of pinned) items.push({ el, p: project(anchor), w: el.offsetWidth, h: el.offsetHeight });
    items.sort((a, b) => b.p.y - a.p.y);
    const placed = [];
    for (const it of items) {
      const { x, y, visible } = it.p;
      it.el.style.visibility = visible && x >= 0 && y >= 0 && x <= container.clientWidth && y <= container.clientHeight ? "visible" : "hidden";
      if (it.el.style.visibility === "hidden") continue;
      it.x = Math.max(2, Math.min(container.clientWidth - it.w - 2, x - it.w / 2));
      it.y = y - it.h;
      for (let pass = 0; pass < 8; pass++) {
        const hit = placed.find((o) => it.x < o.x + o.w + 4 && it.x + it.w + 4 > o.x && it.y < o.y + o.h + 3 && it.y + it.h + 3 > o.y);
        if (!hit) break;
        it.y = hit.y - it.h - 3;
      }
      placed.push(it);
      it.el.style.transform = `translate(${it.x.toFixed(1)}px, ${Math.max(2, it.y).toFixed(1)}px)`;
    }
  }

  function frame(t) {
    const dt = Math.min(0.1, (t - lastT) / 1000 || 0.016);
    lastT = t;
    const still = reduceMotion(), k = still ? 1 : 1 - Math.exp(-dt * 7);
    let moving = false;
    for (const key of ["theta", "phi", "radius"]) {
      if (Math.abs(view[key] - cam[key]) > 1e-4) { cam[key] = lerp(cam[key], view[key], k); moving = true; }
    }
    if (cam.target.distanceTo(view.target) > 1e-4) { cam.target.lerp(view.target, k); moving = true; }
    for (const [id, s] of seats) {
      const p = t / 1000 + s.phase, c = s.cur, q = s.pose;
      if (Math.abs(c.x - q.x) + Math.abs(c.z - q.z) + Math.abs(c.lean - q.lean) + Math.abs(c.chairZ - q.chairZ) > 1e-3) {
        c.x = lerp(c.x, q.x, k); c.z = lerp(c.z, q.z, k); c.lean = lerp(c.lean, q.lean, k); c.chairZ = lerp(c.chairZ, q.chairZ, k);
        moving = true;
      }
      const anim = running && !still;
      let bob = 0, turn = 0, armL = 1.15, armR = 1.15;   // positive Drehung: Arme nach vorn zum Tisch
      if (s.state === "working" && anim) { armL += Math.sin(p * 11) * 0.12; armR += Math.sin(p * 11 + 1.6) * 0.12; bob = Math.sin(p * 2.2) * 0.008; }
      if (s.state === "idle") { armL = armR = 0.25; if (anim) bob = Math.sin(p * 1.4) * 0.01; }
      if (s.state === "waiting") { armL = 0.1; armR = 0.1; if (anim) turn = Math.sin(p * 1.1) * 0.55; }
      if (s.state === "error") { armL = armR = 2.6; if (anim) turn = Math.sin(p * 5) * 0.18; }
      s.fig.g.position.set(c.x, 0.5 + bob, c.z);
      s.fig.g.rotation.set(c.lean, turn, 0);
      s.fig.arms[0].rotation.x = armL;
      s.fig.arms[1].rotation.x = armR;
      s.ch.position.z = c.chairZ;
      for (const m of Object.values(s.marks)) m.position.set(c.x, 1.85 + (anim ? Math.sin(p * 3) * 0.05 : 0), c.z);
      const pulse = anim && (s.state === "working" || s.state === "error") ? 0.75 + Math.sin(p * (s.state === "error" ? 7 : 3)) * 0.2 : null;
      if (pulse !== null) s.ring.material.opacity = pulse;
      const grow = id === selected ? 1.3 : id === hovered ? 1.14 : 1;
      s.ring.scale.setScalar(lerp(s.ring.scale.x, grow, k));
      s.ring.position.x = c.x; s.ring.position.z = c.z;
    }
    if (links.size && running && !still) {
      for (const l of links.values()) l.dots.forEach((m, k) => m.position.copy(l.curve.getPoint((t / 1400 + k / 3) % 1)));
      dirty = true;
    }
    if (running && !still && t - codeT > 80) {
      codeT = t;
      if ([...seats.values()].some((s) => s.state === "working")) code.draw(1.5);
    }
    if (dirty || moving || (running && !still)) {
      const radius = cam.radius / Math.min(1, camera.aspect);
      camera.position.set(cam.target.x + radius * Math.sin(cam.phi) * Math.sin(cam.theta),
        cam.target.y + radius * Math.cos(cam.phi), cam.target.z + radius * Math.sin(cam.phi) * Math.cos(cam.theta));
      camera.lookAt(cam.target);
      camera.updateMatrixWorld();
      renderer.render(scene, camera);
      placeLabels();
      dirty = false;
    }
    if ((running && !still) || moving) raf = requestAnimationFrame(frame);
    else raf = 0;
  }
  function kick() { dirty = true; if (!raf) raf = requestAnimationFrame(frame); }

  function resize() {
    const w = container.clientWidth, h = container.clientHeight;
    if (!w || !h) return;
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    kick();
  }
  const observer = new ResizeObserver(resize);
  observer.observe(container);

  // ---- Bedienung -----------------------------------------------------------------
  const ray = new THREE.Raycaster(), el = renderer.domElement;
  function pick(e) {
    const r = el.getBoundingClientRect();
    ray.setFromCamera(new THREE.Vector2(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1), camera);
    for (const hit of ray.intersectObjects(root.children, true)) {
      for (let o = hit.object; o; o = o.parent) {
        if (o.userData.agentId) return { agent: o.userData.agentId };
        if (o.userData.nodeId !== undefined) return { node: o.userData.nodeId };
      }
    }
    return null;
  }
  let drag = null;
  el.addEventListener("pointerdown", (e) => { drag = { x: e.clientX, y: e.clientY, moved: 0 }; el.setPointerCapture(e.pointerId); });
  el.addEventListener("pointermove", (e) => {
    if (drag) {
      const dx = e.clientX - drag.x, dy = e.clientY - drag.y;
      drag.moved += Math.abs(dx) + Math.abs(dy);
      view.theta -= dx * 0.006;
      view.phi = Math.min(1.42, Math.max(0.35, view.phi - dy * 0.004));
      drag.x = e.clientX; drag.y = e.clientY;
      kick();
    } else {
      const hit = pick(e), id = hit?.agent || null;
      el.style.cursor = hit ? "pointer" : "grab";
      if (id !== hovered) { hovered = id; kick(); }
    }
  });
  el.addEventListener("pointerup", (e) => {
    const click = drag && drag.moved < 6;
    drag = null;
    if (!click) return;
    const hit = pick(e);
    if (hit?.node !== undefined) onSelectNode(hit.node); else onSelect(hit?.agent || null);
  });
  el.addEventListener("pointercancel", () => { drag = null; });
  el.addEventListener("wheel", (e) => {
    e.preventDefault();
    view.radius = Math.min(70, Math.max(4.5, view.radius * (1 + Math.sign(e.deltaY) * 0.1)));
    kick();
  }, { passive: false });

  return {
    update,
    resetView,
    start() { if (!running) { running = true; resize(); kick(); } },
    destroy() {
      running = false;
      cancelAnimationFrame(raf);
      observer.disconnect();
      clearLinks();
      dispose(root);
      code.tex.dispose();
      sun.shadow.dispose();
      renderer.dispose();
      renderer.forceContextLoss();
      el.remove();
      layer.remove();
    },
    /** Fährt die Kamera an den Schrank eines Rechners. */
    focusNode(id) {
      const z = zones.get(id);
      if (!z) return;
      selected = null;
      const p = z.rack.g.position;
      view.target.set(p.x - 1.2, 0.9, p.z + 1.2);
      view.radius = Math.min(view.radius, 12);
      kick();
    },
    /** Markiert einen Agenten und fährt die Kamera an seinen Platz; ohne Kennung zurück zur Übersicht. */
    select(id) {
      const was = selected;
      selected = id && seats.has(id) ? id : null;
      if (selected) {
        const g = seats.get(selected).g;
        view.target.set(g.position.x, 0.9, g.position.z + 0.4);
        view.radius = Math.min(view.radius, 10);
      } else if (was || !id) {
        view.target.copy(home.target);
        view.radius = home.radius;
      }
      kick();
    },
  };
}
