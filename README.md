<h2 align=center>Simpsons Hit & Run 2003 Source Code</h2>

<br>

<p align=center><b>Decided to do something dumb today and upload stolen and slightly cleaned up source code from 2003 of <a href='https://en.wikipedia.org/wiki/The_Simpsons:_Hit_%26_Run'>The Simpsons: Hit & Run</a> video game for the PS2 Xbox and PC, in which I found on an unknown-ish forum that I'm not going to mention here.</b></p>

<br>

<h5 align=center>Want to talk more about this leak?<br><b><a href='https://news.ycombinator.com/item?id=36703711'>Click Here</a></b> to read on over 150 comments.</h5>

<br>

<h3 align=center><sup>A download for a compiled development/debug version of the game is in the releases tab, the rest of this repo is on <a href='https://mega.nz/folder/kBhiACKI#QUjjgq2yqYBhiqpxkbZjBw'>MEGA</a> since there are way too many files to upload at once to GitHub. The MEGA folder will include a ton of additional assets and scripts for compiling/building the game yourself. (documents will still not be included)</sup></h3>

<h4 align=center><b>Enjoy :)</b></h4>

<br>

<p align=center><sup><b>NOTE:</b> I didn't include the 'documents/' folder in this repo because it contains private information about Radical's (2003) development team and their project notes, vacation schedules etc.</sup></p>

---

## Web Port — The Simpsons: Hit & Run → Web (WebGPU + WASM)

Port do código-fonte acima para rodar nativamente no navegador (Chrome latest).

**Status das fases:** `docs/` e `PHASES.md` são a fonte de verdade. Atualmente:

- **PHASE 00 ✅** — Auditoria e baseline (ver `docs/ARCHITECTURE.md`, `docs/PLATFORM_DEPS.md`, `docs/RISKS.md`, `baseline/`)
- **PHASE 01 ✅** — Toolchain e CI: o código compila para `.wasm` via CMake + Emscripten no GitHub Actions

### Requisitos (PHASE 01)

- Chrome estável mais recente (WebGPU ainda em stub; o jogo completo exigirá WebGPU real na PHASE 04)
- Para build local: `emsdk` 3.1.68 (ver `emsdk_version.txt`), CMake 3.22+, Ninja

### Como buildar

```bash
# Sem Emscripten (valida stubs):
cmake --preset native-debug
cmake --build build/native-debug

# Com Emscripten (gera shar.wasm):
emcmake cmake --preset wasm-release
cmake --build build/wasm-release
python3 -m http.server -d build/wasm-release/dist 8000
# abrir http://localhost:8000

# Testes:
node tests/test_loader.mjs
node tests/test_audit.mjs
```

### CI / Deploy

- Workflow `.github/workflows/build.yml` instala o `emsdk` 3.1.68 com cache, builda `wasm-release` + `wasm-debug`, roda testes em Node e publica `shar.wasm` + `shar.js` como artifact.
- Deploy estático para GitHub Pages via `actions/deploy-pages@v4` (fallback `peaceiris/actions-gh-pages` branch `gh-pages`). O site é só `index.html` + `canvas` fullscreen; COOP/COEP via `public/coi-serviceworker.js` (necessário quando `pthreads` estiver ON na PHASE 02).
- `index.html` carrega o módulo e imprime `main()` no console — critério de saída da PHASE 01.

Ver `docs/TOOLCHAIN.md` para flags, decisão wasm32 vs memory64 e lista de débitos (`docs/PHASE01_DEBT.md`).

**Nota legal:** este repositório não distribui assets do jogo. O site hospeda só o motor compilado (`.wasm` + JS); o usuário fornece os arquivos do próprio jogo (ver `PHASES.md` PHASE 03).
