// Practice exam: random questions from every unit's quiz, answers revealed only at the end, scored per module.
// Original practice material written for this course; these are not real certification questions.
import { esc, icon, $, $$ } from '../util.js';
import { getQuizBank } from '../api.js';
import { course } from '../course.js';
import { store } from '../store.js';
import { mountQuiz } from '../quiz.js';

const shuffle = (a) => { const x = a.slice(); for (let i = x.length - 1; i > 0; i -= 1) { const j = Math.floor(Math.random() * (i + 1)); [x[i], x[j]] = [x[j], x[i]]; } return x; };
const mmss = (s) => `${String(Math.floor(s / 60)).padStart(2, '0')}:${String(s % 60).padStart(2, '0')}`;

export default async function exam() {
  const bank = await getQuizBank();
  const C = course();
  const mods = C.modules.filter((m) => bank.some((q) => q.module === m.id));
  const hist = (store.s.exams || []).slice(-5).reverse();
  const histHtml = hist.length ? `<div class="sec-t"><span>Recent attempts</span></div><table class="tbl-mini"><tr><th>Date</th><th>Score</th><th>Questions</th></tr>${hist.map((h) => `<tr><td>${esc(h.at)}</td><td><b>${h.pct}%</b> ${h.pct >= 70 ? '✓' : ''}</td><td>${h.correct}/${h.total}</td></tr>`).join('')}</table>` : '';
  return {
    title: 'Practice exam',
    html: `<div class="page narrow"><div class="page-head"><div class="eyebrow">Self-test</div><h1>Practice exam</h1>
      <p class="lead">Questions are drawn at random from every unit quiz, answers are revealed only at the end, and the score is broken down per module so you can see your weak spots. Question bank: <b>${bank.length}</b> questions. This is original practice material, not real certification questions.</p></div>
      <div id="examroot"><div class="card pad stack">
        <div><b>Number of questions</b><div class="row" style="margin-top:8px" id="ecount">${[10, 20, 30, 40].filter((n) => n <= bank.length || n === 10).map((n) => `<button type="button" class="chip btnish${n === 20 ? ' on' : ''}" data-n="${n}">${n}</button>`).join('')}</div></div>
        <div><b>Modules to include</b><div class="row" style="margin-top:8px" id="emods">${mods.map((m) => `<button type="button" class="chip btnish on" data-m="${m.id}">${esc(m.label)}</button>`).join('')}</div></div>
        <label class="row"><input type="checkbox" id="etimer" checked> Use a timer (about 1.2 minutes per question)</label>
        <div><button class="btn primary" id="estart" type="button">${icon('play', 16)} Start exam</button></div></div>${histHtml}</div></div>`,
    mount(view) {
      let n = 20;
      const sel = new Set(mods.map((m) => m.id));
      let timer = null;
      $('#ecount', view).onclick = (e) => { const b = e.target.closest('[data-n]'); if (!b) return; n = Number(b.dataset.n); $$('#ecount .chip', view).forEach((c) => c.classList.toggle('on', c === b)); };
      $('#emods', view).onclick = (e) => { const b = e.target.closest('[data-m]'); if (!b) return; if (sel.has(b.dataset.m)) sel.delete(b.dataset.m); else sel.add(b.dataset.m); b.classList.toggle('on', sel.has(b.dataset.m)); };
      $('#estart', view).onclick = () => {
        const pool = bank.filter((q) => sel.has(q.module));
        if (pool.length < 4) { $('#estart', view).insertAdjacentHTML('afterend', '<span class="muted" style="margin-left:10px">Select at least one module that has questions.</span>'); return; }
        const label = Object.fromEntries(C.modules.map((m) => [m.id, m.label]));
        const qs = shuffle(pool).slice(0, Math.min(n, pool.length)).map((q) => ({ q: q.q, multi: q.multi, explain: q.explain, tag: label[q.module], options: shuffle(q.options) }));
        const root = $('#examroot', view);
        const useTimer = $('#etimer', view).checked;
        const total = Math.round(qs.length * 72);
        root.innerHTML = `<div class="row" style="margin-bottom:12px"><b>Exam: ${qs.length} questions</b><span class="grow"></span><span class="chip" id="clock">${useTimer ? mmss(total) : 'no timer'}</span></div><div id="eq"></div>`;
        let ctl = null;
        let left = total;
        ctl = mountQuiz($('#eq', root), {
          questions: qs,
          instant: false,
          onFinish: (r) => {
            clearInterval(timer);
            const by = {};
            r.questions.forEach((q, i) => { by[q.tag] = by[q.tag] || [0, 0]; by[q.tag][1] += 1; if (r.answers[i].ok) by[q.tag][0] += 1; });
            store.addExam({ at: new Date().toLocaleDateString('sv-SE'), pct: r.pct, correct: r.correct, total: r.total, modules: by });
          },
          extra: (r) => {
            const by = {};
            r.questions.forEach((q, i) => { by[q.tag] = by[q.tag] || [0, 0]; by[q.tag][1] += 1; if (r.answers[i].ok) by[q.tag][0] += 1; });
            return `<table class="tbl-mini" style="max-width:420px;margin:16px auto 0"><tr><th>Module</th><th>Correct</th><th>Score</th></tr>${Object.entries(by).map(([k, [c, t]]) => `<tr><td>${esc(k)}</td><td>${c}/${t}</td><td><b>${Math.round((100 * c) / t)}%</b></td></tr>`).join('')}</table>`;
          },
          actions: () => '<a class="btn primary" href="#/exam">New exam</a>',
        });
        if (useTimer) {
          timer = setInterval(() => {
            left -= 1;
            const c = $('#clock', root);
            if (c) c.textContent = mmss(Math.max(0, left));
            if (left <= 0) { clearInterval(timer); ctl.finish(); }
          }, 1000);
        }
      };
      return () => clearInterval(timer);
    },
  };
}
