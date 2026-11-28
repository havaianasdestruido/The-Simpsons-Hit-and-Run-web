#!/usr/bin/env node
// tests/test_loader.mjs — valida o loader e a baseline sem precisar de Emscripten
// Roda em Node: node tests/test_loader.mjs
import { readFileSync, existsSync, statSync } from 'fs';
import { join, dirname } from 'path';
import { fileURLToPath } from 'url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const root = join(__dirname, '..');

let ok = true;
function assert(cond, msg) {
  if (!cond) { console.error(`[FAIL] ${msg}`); ok = false; }
  else console.log(`[OK] ${msg}`);
}

// 1. Arquivos obrigatórios da PHASE 01 existem
assert(existsSync(join(root, 'CMakeLists.txt')), 'CMakeLists.txt presente');
assert(existsSync(join(root, 'CMakePresets.json')), 'CMakePresets.json presente');
assert(existsSync(join(root, 'cmake/ToolchainEmscripten.cmake')), 'cmake/ToolchainEmscripten.cmake presente');
assert(existsSync(join(root, 'cmake/Flags.cmake')), 'cmake/Flags.cmake presente');
assert(existsSync(join(root, 'emsdk_version.txt')), 'emsdk_version.txt presente');
assert(existsSync(join(root, '.github/workflows/build.yml')), '.github/workflows/build.yml presente');
assert(existsSync(join(root, 'index.html')), 'index.html presente');
assert(existsSync(join(root, 'public/index.html')), 'public/index.html presente');
assert(existsSync(join(root, 'public/loader.js')), 'public/loader.js presente');
assert(existsSync(join(root, 'public/coi-serviceworker.js')), 'public/coi-serviceworker.js presente');
assert(existsSync(join(root, 'src/web/main.cpp')), 'src/web/main.cpp presente');
assert(existsSync(join(root, 'src/web/platform.cpp')), 'src/web/platform.cpp presente');

// 2. Flags base definidas no CMake
const flags = readFileSync(join(root, 'cmake/Flags.cmake'), 'utf8');
assert(flags.includes('-sWASM=1'), 'Flags contém -sWASM=1');
assert(flags.includes('-sALLOW_MEMORY_GROWTH=1'), 'Flags contém ALLOW_MEMORY_GROWTH');
assert(flags.includes('USE_WEBGPU'), 'Flags menciona WebGPU');
assert(flags.includes('-pthread'), 'Flags menciona pthreads');
assert(flags.includes('PTHREAD_POOL_SIZE'), 'Flags define PTHREAD_POOL_SIZE');
assert(flags.includes('ASYNCIFY'), 'Flags documenta ASYNCIFY (preferir main_loop)');

// 3. CMakeLists menciona cada lib engine
const cmake = readFileSync(join(root, 'CMakeLists.txt'), 'utf8');
for (const lib of ['radcore','pure3d','sim','scrooby','choreo','poser','radsound','radmusic','radmovie','radscript']) {
  assert(cmake.includes(lib), `CMakeLists menciona lib ${lib}`);
}
assert(cmake.includes('SHAR_WASM'), 'CMakeLists tem opção SHAR_WASM');
assert(cmake.includes('wasm32'), 'CMakeLists comenta decisão wasm32');

// 4. Emscripten version fixada
const ver = readFileSync(join(root, 'emsdk_version.txt'), 'utf8').trim().split('\n').pop().trim();
assert(/^\d+\.\d+\.\d+$/.test(ver), `emsdk_version.txt é versão semântica (${ver})`);
console.log(`[INFO] emsdk fixado em ${ver}`);

// 5. index.html requisitos
const html = readFileSync(join(root, 'index.html'), 'utf8');
assert(html.includes('<canvas'), 'index.html contém canvas');
assert(html.includes('coi-serviceworker.js'), 'index.html carrega coi-serviceworker');
assert(html.includes('loader.js'), 'index.html carrega loader.js');
assert(!html.includes('<nav') && !html.includes('<header'), 'index.html sem UI extra (canvas fullscreen)');

// 6. loader.js
const loader = readFileSync(join(root, 'public/loader.js'), 'utf8');
assert(loader.includes('crossOriginIsolated'), 'loader.js verifica crossOriginIsolated');
assert(loader.includes('shar.js'), 'loader.js referencia shar.js');
assert(loader.includes('showDirectoryPicker') || loader.includes('PHASE 03'), 'loader.js menciona PHASE 03 (File System Access)');

// 7. Workflow
const wf = readFileSync(join(root, '.github/workflows/build.yml'), 'utf8');
assert(wf.includes('emsdk') || wf.includes('emscripten'), 'workflow instala emsdk');
assert(wf.includes('cache'), 'workflow usa cache');
assert(wf.includes('upload-artifact') || wf.includes('artifact'), 'workflow publica artefato');
assert(wf.includes('node') || wf.includes('Node'), 'workflow roda testes em Node');

// 8. COOP/COEP service worker
const sw = readFileSync(join(root, 'public/coi-serviceworker.js'), 'utf8');
assert(sw.includes('Cross-Origin-Embedder-Policy'), 'coi-serviceworker injeta COEP');
assert(sw.includes('Cross-Origin-Opener-Policy'), 'coi-serviceworker injeta COOP');

// 9. main.cpp critério de saída
const main = readFileSync(join(root, 'src/web/main.cpp'), 'utf8');
assert(main.includes('main()'), 'main.cpp define main');
assert(main.includes('emscripten_set_main_loop'), 'main.cpp usa emscripten_set_main_loop (PHASE 02)');
assert(main.includes('SharedArrayBuffer') || main.includes('crossOriginIsolated') || main.includes('WebPlatform'), 'main.cpp diagnostica ambiente WASM');

if (!ok) {
  console.error('\n[RESULT] FAIL — alguns checks da PHASE 01 falharam');
  process.exit(1);
}
console.log('\n[RESULT] PASS — loader PHASE 01 validado (sem Emscripten necessário)');
