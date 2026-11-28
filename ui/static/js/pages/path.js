// Learning path: every module (day) with its units and three progress pips per unit.
import { esc, fmtHours, pct, fmtMin } from '../util.js';
import { course, status, moduleStats, nextStep } from '../course.js';
import { current } from '../router.js';

function pips(u) {
  const s = status(u);
  const t = `<span class="pip ${s.read ? 'done' : ''}" title="Theory">T${s.read ? ' ✓' : ''}</span>`;
  const p = s.pracTotal ? `<span class="pip ${s.pracDone === s.pracTotal ? 'done' : s.pracDone ? 'part' : ''}" title="Practice">P ${s.pracDone}/${s.pracTotal}</span>` : '';
  const k = `<span class="pip ${s.passed ? 'done' : s.quiz ? 'part' : ''}" title="Quiz">Q${s.quiz ? ` ${s.quiz.best}%` : ''}</span>`;
  return `<span class="pips">${t}${p}${k}</span>`;
}

export default async function path() {
  const C = course();
  const nx = nextStep();
  const total = C.modules.reduce((n, m) => n + m.units.length, 0);
  const mods = C.modules.map((m) => {
    const s = moduleStats(m);
    const rows = m.units.map((u) => {
      const st = status(u);
      return `<a class="urow${nx && nx.unit.id === u.id ? ' next' : ''}" href="#/unit/${u.id}"><span class="unum${st.mastered ? ' done' : ''}">${st.mastered ? '✓' : u.order}</span>
        <div><div class="t">${esc(u.title)}${nx && nx.unit.id === u.id ? ' <span class="chip on" style="margin-left:6px">Continue here</span>' : ''}</div><div class="s">${esc(u.summary)}</div></div>${pips(u)}<span class="umin">${fmtMin(u.minutes)}</span></a>`;
    }).join('');
    return `<section class="card mod" id="mod-${m.id}"><div class="mod-head"><div><div class="eyebrow" style="margin-bottom:2px">${esc(m.label)} · ${esc(m.source)}</div><h2>${esc(m.title)}</h2><p>${esc(m.summary)}</p></div>
      <div class="mod-prog"><div class="bar"><i style="width:${pct(s.mastered, s.n)}%"></i></div>${s.mastered}/${s.n} units complete · ${fmtHours(s.minutes)}</div></div>${rows || '<div class="empty">No units yet.</div>'}</section>`;
  }).join('');
  return {
    title: 'Learning path',
    html: `<div class="page"><div class="page-head"><div class="eyebrow">Curriculum</div><h1>Learning path</h1>
      <p class="lead">${C.modules.length} modules, ${total} units. They follow the NCP training days. Every unit has three steps: <b>Theory</b> (T), <b>Practice</b> (P), <b>Quiz</b> (Q). A unit is complete when you have read the theory and passed the quiz. The “Deep dive” module covers topics beyond the NCP slides.</p></div>${mods}</div>`,
    mount() {
      const m = current().query.m;
      if (m) { const el = document.getElementById(`mod-${m}`); if (el) setTimeout(() => el.scrollIntoView({ behavior: 'smooth', block: 'start' }), 60); }
      return null;
    },
  };
}
