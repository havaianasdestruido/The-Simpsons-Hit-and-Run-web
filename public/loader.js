// public/loader.js — loader da PHASE 01
// - COOP/COEP via service worker (coi-serviceworker.js)
// - Seleção de assets (placeholder para PHASE 03)
// - Carregamento do shar.wasm + console log de main()
// O critério de saída da PHASE 01 é: "index.html carrega o módulo e imprime main() no console"

export async function loadShar({ canvas, onReady, onError } = {}) {
  console.log('[loader] SHAR loader — PHASE 01');

  // 1. Verifica COOP/COEP / SharedArrayBuffer (só necessário quando pthreads ON)
  const isolated = typeof crossOriginIsolated !== 'undefined' ? crossOriginIsolated : false;
  console.log(`[loader] crossOriginIsolated=${isolated}  threads=${typeof SharedArrayBuffer !== 'undefined' ? 'SharedArrayBuffer OK' : 'sem SharedArrayBuffer'}`);

  if (!isolated) {
    console.log('[loader] Sem isolamento COOP/COEP — esperado na PHASE 01 sem pthreads (ver docs/TOOLCHAIN.md §4)');
    console.log('[loader] Se pthreads for habilitado, o coi-serviceworker.js deve ativar o isolamento após reload.');
  }

  // 2. Placeholder PHASE 03: seleção de assets
  // Na PHASE 03 este loader pedirá ao usuário a pasta do jogo via showDirectoryPicker
  // e persistirá o handle no OPFS/IndexedDB.  Por enquanto, só loga.
  const params = new URLSearchParams(location.search);
  if (params.has('skipmovie')) {
    console.log('[loader] ?skipmovie presente — será repassado ao jogo na PHASE 06');
  }

  // 3. Canvas setup (ver também main.cpp resize handler)
  const canvasEl = canvas || document.getElementById('canvas');
  if (!canvasEl) throw new Error('canvas não encontrado');
  console.log(`[loader] canvas ${canvasEl.width}x${canvasEl.height}`);

  // 4. Carrega o módulo Emscripten (shar.js → shar.wasm)
  // O shar.js é gerado por emcc -o dist/shar.js; ele chama Module._main internamente.
  console.log('[loader] Importando ./shar.js ...');

  // Cache-busting em dev: o CI publica com hash no nome quando houver versioning
  const sharUrl = './shar.js';
  let SharModule;
  try {
    SharModule = await import(sharUrl);
  } catch (e) {
    // Fallback: tenta carregar como script clássico (algumas versões do emcc geram UMD)
    console.warn('[loader] import(shar.js) falhou, tentando script tag fallback:', e.message);
    await new Promise((resolve, reject) => {
      const s = document.createElement('script');
      s.src = sharUrl;
      s.onload = resolve;
      s.onerror = reject;
      document.head.appendChild(s);
    });
    SharModule = window.Module || window.SharModule;
  }

  if (!SharModule) {
    throw new Error('shar.js não exportou módulo — verifique o build (emcc -o shar.js)');
  }

  console.log('[loader] shar.js carregado — aguardando runtimeInitialized (main() será chamado pelo Emscripten)');

  // 5. Hook: quando o runtime estiver pronto, main() já foi chamado e imprimiu no console
  // O main.cpp registra emscripten_set_main_loop, que começa a desenhar no canvas.
  if (SharModule && typeof SharModule.then === 'function') {
    // ESM wrapper que retorna Promise
    await SharModule;
    console.log('[loader] shar.wasm runtime pronto — main() já deve ter imprimido no console');
  } else if (typeof Module !== 'undefined' && Module.onRuntimeInitialized) {
    console.log('[loader] Module.onRuntimeInitialized — main() iminente');
  }

  // Marca build info no fallback (útil se o WASM nunca carregar, mas o JS sim)
  const buildEl = document.getElementById('build-info');
  if (buildEl) {
    buildEl.textContent = `shar.wasm + shar.js — ${new Date().toISOString().slice(0,10)} — PHASE 01`;
  }

  if (onReady) onReady();
  console.log('[loader] Pronto — veja o log de main() acima.  Próxima fase: PHASE 02 (radcore)');
  return SharModule;
}
