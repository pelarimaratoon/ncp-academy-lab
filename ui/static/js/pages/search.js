// Global search (Ctrl/Cmd+K or "/"): units, practice items, glossary terms and commands.
import { esc, $, icon, pad3 } from '../util.js';
import { getSearch } from '../api.js';
import { ucMap } from '../course.js';

const KIND = { unit: 'UNIT', uc: 'PRACTICE', term: 'TERM', cmd: 'COMMAND' };
let index = null;

async function build() {
  if (index) return index;
  const [base, ucs] = await Promise.all([getSearch().catch(() => []), ucMap().catch(() => ({ items: [] }))]);
  index = base.concat(ucs.items.map((i) => ({ k: 'uc', id: String(i.id), title: i.title, sub: `UC-${pad3(i.id)} · ${i.area}`, text: `${i.area} ${i.kind}`, url: `#/practice/${i.id}` })));
  index.forEach((it) => { it._t = it.title.toLowerCase(); it._x = (it.text || '').toLowerCase(); });
  return index;
}

function score(it, toks) {
  let s = 0;
  for (const t of toks) {
    if (it._t.includes(t)) s += it._t.startsWith(t) ? 6 : 4;
    else if (it._x.includes(t)) s += 1;
    else return 0;
  }
  return s + (it.k === 'unit' ? 1 : 0);
}

export async function openSearch() {
  const root = $('#modal-root');
  if (root.firstChild) return;
  root.innerHTML = `<div class="modal" role="dialog" aria-modal="true" aria-label="Search"><div class="modal-box"><input type="search" id="q" placeholder="Search units, practice, terms, commands…" autocomplete="off" aria-label="Keywords"><div class="sr-list" id="sr"></div></div></div>`;
  const close = () => { root.innerHTML = ''; document.removeEventListener('keydown', onKey, true); };
  let results = [];
  let cur = 0;
  let idx = [];
  const q = $('#q');
  q.focus(); // focus right away: keys typed while the index is still loading must not be lost
  const paint = () => {
    const sr = $('#sr');
    if (!sr) return; // the dialog was closed while the index was loading
    const val = q.value.trim().toLowerCase();
    const toks = val.split(/\s+/).filter(Boolean);
    results = toks.length ? idx.map((it) => [score(it, toks), it]).filter((x) => x[0] > 0).sort((a, b) => b[0] - a[0]).slice(0, 14).map((x) => x[1]) : [];
    cur = 0;
    sr.innerHTML = results.length
      ? results.map((r, i) => `<a class="sr-item${i === 0 ? ' on' : ''}" href="${esc(r.url)}" data-i="${i}"><span class="k">${KIND[r.k] || ''}</span><span><span class="t">${esc(r.title)}</span><small>${esc(r.sub || '')}</small></span></a>`).join('')
      : `<div class="empty">${toks.length ? 'No results.' : `${icon('search', 18)}<br>Type to search. Examples: <code>pkey</code>, <code>bgp unnumbered</code>, <code>MIG</code>.`}</div>`;
  };
  const onKey = (e) => {
    if (e.key === 'Escape') { e.preventDefault(); close(); return; }
    if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
      e.preventDefault();
      cur = Math.max(0, Math.min(results.length - 1, cur + (e.key === 'ArrowDown' ? 1 : -1)));
      document.querySelectorAll('.sr-item').forEach((el, i) => { el.classList.toggle('on', i === cur); if (i === cur) el.scrollIntoView({ block: 'nearest' }); });
    }
    if (e.key === 'Enter' && results[cur]) { e.preventDefault(); location.hash = results[cur].url; close(); }
  };
  document.addEventListener('keydown', onKey, true);
  q.addEventListener('input', paint);
  root.firstChild.addEventListener('mousedown', (e) => { if (e.target.classList.contains('modal')) close(); });
  $('#sr').addEventListener('click', () => setTimeout(close, 0));
  paint();
  idx = await build();
  paint(); // repaint with whatever was typed while the index loaded
}
