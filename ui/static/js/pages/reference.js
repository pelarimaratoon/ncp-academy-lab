// Reference: command cheat sheet, glossary and spaced-repetition flashcards (SM-2 style).
import { esc, $, $$, debounce, copyText } from '../util.js';
import { getCommands, getGlossary } from '../api.js';
import { unitMeta } from '../course.js';
import { store } from '../store.js';
import { inline } from '../md.js';

const dayNo = () => Math.floor(Date.now() / 864e5);
const unitLink = (id) => { const u = id && unitMeta(id); return u ? `<a href="#/unit/${u.id}" style="font-size:12.5px">Unit: ${esc(u.title)}</a>` : ''; };

function tabs(cur) {
  return `<div class="tabs" style="border-radius:12px;margin-bottom:18px;max-width:460px;border:1px solid var(--line)" role="tablist">${[['commands', 'Commands'], ['glossary', 'Glossary'], ['cards', 'Flashcards']].map(([k, l]) => `<a class="tab${cur === k ? ' on' : ''}" href="#/ref/${k}" role="tab" style="text-align:center;text-decoration:none">${l}</a>`).join('')}</div>`;
}

async function commandsTab(q) {
  const cmds = await getCommands();
  const cats = [...new Set(cmds.map((c) => c.cat))];
  const rows = (f, cat) => cmds.filter((c) => (!cat || c.cat === cat) && (!f || `${c.cmd} ${c.desc} ${c.note || ''} ${c.cat}`.toLowerCase().includes(f))).map((c) => `<div class="card cmd"><div class="row" style="flex-wrap:nowrap"><code class="c grow">${esc(c.cmd)}</code><span class="chip">${esc(c.cat)}</span><button class="btn sm ghost" data-cp="${esc(c.cmd)}" type="button">Copy</button></div><p>${inline(c.desc)}</p>${c.note ? `<div class="note">${inline(c.note)}</div>` : ''}${unitLink(c.unit)}</div>`).join('') || '<div class="empty">No matching commands.</div>';
  return {
    body: `<div class="filters"><input type="search" id="cq" placeholder="Search commands, e.g. bgp, vlan, ibstat…" value="${esc(q || '')}" aria-label="Search commands"><select id="ccat" aria-label="Category"><option value="">All categories</option>${cats.map((c) => `<option>${esc(c)}</option>`).join('')}</select><span class="muted" id="ccount"></span></div><div class="pc-list" id="clist"></div>`,
    mount(view) {
      const paint = () => { const f = $('#cq', view).value.trim().toLowerCase(); const html = rows(f, $('#ccat', view).value); $('#clist', view).innerHTML = html; $('#ccount', view).textContent = `${$$('#clist .cmd', view).length} commands`; };
      $('#cq', view).oninput = debounce(paint, 100);
      $('#ccat', view).onchange = paint;
      $('#clist', view).onclick = (e) => { const b = e.target.closest('[data-cp]'); if (b) copyText(b.dataset.cp); };
      paint();
    },
  };
}

async function glossaryTab(q) {
  const g = (await getGlossary()).slice().sort((a, b) => a.term.localeCompare(b.term));
  const rows = (f) => g.filter((t) => !f || `${t.id} ${t.term} ${t.def} ${(t.aka || []).join(' ')}`.toLowerCase().includes(f)).map((t) => `<div class="card term" id="t-${esc(t.id)}"><b>${esc(t.term)}</b>${(t.aka || []).map((a) => ` <span class="chip">${esc(a)}</span>`).join('')}<p>${inline(t.def)}</p>${unitLink(t.unit)}</div>`).join('') || '<div class="empty">No matching terms.</div>';
  return {
    body: `<div class="filters"><input type="search" id="gq" placeholder="Search terms…" value="${esc(q || '')}" aria-label="Search terms"><span class="muted" id="gcount">${g.length} terms</span></div><div class="grid g2" id="glist"></div>`,
    mount(view) {
      const paint = () => { const f = $('#gq', view).value.trim().toLowerCase(); $('#glist', view).innerHTML = rows(f); $('#gcount', view).textContent = `${$$('#glist .term', view).length} istilah`; };
      $('#gq', view).oninput = debounce(paint, 100);
      paint();
    },
  };
}

async function cardsTab() {
  const g = await getGlossary();
  const today = dayNo();
  const due = g.filter((t) => { const c = store.card(t.id); return c && c.due <= today; });
  const fresh = g.filter((t) => !store.card(t.id)).slice(0, 10);
  return {
    body: '<div id="fc"></div>',
    mount(view) {
      let queue = [...due, ...fresh].sort(() => Math.random() - 0.5);
      let flipped = false;
      const paint = () => {
        const box = $('#fc', view);
        if (!queue.length) {
          const left = g.filter((t) => !store.card(t.id)).length;
          box.innerHTML = `<div class="card pad empty"><h2>Done for today</h2><p>Cards you answer will come back on their review schedule. ${left ? `There are still ${left} new cards. Come back tomorrow for the next 10.` : 'You have studied every card.'}</p></div>`;
          return;
        }
        const t = queue[0];
        box.innerHTML = `<div class="muted" style="text-align:center;margin-bottom:10px">${queue.length} cards left · ${due.length} due, ${fresh.length} new</div>
          <div class="card flash" id="fcard" tabindex="0" role="button" aria-label="Flip card">${flipped ? `<div class="muted" style="font-size:13px">${esc(t.term)}</div><div style="font-size:17px;line-height:1.6">${inline(t.def)}</div>` : `<div class="big">${esc(t.term)}</div><div class="muted">click or press Space to reveal the answer</div>`}</div>
          ${flipped ? '<div class="row" style="justify-content:center;margin-top:16px"><button class="btn" data-q="0" type="button">Again</button><button class="btn" data-q="3" type="button">Hard</button><button class="btn primary" data-q="4" type="button">Good</button><button class="btn" data-q="5" type="button">Easy</button></div>' : ''}`;
        const flip = () => { flipped = true; paint(); };
        if (!flipped) { $('#fcard', view).onclick = flip; $('#fcard', view).onkeydown = (e) => { if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); flip(); } }; }
        $$('[data-q]', box).forEach((b) => {
          b.onclick = () => {
            const qv = Number(b.dataset.q);
            const c = store.card(t.id) || { ease: 2.5, ivl: 0, reps: 0 };
            let { ease, ivl, reps } = c;
            if (qv < 3) { reps = 0; ivl = 1; } else { reps += 1; ivl = reps === 1 ? 1 : reps === 2 ? 3 : Math.round(ivl * ease); ease = Math.max(1.3, ease + (0.1 - (5 - qv) * (0.08 + (5 - qv) * 0.02))); }
            store.saveCard(t.id, { ease, ivl, reps, due: dayNo() + ivl });
            queue = queue.slice(1);
            if (qv < 3) queue.push(t);
            flipped = false;
            paint();
          };
        });
      };
      paint();
    },
  };
}

export async function reference({ tab }, query) {
  const t = ['glossary', 'cards'].includes(tab) ? tab : 'commands';
  const part = await ({ commands: commandsTab, glossary: glossaryTab, cards: cardsTab }[t])(query.q);
  return {
    title: 'Reference',
    html: `<div class="page"><div class="page-head"><div class="eyebrow">Reference</div><h1>Commands, terms and flashcards</h1>
      <p class="lead">A cheat sheet of NVUE/Linux/FRR/InfiniBand commands, a glossary of NCP terms, and flashcards with spaced repetition to help you memorize them.</p></div>${tabs(t)}${part.body}</div>`,
    mount: part.mount,
  };
}
