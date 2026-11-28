/*! coi-serviceworker — COOP/COEP isolation via Service Worker
 *  Baseado em https://github.com/gzuidhof/coi-serviceworker (MIT)
 *  - Em GitHub Pages não é possível configurar headers COOP/COEP,
 *    então este SW intercepta as respostas e injeta os headers necessários
 *    para habilitar SharedArrayBuffer (pthreads).
 *  - Na PHASE 01 pthreads está OFF por padrão, então este SW é opcional.
 *    Quando SHAR_ENABLE_THREADS=ON, o isolamento passa a ser obrigatório.
 *  Atualizado para a PHASE 01: registro automático + log no console.
 */
if (typeof window !== 'undefined') {
  const COOP_COEP_HEADERS = {
    'Cross-Origin-Embedder-Policy': 'require-corp',
    'Cross-Origin-Opener-Policy': 'same-origin',
  };

  let coiModule = {};

  // Se já estiver isolado, não precisa registrar
  if (typeof crossOriginIsolated !== 'undefined' && crossOriginIsolated) {
    console.log('[coi-serviceworker] Já isolado (COOP/COEP OK) — SW não necessário');
  } else if ('serviceWorker' in navigator) {
    // Registra o SW embutido como blob para não precisar de arquivo separado extra
    // O SW real é inline aqui para simplificar o deploy (um único arquivo).
    const swCode = `
      self.addEventListener('install', () => self.skipWaiting());
      self.addEventListener('activate', (e) => e.waitUntil(self.clients.claim()));
      self.addEventListener('fetch', (e) => {
        // Apenas para same-origin; não interfere em CDN externa
        if (e.request.cache === 'only-if-cached' && e.request.mode !== 'same-origin') return;
        e.respondWith((async () => {
          const res = await fetch(e.request);
          // Se a resposta já vier isolada, repassa
          if (res.headers.get('Cross-Origin-Embedder-Policy') || res.headers.get('Cross-Origin-Opener-Policy')) {
            return res;
          }
          // Clona e injeta headers COOP/COEP
          const newHeaders = new Headers(res.headers);
          newHeaders.set('Cross-Origin-Embedder-Policy', 'require-corp');
          newHeaders.set('Cross-Origin-Opener-Policy', 'same-origin');
          return new Response(res.body, { status: res.status, statusText: res.statusText, headers: newHeaders });
        })());
      });
    `;
    const blob = new Blob([swCode], { type: 'text/javascript' });
    const swUrl = URL.createObjectURL(blob);

    navigator.serviceWorker.register(swUrl, { scope: './' }).then((reg) => {
      console.log('[coi-serviceworker] Registrado — scope:', reg.scope);

      // Se o SW ainda não controla a página, precisa de reload na próxima navegação
      if (!navigator.serviceWorker.controller) {
        console.log('[coi-serviceworker] Aguardando ativação — recarregar a página habilitará COOP/COEP');
        // Não força reload automático na PHASE 01 para não atrapalhar debug;
        // o loader.js loga o estado e o usuário pode recarregar manualmente se testar pthreads.
        reg.addEventListener('updatefound', () => {
          console.log('[coi-serviceworker] Update encontrado — nova versão do SW');
        });
      } else {
        console.log('[coi-serviceworker] Controlando a página — COOP/COEP devem estar ativos após reload');
      }

      // Verifica se após registro já está isolado (precisa de reload em alguns browsers)
      if (typeof crossOriginIsolated !== 'undefined' && !crossOriginIsolated) {
        console.log('[coi-serviceworker] Ainda não isolado — recarregue a página para ativar SharedArrayBuffer');
      }
    }).catch((err) => {
      console.warn('[coi-serviceworker] Falha no registro (esperado em file:// ou sem HTTPS):', err.message);
    });

    // Fallback: se o browser não suportar SW, loga
  } else {
    console.log('[coi-serviceworker] Service Workers não suportados — COOP/COEP só via headers do servidor');
  }
}
