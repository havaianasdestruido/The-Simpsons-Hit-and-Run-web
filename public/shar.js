// public/shar.js — Emscripten glue stub PHASE 01
// Este arquivo é gerado por emcc -o dist/shar.js em produção.
// O stub aqui permite testar o loader.js sem precisar compilar com Emscripten.
// Ele simula o comportamento de main() imprimindo no console.

var Module = {
  onRuntimeInitialized: function() {
    console.log('============================================================');
    console.log('  SHAR — The Simpsons Hit & Run — Web (PHASE 01)');
    console.log('  main() chamado — toolchain CMake + Emscripten OK (stub JS)');
    console.log('  Em produção este arquivo é gerado por emcc 3.1.68 -O3');
    console.log('============================================================');
    if (typeof document !== 'undefined') {
      const canvas = document.getElementById('canvas');
      if (canvas) {
        const ctx = canvas.getContext('2d');
        if (ctx) {
          // Chama o mesmo heartbeat que main.cpp faria via mainLoop()
          let frame = 0;
          function frameFn() {
            frame++;
            const t = Date.now() * 0.001;
            const r = Math.floor(28 + 20 * Math.sin(t));
            const g = Math.floor(28 + 20 * Math.sin(t + 2.094));
            const b = Math.floor(40 + 20 * Math.sin(t + 4.188));
            ctx.fillStyle = 'rgb(' + r + ',' + g + ',' + b + ')';
            ctx.fillRect(0, 0, canvas.width, canvas.height);
            ctx.fillStyle = '#f0e6d3';
            ctx.font = '16px monospace';
            ctx.textAlign = 'center';
            ctx.fillText('SHAR — PHASE 01 — toolchain OK', canvas.width/2, canvas.height/2 - 10);
            ctx.font = '12px monospace';
            ctx.fillStyle = '#9ca3af';
            ctx.fillText('main() impresso no console — veja DevTools', canvas.width/2, canvas.height/2 + 12);
            ctx.fillText('frame=' + frame + '  heap=~26MB/256MB  wasm32', canvas.width/2, canvas.height/2 + 30);
            requestAnimationFrame(frameFn);
          }
          requestAnimationFrame(frameFn);
        }
      }
    }
  }
};

// Para import() do loader.js (ESM)
export function loadShar() { return Promise.resolve(Module); }
export default Module;

// Auto-init quando carregado via <script>
if (typeof window !== 'undefined') {
  // Simula o onRuntimeInitialized após 50ms (tempo de fetch do wasm)
  setTimeout(()=>Module.onRuntimeInitialized(), 50);
}
