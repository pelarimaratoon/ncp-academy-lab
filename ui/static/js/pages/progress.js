// Progress: evidence-based (a unit counts as mastered only when it is read AND its quiz is passed).
import { esc, pct, todayStr, $ } from '../util.js';
import { store } from '../store.js';
import { course, status, moduleStats, overall, units } from '../course.js';

function heat() {
  const act = store.s.activity;
  const end = new Date();
  const days = [];
  for (let i = 18 * 7 - 1; i >= 0; i -= 1) { const d = new Date(end); d.setDate(end.getDate() - i); days.push(d); }
  const pad = days[0].getDay();
  const cells = Array(pad).fill('<i style="background:transparent"></i>');
  days.forEach((d) => { const n = act[todayStr(d)] || 0; cells.push(`<i class="${n >= 6 ? 'a3' : n >= 3 ? 'a2' : n >= 1 ? 'a1' : ''}" title="${todayStr(d)}: ${n} activities"></i>`); });
  return `<div class="heat" aria-label="Activity in the last 18 weeks">${cells.join('')}</div>`;
}

export default async function progress() {
  const C = course();
  const o = overall();
  const redo = units().filter((u) => { const q = store.quiz(u.id); return q && q.best < 70; });
  const unread = units().filter((u) => !store.isRead(u.id)).length;
  const bars = C.modules.map((m) => { const s = moduleStats(m); return `<div class="brow"><span>${esc(m.label)} · ${esc(m.title)}</span><small>${s.mastered}/${s.n}</small><div class="bar"><i style="width:${pct(s.mastered, s.n)}%"></i></div></div>`; }).join('');
  const exams = (store.s.exams || []).slice(-5).reverse();
  return {
    title: 'Progress',
    html: `<div class="page"><div class="page-head"><div class="eyebrow">Analytics</div><h1>Your progress</h1>
      <p class="lead">Evidence-based: a unit counts as complete only when its theory has been read and its quiz passed (70%). All data is stored in this browser; export it for a backup.</p></div>
      <div class="grid g4"><div class="card tile"><div class="k">Units complete</div><div class="v">${pct(o.mastered, o.units)}%</div><div class="s">${o.mastered} of ${o.units} units</div><div class="bar"><i style="width:${pct(o.mastered, o.units)}%"></i></div></div>
        <div class="card tile"><div class="k">Average quiz score</div><div class="v">${o.quizN ? `${o.avgQuiz}%` : '-'}</div><div class="s">best score per unit</div></div>
        <div class="card tile"><div class="k">Exercises done</div><div class="v">${o.practiceDone}/${o.practiceTotal}</div><div class="s">practice items</div></div>
        <div class="card tile"><div class="k">Streak</div><div class="v">${store.streak()}</div><div class="s">days in a row</div></div></div>
      <div class="card pad" style="margin-top:14px"><h3 style="margin-bottom:12px">Activity in the last 18 weeks</h3>${heat()}</div>
      <div class="grid g2" style="margin-top:14px;align-items:start"><div class="card pad"><h3 style="margin-bottom:6px">Per module</h3>${bars}</div>
        <div class="stack"><div class="card pad"><h3 style="margin-bottom:8px">To review</h3>${redo.length ? redo.map((u) => `<div class="brow"><a href="#/unit/${u.id}/quiz">${esc(u.title)}</a><small>${store.quiz(u.id).best}%</small></div>`).join('') : '<p class="muted" style="margin:0">No failed quizzes. Keep going.</p>'}</div>
          <div class="card pad"><h3 style="margin-bottom:8px">Practice exam</h3>${exams.length ? `<table class="tbl-mini"><tr><th>Date</th><th>Score</th><th>Questions</th></tr>${exams.map((e) => `<tr><td>${esc(e.at)}</td><td><b>${e.pct}%</b></td><td>${e.correct}/${e.total}</td></tr>`).join('')}</table>` : '<p class="muted" style="margin:0">None yet. <a href="#/exam">Try the practice exam</a> after a few units are complete.</p>'}</div>
          <div class="card pad"><h3 style="margin-bottom:8px">Not read yet</h3><p class="muted" style="margin:0">${unread} of ${o.units} units.</p></div></div></div></div>`,
    mount() { return null; },
  };
}
