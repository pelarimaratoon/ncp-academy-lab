// Dashboard: one clear next step, progress at a glance, the five days, and the lab status.
import { esc, icon, fmtHours, pct, $ } from '../util.js';
import { store } from '../store.js';
import { course, overall, nextStep, moduleStats } from '../course.js';
import { getLabStatus } from '../api.js';

function heroArt() {
  const spines = [[175, 38], [345, 38]];
  const leaves = [[65, 142], [195, 142], [325, 142], [455, 142]];
  const g = [];
  spines.forEach(([sx, sy], si) => leaves.forEach(([lx, ly], li) => {
    const on = (si + li) % 2 === 0;
    g.push(`<line x1="${sx}" y1="${sy + 17}" x2="${lx}" y2="${ly - 17}" class="${on ? 'lnk up' : ''}" stroke="${on ? 'var(--accent)' : 'var(--line2)'}" stroke-width="2" fill="none"/>`);
  }));
  leaves.forEach(([lx, ly]) => {
    for (let k = 0; k < 3; k += 1) g.push(`<line x1="${lx}" y1="${ly + 17}" x2="${lx - 30 + k * 30}" y2="${ly + 78}" stroke="var(--line2)" stroke-width="1.5"/>`);
  });
  spines.forEach(([sx, sy]) => g.push(`<rect x="${sx - 46}" y="${sy - 17}" width="92" height="34" rx="10" fill="var(--panel2)" stroke="var(--accent-line)"/><text x="${sx}" y="${sy + 5}" text-anchor="middle" font-size="13" font-weight="600" fill="var(--ink)" font-family="var(--mono)">spine</text>`));
  leaves.forEach(([lx, ly], i) => {
    g.push(`<rect x="${lx - 40}" y="${ly - 17}" width="80" height="34" rx="10" fill="var(--panel2)" stroke="var(--line2)"/><text x="${lx}" y="${ly + 5}" text-anchor="middle" font-size="12" font-weight="600" fill="var(--ink2)" font-family="var(--mono)">leaf${i + 1}</text>`);
    for (let k = 0; k < 3; k += 1) g.push(`<rect x="${lx - 43 + k * 30}" y="${ly + 78}" width="26" height="26" rx="6" fill="${(i + k) % 3 === 0 ? 'var(--accent)' : 'var(--panel2)'}" stroke="var(--line2)"/>`);
  });
  g.push('<text x="260" y="262" text-anchor="middle" font-size="11" fill="var(--faint)" font-family="var(--mono)">GPU node  ·  8 rail  ·  fat tree</text>');
  return `<svg viewBox="0 0 520 275" role="img" aria-label="Illustration of a leaf-spine fabric with GPU nodes">${g.join('')}</svg>`;
}

