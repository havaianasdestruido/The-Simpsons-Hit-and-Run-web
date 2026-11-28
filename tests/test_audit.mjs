#!/usr/bin/env node
// tests/test_audit.mjs - revalida baseline da PHASE 00 em JS
import { existsSync, readdirSync, readFileSync } from 'fs';
import { join, dirname } from 'path';
import { fileURLToPath } from 'url';
const __dirname = dirname(fileURLToPath(import.meta.url));
const root = join(__dirname, '..');
console.log('[test_audit] Revalidando baseline (espelho do audit.py)');
// 1. Heaps: teto Win32 ~26 MB -> wasm32 folga 100x
const srrmem = readFileSync(join(root, 'game/code/memory/srrmemory.cpp'), 'utf8');
const lastWin32Idx = srrmem.lastIndexOf('#elif defined (RAD_WIN32)');
const win32Block = srrmem.slice(lastWin32Idx, lastWin32Idx + 5000);
const heaps = {};
for (const m of win32Block.matchAll(/const float (HS_\w+)\s*=\s*([0-9.]+)f/g)) {
  heaps[m[1]] = parseFloat(m[2]);
}
const topLevel = ['HS_DEFAULT','HS_TEMP','HS_PERSISTENT','HS_MUSIC','HS_AUDIO_PERSISTENT','HS_LEVEL'];
const total = topLevel.reduce((s,k)=>s+(heaps[k]||0),0);
console.log(`[test_audit] Heaps Win32 top-level (sem DEBUG/SPECIAL): ${total.toFixed(2)} MB`);
if (total < 20 || total > 35) { console.error('[FAIL] teto fora do esperado 20-35 MB'); process.exit(1); }
console.log(`[test_audit] Folga wasm32: ${(4096/total).toFixed(0)}x - memory64 desnecessario (R-21)`);
// 2. P3D: ao menos 1700 arquivos em game/build/art/WORK
let p3dCount = 0;
function walkP3D(dir) {
  if (!existsSync(dir)) return;
  for (const e of readdirSync(dir, {withFileTypes:true})) {
    const p = join(dir, e.name);
    if (e.isDirectory()) walkP3D(p);
    else if (e.name.toLowerCase().endsWith('.p3d')) p3dCount++;
  }
}
walkP3D(join(root, 'game/build/art/WORK'));
console.log(`[test_audit] .p3d em WORK: ${p3dCount}`);
if (p3dCount < 1700) { console.error('[FAIL] .p3d < 1700 - baseline quebrada (esperado 1784)'); process.exit(1); }
// 3. .rcf/.rmv ausentes
let rcf=0, rmv=0;
function walkExt(dir, ext) {
  let n=0;
  if (!existsSync(dir)) return 0;
  for (const e of readdirSync(dir, {withFileTypes:true})) {
    const p = join(dir,e.name);
    if (e.isDirectory()) n+=walkExt(p, ext);
    else if (e.name.toLowerCase().endsWith(ext)) n++;
  }
  return n;
}
rcf = walkExt(join(root,'game/build/art'), '.rcf');
rmv = walkExt(join(root,'game'), '.rmv');
console.log(`[test_audit] .rcf=${rcf} .rmv=${rmv} (esperado 0)`);
if (rcf!==0 || rmv!==0) { console.error('[WARN] .rcf/.rmv inesperado'); }
// 4. Win32Platform ainda existe
if (!existsSync(join(root,'game/code/main/win32platform.cpp'))) { console.error('[FAIL] win32platform.cpp ausente'); process.exit(1); }
console.log('[test_audit] win32platform.cpp presente (sera substituido por web/platform em PHASE 02)');
console.log('[test_audit] PASS - baseline revalidada');
