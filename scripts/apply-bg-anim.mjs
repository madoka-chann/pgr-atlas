#!/usr/bin/env node
/**
 * Match extracted Unity background animation tracks (`bg-anim-tracks.json`)
 * against each level's `.lvl` instance transforms and write `ambient` entries
 * into `public/data/levels.json`.
 *
 * Usage:
 *   node scripts/apply-bg-anim.mjs --tracks bg-anim-tracks.json [--levels public/data/levels.json]
 */
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import zlib from 'node:zlib';
import { LEVELS } from './levels.mjs';
import { MeshoptDecoder as D } from '../src/map/meshopt-js.mjs';

const args = process.argv.slice(2);
const arg = (k, def) => { const i = args.indexOf(k); return i >= 0 && args[i + 1] ? args[i + 1] : def; };

const tracksPath = arg('--tracks', 'bg-anim-tracks.json');
const levelsPath = arg('--levels', 'public/data/levels.json');
const baseUrl = arg('--base', LEVELS + 'l/');
const cacheDir = arg('--cache', path.join(os.tmpdir(), 'pgr-lvl-cache'));
const tol = Number(arg('--tol', '0.15'));
const replace = args.includes('--replace');

await D.ready;
fs.mkdirSync(cacheDir, { recursive: true });

const tracksByScene = JSON.parse(fs.readFileSync(tracksPath, 'utf8'));
const levels = JSON.parse(fs.readFileSync(levelsPath, 'utf8'));

function usedInsts(lv) {
  const s = new Set();
  for (const d of lv.doors || []) {
    for (const i of d.inst || []) s.add(i);
    for (const p of d.parts || []) for (const i of p.inst || []) s.add(i);
  }
  for (const lf of lv.lifts || []) for (const i of lf.inst || []) s.add(i);
  return s;
}

async function loadInstPositions(scene, v) {
  const fn = `${scene}.${v}.lvl`;
  const cached = path.join(cacheDir, fn);
  let gz;
  if (fs.existsSync(cached)) {
    gz = fs.readFileSync(cached);
  } else {
    const r = await fetch(baseUrl + fn);
    if (!r.ok) throw new Error(`HTTP ${r.status} for ${fn}`);
    gz = Buffer.from(await r.arrayBuffer());
    fs.writeFileSync(cached, gz);
  }
  const buf = zlib.gunzipSync(gz);
  const ab = buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.byteLength);
  const n0 = new DataView(ab).getUint32(0, true);
  const L = JSON.parse(new TextDecoder().decode(new Uint8Array(ab, 4, n0)));
  const base = 4 + n0;
  const sx = L.parts.x;
  const out = new Uint8Array(sx.n * sx.st);
  D.decodeVertexBuffer(out, sx.n, sx.st, new Uint8Array(ab, base + sx.o, sx.b));
  const X = new Float32Array(out.buffer);
  const n = L.inst.length / 5;
  const pos = new Float32Array(n * 3);
  for (let i = 0; i < n; i++) {
    pos[i * 3] = X[i * 16 + 9];
    pos[i * 3 + 1] = X[i * 16 + 10];
    pos[i * 3 + 2] = X[i * 16 + 11];
  }
  return { n, pos };
}

const lvlCache = new Map();
let updatedLevels = 0;
let totalGroups = 0;
let totalInsts = 0;

for (const [id, lv] of Object.entries(levels)) {
  const tracks = tracksByScene[lv.scene];
  if (!tracks || !tracks.length) continue;

  const key = `${lv.scene}.${lv.v}`;
  let data = lvlCache.get(key);
  if (!data) {
    try {
      data = await loadInstPositions(lv.scene, lv.v);
      lvlCache.set(key, data);
    } catch (e) {
      console.warn(`[warn] ${id} (${key}): ${e.message}`);
      continue;
    }
  }

  const blocked = usedInsts(lv);
  const claimed = new Set();
  const ambient = [];
  const tol2 = tol * tol;

  for (const tr of tracks) {
    const matched = [];
    for (const [tx, ty, tz] of tr.targets || []) {
      for (let i = 0; i < data.n; i++) {
        if (blocked.has(i) || claimed.has(i)) continue;
        const dx = data.pos[i * 3] - tx;
        const dy = data.pos[i * 3 + 1] - ty;
        const dz = data.pos[i * 3 + 2] - tz;
        if (dx * dx + dy * dy + dz * dz <= tol2) {
          claimed.add(i);
          matched.push(i);
        }
      }
    }
    if (!matched.length) continue;
    matched.sort((a, b) => a - b);
    const entry = { inst: matched, pivot: tr.pivot };
    if (tr.rot) entry.rot = tr.rot;
    if (tr.bob) entry.bob = tr.bob;
    if (tr.sway) entry.sway = tr.sway;
    if (tr.keys) entry.keys = tr.keys;
    if (tr.phase) entry.phase = tr.phase;
    ambient.push(entry);
    totalInsts += matched.length;
  }

  if (ambient.length) {
    const prev = Array.isArray(lv.ambient) ? lv.ambient : [];
    const prevByKey = new Map(prev.map(a => [[...(a.inst || [])].sort((x, y) => x - y).join(','), a]));
    const out = [];
    const kept = new Set();
    for (const entry of ambient) {
      const key = entry.inst.join(',');
      const old = prevByKey.get(key);
      if (old) {
        if (old.box !== undefined) entry.box = old.box;
        if (old.top !== undefined) entry.top = old.top;
        kept.add(key);
      }
      out.push(entry);
    }
    if (!replace) {
      const used = new Set(out.flatMap(a => a.inst));
      for (const old of prev) {
        const key = [...(old.inst || [])].sort((x, y) => x - y).join(',');
        if (kept.has(key) || old.inst.some(i => used.has(i))) continue;
        if (old.box !== undefined || old.manual) out.push(old);
      }
    }
    lv.ambient = out;
    updatedLevels++;
    totalGroups += out.length;
    console.log(`  ${id} (${lv.scene}): ${out.length} groups, ${out.reduce((a, x) => a + x.inst.length, 0)} insts`);
  }
}

fs.writeFileSync(levelsPath, JSON.stringify(levels, null, 2) + '\n', 'utf8');
console.log(`Done: ${updatedLevels} levels updated, ${totalGroups} ambient groups, ${totalInsts} total instances -> ${levelsPath}`);