export default async function home() {
  const C = course();
  const o = overall();
  const nx = nextStep();
  const started = store.s && (Object.keys(store.s.read).length || Object.keys(store.s.quiz).length);
  let cta;
  if (nx) cta = `<a class="btn primary" href="${nx.href}">${started ? 'Continue' : 'Start learning'}: ${esc(nx.unit.title)} ${icon('arrow', 16)}</a>`;
  else cta = '<a class="btn primary" href="#/exam">All units complete. Try the practice exam</a>';
  const nxLine = nx ? `<span class="chip">${esc(nx.unit.moduleLabel)} · ${esc(nx.label.toLowerCase())}</span>` : '';
  const mods = C.modules.map((m) => {
    const s = moduleStats(m);
    return `<a class="card mcard hover" href="#/path?m=${m.id}"><div class="lab">${esc(m.label)} · L${m.level}</div><h3>${esc(m.title)}</h3><p>${esc(m.summary)}</p>
      <div class="bar"><i style="width:${pct(s.mastered, s.n)}%"></i></div><div class="meta"><span>${s.mastered}/${s.n} units complete</span><span>${fmtHours(s.minutes)}</span></div></a>`;
  }).join('');
  return {
    title: 'Home',
    html: `<div class="page">
      <section class="hero"><div>
        <div class="eyebrow">NCP HGX · GPU cluster administration</div>
        <h1>Master the fabric and operations of NCP HGX clusters, <em>step by step</em>.</h1>
        <p class="lead">Five days of NCP material turned into a structured learning path: read the theory, practice in a Docker lab on your laptop, then test yourself with a quiz. No physical switches, no GPUs.</p>
        <div class="row">${cta}<a class="btn" href="#/path">View the learning path</a></div>
        <div class="row" style="margin-top:14px">${nxLine}</div>
      </div><div class="hero-art">${heroArt()}</div></section>

      <div class="section-h"><h2>How learning works here</h2></div>
      <div class="grid g3 how">
        <div class="card"><h3>${icon('book', 18)} Theory</h3><p>Read one unit (20 to 40 minutes): objectives, concepts, how it works, key commands, common mistakes, summary.</p></div>
        <div class="card"><h3>${icon('flask', 18)} Practice</h3><p>Work in the Docker lab: try it yourself, look at the solution if you get stuck, then Verify checks your result automatically.</p></div>
        <div class="card"><h3>${icon('check', 18)} Quiz</h3><p>Scenario questions with an explanation for every option. A unit is complete when you have read the theory and passed the quiz with 70%.</p></div>
      </div>

      <div class="section-h"><h2>Your progress</h2><a href="#/progress">Details</a></div>
      <div class="grid g4">
        <div class="card tile"><div class="k">Units complete</div><div class="v">${o.mastered}/${o.units}</div><div class="s">read and quiz passed</div><div class="bar"><i style="width:${pct(o.mastered, o.units)}%"></i></div></div>
        <div class="card tile"><div class="k">Exercises done</div><div class="v">${o.practiceDone}/${o.practiceTotal}</div><div class="s">marked as done</div><div class="bar"><i style="width:${pct(o.practiceDone, o.practiceTotal)}%"></i></div></div>
        <div class="card tile"><div class="k">Average quiz score</div><div class="v">${o.quizN ? `${o.avgQuiz}%` : '-'}</div><div class="s">${o.quizN} quizzes taken</div></div>
        <div class="card tile"><div class="k">Study streak</div><div class="v">${store.streak()} <span style="font-size:15px;font-weight:600" class="muted">days</span></div><div class="s">study a little every day</div></div>
      </div>

      <div class="section-h"><h2>Learning path</h2><a href="#/path">All units</a></div>
      <div class="grid g3">${mods}</div>

      <div class="section-h"><h2>Your Docker lab</h2></div>
      <div class="card pad"><div class="row"><div class="grow"><b>Theory and quizzes do not need a lab.</b> Practice needs running containers. Start them from the Live lab page (one click) or with <code>make up</code>.</div><a class="btn" href="#/lab">${icon('server', 16)} Open the live lab</a></div>
        <div class="row" id="labrow" style="margin-top:12px"><span class="chip">checking…</span></div></div>
    </div>`,
    mount() {
      const paint = (s) => {
        const row = $('#labrow');
        if (!row) return;
        if (!s.docker) { row.innerHTML = '<span class="chip"><span class="dot bad"></span> Docker is not running</span>'; return; }
        const chip = (n, v) => `<span class="chip"><span class="dot ${v.total && v.running === v.total ? 'ok' : v.running ? 'warn' : ''}"></span> ${n}: ${v.running}/${v.total}</span>`;
        row.innerHTML = `${chip('bootcamp', s.bootcamp)}${chip('rail-fabric (uc1)', s.uc1)}${chip('InfiniBand sim', s.ib)}`;
      };
      getLabStatus().then(paint).catch(() => { const row = $('#labrow'); if (row) row.innerHTML = '<span class="chip">server unreachable</span>'; });
      return null;
    },
  };
}
