// Foliage for the procedural tree tier. A bough has three intersecting,
// pitched fans, so it keeps its volume as the skater circles it. One cutout
// atlas for the whole town, no camera-facing updates or alpha sorting.
import * as THREE from 'three';

const CELL = 256;
const SIZE = CELL * 2;

// Ink forks, masses of shadow, then broken, sunlit daubs. Leave openings
// between the outer sprays so sky and distant branches can show through.
export function paintBough(ctx, seed) {
  let state = seed;
  const rnd = () => ((state = (Math.imul(state, 1664525) + 1013904223) >>> 0) / 4294967296);
  const ink = '#303831';
  const colours = ['#344540', '#485c50', '#61735b', '#7e895e', '#a09963', '#c4ab72', '#ead295'];
  function dab(x, y, w, h, colour) {
    ctx.fillStyle = colour;
    ctx.beginPath();
    ctx.ellipse(x, y, w, h, rnd() * 1.3 - 0.78, 0, Math.PI * 2);
    ctx.fill();
  }
  function fork(x, y, dx, dy, weight, depth) {
    const tipX = x + dx, tipY = y + dy;
    ctx.lineWidth = weight;
    ctx.beginPath();
    ctx.moveTo(x, y);
    ctx.lineTo(x + dx * 0.6 + rnd() * 6 - 3, y + dy * 0.5);
    ctx.lineTo(tipX, tipY);
    ctx.stroke();
    if (!depth) return;
    for (const side of [-1, 1]) {
      fork(tipX, tipY, dx * 0.42 + side * (9 + 15 * rnd()), dy * (0.42 + rnd() * 0.32), weight * 0.56, depth - 1);
    }
  }
  ctx.strokeStyle = ink;
  for (let i = -2; i <= 2; i++) fork(128, 239, i * 23, -67 + Math.abs(i) * 9, 4.8, 2);
  const sprays = [];
  for (let i = 0; i < 52; i++) {
    const a = (i * 2.39996) + rnd() * 0.35, r = Math.sqrt((i + 1) / 52);
    const x = 128 + Math.cos(a) * r * 90;
    const y = 122 + Math.sin(a) * r * 78 - 0.1 * (x - 128);
    const size = 15 + 9 * rnd() - r * 4;
    sprays.push({ x, y, size, value: Math.floor(0.55 + (194 - y) / 76 + rnd() * 1.7) });
    dab(x, y, size * 1.14, size * 0.83, ink);
  }
  for (const {x, y, size, value} of sprays) {
    for (let j = 0; j < 32; j++) {
      const dx = (rnd() - 0.5) * size * 2.3;
      const dy = (rnd() - 0.5) * size * 1.8;
      const radius = 2 + rnd() * 7;
      const k = value + Math.floor(rnd() * 1.8 - dy / size - 0.4);
      dab(x + dx, y + dy, radius, radius * 0.56, colours[Math.max(0, k)]);
    }
    for (let j = 0; j < 45; j++) {
      const dx = (rnd() - 0.5) * size * 2.65, dy = (rnd() - 0.5) * size * 2.35;
      const k = dy < -size * 0.5 ? value + 2 : value;
      dab(x + dx, y + dy, 0.6 + rnd() * 2.7, 0.5 + rnd() * 1.25, rnd() < 0.26 ? ink : colours[k]);
    }
  }
}

export function canopyMaterial(fog) {
  if (typeof document === 'undefined') return null;
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = SIZE;
  const ctx = canvas.getContext('2d');
  if (!ctx) return null;
  for (let i = 0; i < 3; i++) {
    ctx.save();
    ctx.translate((i % 2) * CELL, (i >> 1) * CELL);
    paintBough(ctx, 1295 + 57 * i);
    ctx.restore();
  }
  // Last cell is white so bark keeps its vertex colour in the same batch.
  ctx.fillStyle = '#fff';
  ctx.fillRect(CELL, CELL, CELL, CELL);
  const map = new THREE.CanvasTexture(canvas);
  map.colorSpace = THREE.SRGBColorSpace;
  const mat = new THREE.MeshLambertMaterial({
    map, vertexColors: true, fog: true, side: THREE.DoubleSide, alphaTest: 0.42,
  });
  mat.name = 'Turner Lindsey foliage';
  mat.onBeforeCompile = shader => {
    // Sample the same linear air colour the weather controller animates.
    // Transmitted sky light keeps backlit leaves off black. A cool veil
    // separates the nearest crowns from the next row before terrain fog.
    shader.uniforms.uLeafAir = { value: fog ? fog.color : new THREE.Color(0xe7d5be) };
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', '#include <common>\nuniform vec3 uLeafAir;')
      .replace('#include <opaque_fragment>', `
        float daylight = smoothstep(0.04, 0.52, uLeafAir.r);
        vec3 bounce = mix(vec3(0.11, 0.21, 0.32), vec3(0.72, 0.79, 0.85), daylight);
        outgoingLight = diffuseColor.rgb * bounce + outgoingLight * (0.21 + daylight * 0.38);
        #ifdef USE_FOG
          float veil = smoothstep(6.0, 100.0, vFogDepth);
          outgoingLight = mix(outgoingLight, uLeafAir * vec3(0.52, 0.71, 0.92), veil * 0.42);
        #endif
        #include <opaque_fragment>`);
  };
  return mat;
}

