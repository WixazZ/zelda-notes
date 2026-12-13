// Builds static/map_masks.json: for each map picture (static/maps/*.svg), which parts of it are drawn (ground, water,
// buildings, vegetation), on a 100 x 100 grid of the picture, widened by 2 cells; a row is 25 hex digits. The server uses it to tell a game
// position that falls beside the drawing (an underground room the picture does not show) from one on it.
// A developer tool, run once when the pictures change (needs Node 18+ and Google Chrome / Chromium):
//     node tools/build_map_masks.mjs
import { spawn } from 'node:child_process';
import { readdirSync, readFileSync, writeFileSync, mkdtempSync } from 'node:fs';
import { join, dirname } from 'node:path';
import { tmpdir } from 'node:os';
import { fileURLToPath } from 'node:url';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const MAPS = join(ROOT, 'static', 'maps');
const GRID = 100, GROW = 2;
const KEEP = ['suelo', 'agua', 'edificios', 'vegetacion'];
const chrome = process.env.CHROME || 'google-chrome';
const sleep = ms => new Promise(r => setTimeout(r, ms));

const proc = spawn(chrome, ['--headless=new', '--disable-gpu', '--no-first-run', '--remote-debugging-port=9334',
  '--user-data-dir=' + mkdtempSync(join(tmpdir(), 'zn-masks-')), 'about:blank'], { stdio: 'ignore' });
let ws;
for (let i = 0; i < 60 && !ws; i++) {
  try { const p = (await (await fetch('http://127.0.0.1:9334/json')).json()).find(x => x.type === 'page'); if (p) ws = new WebSocket(p.webSocketDebuggerUrl); } catch {}
  if (!ws) await sleep(250);
}
await new Promise(r => ws.onopen = r);
let id = 0; const pend = {};
ws.onmessage = e => { const m = JSON.parse(e.data); if (m.id && pend[m.id]) { pend[m.id](m); delete pend[m.id]; } };
const call = (method, params) => new Promise(r => { const i = ++id; pend[i] = r; ws.send(JSON.stringify({ id: i, method, params })); });

// in the page: draw the kept layers of one SVG on a canvas and read which grid cells have any opaque pixel
const fn = `async (svgText, keep, grid, grow) => {
  const doc = new DOMParser().parseFromString(svgText, 'image/svg+xml');
  const svg = doc.documentElement;
  for (const el of [...svg.children]) {
    if (el.tagName === 'defs') continue;
    if (!(el.tagName === 'g' && keep.includes(el.id))) el.remove();
  }
  const vb = (svg.getAttribute('viewBox') || '').split(/[ ,]+/).map(Number);
  const W = 1000, H = Math.round(1000 * vb[3] / vb[2]);
  svg.setAttribute('width', W); svg.setAttribute('height', H);
  const url = 'data:image/svg+xml;base64,' + btoa(unescape(encodeURIComponent(new XMLSerializer().serializeToString(svg))));
  const img = new Image(); img.src = url; await img.decode();
  const c = document.createElement('canvas'); c.width = W; c.height = H;
  const g = c.getContext('2d'); g.drawImage(img, 0, 0, W, H);
  const px = g.getImageData(0, 0, W, H).data;
  const on = Array.from({ length: grid }, () => new Array(grid).fill(0));
  for (let y = 0; y < H; y += 2) for (let x = 0; x < W; x += 2)
    if (px[(y * W + x) * 4 + 3] > 40) on[Math.min(grid - 1, Math.floor(y * grid / H))][Math.min(grid - 1, Math.floor(x * grid / W))] = 1;
  const out = on.map(r => r.slice());
  for (let y = 0; y < grid; y++) for (let x = 0; x < grid; x++) if (on[y][x])
    for (let dy = -grow; dy <= grow; dy++) for (let dx = -grow; dx <= grow; dx++) {
      const yy = y + dy, xx = x + dx; if (yy >= 0 && yy < grid && xx >= 0 && xx < grid) out[yy][xx] = 1; }
  return out.map(r => r.join(''));
}`;
const masks = {};
for (const f of readdirSync(MAPS).filter(f => f.endsWith('.svg')).sort()) {
  const text = readFileSync(join(MAPS, f), 'utf8');
  const r = await call('Runtime.evaluate', { expression: `(${fn})(${JSON.stringify(text)}, ${JSON.stringify(KEEP)}, ${GRID}, ${GROW})`,
    awaitPromise: true, returnByValue: true });
  const rows = r.result?.result?.value;
  if (!rows) { console.error('failed:', f, JSON.stringify(r.result).slice(0, 300)); continue; }
  // each row: 100 cells -> 25 hex digits (4 cells a digit, the first cell the highest bit)
  masks['maps/' + f] = rows.map(r => r.match(/.{4}/g).map(b => parseInt(b, 2).toString(16)).join(''));
}
writeFileSync(join(ROOT, 'static', 'map_masks.json'), JSON.stringify({ grid: GRID, grow: GROW, layers: KEEP, masks }));
console.log('masks:', Object.keys(masks).length);
ws.close(); proc.kill();
process.exit(0);
