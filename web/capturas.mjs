// Capturas de la landing y la ficha, siempre desde la demo inventada.
// Necesita el portfolio servido en http://127.0.0.1:8019 (node scripts/serve-local.mjs con PORT=8019).
import { createRequire } from 'node:module';
import { spawnSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const { chromium } = createRequire(new URL('../../caudal/package.json', import.meta.url))('playwright-core');
const M = fileURLToPath(new URL('../../portfolio/proyecto/trasvase/media/', import.meta.url));
const T = fs.mkdtempSync(path.join(os.tmpdir(), 'tra-'));
const nav = await chromium.launch({ channel: 'msedge' });
const pagina = async (w, h, dpr) => {
  const p = await nav.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: dpr });
  p.on('pageerror', (e) => console.log('ERROR', e.message));
  await p.goto('http://127.0.0.1:8019/proyecto/trasvase/demo/');
  await p.waitForTimeout(1800);
  return p;
};
const guarda = async (p, n, ancho, jpg, clip) => {
  const f = path.join(T, `${n}.png`);
  await p.screenshot({ path: f, ...(clip ? { clip } : {}) });
  const r = spawnSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', f, '-vf', `scale=${ancho}:-2:flags=lanczos`, ...(jpg ? ['-q:v', '3'] : ['-quality', '88']), path.join(M, n + (jpg ? '.jpg' : '.webp'))]);
  if (r.status) throw new Error(String(r.stderr));
};
const W = 1296, H = 810;
const ir = async (p, y) => { await p.mouse.click(60, y); await p.waitForTimeout(500); };
await Promise.all([
  (async () => { const p = await pagina(W, H, 2); await guarda(p, 'discos', 2160); })(),
  (async () => { const p = await pagina(W, H, 2); await ir(p, 118); await p.mouse.click(330, 111); await p.waitForTimeout(700); await guarda(p, 'espacio', 2160); await guarda(p, 'espacio-movil', 1200, false, { x: 256, y: 12, width: 830, height: 408 }); })(),
  (async () => { const p = await pagina(W, H, 2); await ir(p, 152); await p.mouse.click(1216, 47); await p.waitForTimeout(9000); await guarda(p, 'comparar', 2160); await guarda(p, 'comparar-movil', 1200, false, { x: 256, y: 318, width: 1016, height: 400 }); })(),
  (async () => {
    const p = await pagina(W, H, 2); await ir(p, 220);
    await p.mouse.click(1176, 47); await p.waitForTimeout(500);
    await p.mouse.click(450, 150); await p.keyboard.type('C:\\Usuarios\\Lucía\\Vídeos'); await p.waitForTimeout(400);
    await guarda(p, 'mudar', 2160);
  })(),
  (async () => {
    const p = await pagina(W, H, 2); await ir(p, 254);
    await p.mouse.click(1000, 275); await p.waitForTimeout(400); await p.mouse.click(345, 542); await p.waitForTimeout(600);
    await guarda(p, 'clonar', 2160); await guarda(p, 'clonar-movil', 1200, false, { x: 262, y: 440, width: 440, height: 140 });
  })(),
  (async () => { const p = await pagina(1200, 630, 1); await ir(p, 152); await p.mouse.click(1120, 47); await p.waitForTimeout(4200); await guarda(p, 'og', 1200, true); })(),
]);
await nav.close();
console.log(fs.readdirSync(M).join(' '));
