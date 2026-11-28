// Tiny hash router. A page handler returns { title, html, mount(view) -> cleanup? }.
import { esc } from './util.js';

const routes = [];
let view = null;
let cleanup = null;
let token = 0;
const hooks = [];

export function route(pattern, handler) {
  const keys = [];
  const re = new RegExp(`^${pattern.replace(/:(\w+)/g, (_, k) => { keys.push(k); return '([^/?]+)'; })}/?$`);
  routes.push({ re, keys, handler });
}

export const onRoute = (fn) => hooks.push(fn);

export function current() {
  const h = location.hash.replace(/^#/, '') || '/';
  const [path, qs] = h.split('?');
  return { path, query: Object.fromEntries(new URLSearchParams(qs || '')) };
}

export const go = (hash) => { location.hash = hash; };

async function render() {
  const { path, query } = current();
  const mine = ++token;
  if (cleanup) { try { cleanup(); } catch (e) { /* ignore */ } cleanup = null; }
  hooks.forEach((fn) => fn(path));
  view.innerHTML = '<div class="page"><div class="skeleton" style="width:46%;height:30px"></div><div class="skeleton"></div><div class="skeleton" style="width:82%"></div><div class="skeleton" style="width:64%"></div></div>';
  let handler = null;
  let params = {};
  for (const r of routes) {
    const m = path.match(r.re);
    if (m) { handler = r.handler; r.keys.forEach((k, i) => { params[k] = decodeURIComponent(m[i + 1]); }); break; }
  }
  try {
    const page = handler ? await handler(params, query) : { title: 'Not found', html: '<div class="page narrow"><div class="empty"><h2>Page not found</h2><p><a href="#/">Back to home</a></p></div></div>' };
    if (mine !== token) return;
    view.innerHTML = page.html;
    document.title = `${page.title ? `${page.title} · ` : ''}NCP Academy`;
    cleanup = (page.mount && page.mount(view, query)) || null;
    window.scrollTo(0, 0);
    document.getElementById('main-content').focus({ preventScroll: true });
  } catch (e) {
    if (mine !== token) return;
    view.innerHTML = `<div class="page narrow"><div class="card pad"><h2>Something went wrong</h2><p class="muted">${esc(e.message || e)}</p><p><a href="#/">Back to home</a></p></div></div>`;
    console.error(e);
  }
}

export function start(el) {
  view = el;
  window.addEventListener('hashchange', render);
  render();
}
export const rerender = () => render();