// Six triangles per bough, down from eight on the solid octahedron.
export function bough(x, y, z, r, tint, height = 0.82) {
  const pos = [], uv = [], rgb = [];
  const hue = new THREE.Color(tint);
  const offset = x * 1.8 + y * 0.71 + z;
  for (let i = 0; i < 3; i++) {
    const angle = offset + i * Math.PI / 3;
    const pitch = i === 2 ? -0.81 : 0.24 + 0.28 * i;
    const c = Math.cos(angle), s = Math.sin(angle);
    for (const corner of [0, 1, 2, 0, 2, 3]) {
      const u = corner === 1 || corner === 2 ? 1 : 0, v = corner > 1 ? 1 : 0;
      const dx = (u - 0.5) * 2.65 * r, dy = (v - 0.5) * height * 2.6 * r;
      const dz = dy * Math.sin(pitch);
      pos.push(x + c * dx - s * dz, y + dy * Math.cos(pitch), z + s * dx + c * dz);
      uv.push(((i % 2) + u) * 0.5, ((1 - (i >> 1)) + v) * 0.5);
      // Recover the relative tints of the old cluster colours. Instance
      // colour still supplies per-tree variation.
      const light = 0.49 + v * 0.49;
      rgb.push(light * hue.r * 9, light * hue.g * 6, light * hue.b * 15);
    }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  geo.setAttribute('color', new THREE.Float32BufferAttribute(rgb, 3));
  geo.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2));
  geo.userData.bough = true;
  geo.computeVertexNormals();
  return geo;
}

// Phones skip shadow maps. Stamp the nearby real trees into a small top
// view only when the overgrowth set recentres. The road samples it towards
// the live sun, so a patch of light stays put as the camera turns.
export function createRoadShade() {
  if (typeof document === 'undefined') return null;
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = 512;
  const ctx = canvas.getContext('2d');
  if (!ctx) return null;
  const texture = new THREE.CanvasTexture(canvas);
  texture.flipY = false;
  const origin = new THREE.Vector2();
  const light = new THREE.Vector3();
  const span = 192;
  const pixels = canvas.width / span;
  function rebuild(x, y, mature, saplings, atlas) {
    const ox = Math.round(x * pixels) - canvas.width / 2;
    const oy = Math.round(y * pixels) - canvas.height / 2;
    origin.set(ox / pixels, oy / pixels);
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    function stamp(items, radius, opacity) {
      ctx.globalAlpha = opacity;
      for (const t of items) {
        const cx = t.x * pixels - ox, cy = t.y * pixels - oy;
        const r = pixels * radius * (0.92 + t.scaleR * 0.56);
        if (cx < -r || cy < -r || cx > canvas.width + r || cy > canvas.height + r) continue;
        ctx.save();
        ctx.translate(cx, cy);
        ctx.rotate(t.yaw);
        ctx.drawImage(atlas, t.tint > 0.5 ? CELL : 0, 0, CELL, CELL, -r, -r, r * 2, r * 2);
        ctx.restore();
      }
    }
    if (atlas) {
      stamp(mature, 6.8, 0.92);
      stamp(saplings, 2.3, 0.64);
    }
    texture.needsUpdate = true;
  }
  function setSun(pos, cover, night) {
    // Scene Z is south, map Y is north. Bound the offset at low sun.
    const k = Math.min(8 / Math.max(1, pos[1]), 21 / Math.max(1, Math.hypot(pos[0], pos[2])));
    light.set(pos[0] * k, -pos[2] * k, (1 - night) * (1 - Math.min(1, cover)));
  }
  function bind(shader) {
    shader.uniforms.uCrownCover = { value: texture };
    shader.uniforms.uCrownOrigin = { value: origin };
    shader.uniforms.uCrownLight = { value: light };
    shader.vertexShader = shader.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec2 vRoadXY;')
      .replace('#include <begin_vertex>', '#include <begin_vertex>\nvRoadXY = vec2(position.x, -position.z);');
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <common>', `#include <common>
        varying vec2 vRoadXY;
        uniform vec2 uCrownOrigin;
        uniform vec3 uCrownLight;
        uniform sampler2D uCrownCover;`)
      .replace('#include <opaque_fragment>', `
        vec2 uvTree = (vRoadXY - uCrownOrigin + uCrownLight.xy) / ${span.toFixed(1)};
        float shade = texture2D(uCrownCover, uvTree).a * uCrownLight.z;
        // Fade by camera distance before the nearest possible tile edge.
        shade *= 1.0 - smoothstep(15.0, 31.0, length(cameraPosition.xz - vec2(vRoadXY.x, -vRoadXY.y)));
        outgoingLight *= 1.0 - shade * vec3(0.63, 0.47, 0.29);
        #include <opaque_fragment>`);
  }
  return { rebuild, setSun, bind };
}
