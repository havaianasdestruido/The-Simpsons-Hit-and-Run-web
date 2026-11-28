// loader.js na raiz — re-exporta public/loader.js para compatibilidade com Pages
// Algumas configs de Pages servem a raiz; manter este shim evita 404.
export { loadShar } from './public/loader.js';
