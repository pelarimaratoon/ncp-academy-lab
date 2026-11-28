// Quiz component: one question at a time. instant=true explains every option right after "Check answer";
// instant=false (practice exam) only records answers and explains everything at the end.
import { esc } from './util.js';
import { inline } from './md.js';

const LET = 'ABCDEFGH';

export function mountQuiz(root, cfg) {
  const { passPct = 70, instant = true } = cfg;
  // Options are re-shuffled on every attempt so the right answer never sits in a predictable slot
  // (each option carries its own explanation, so this is safe). Pass shuffle:false to keep the authored order.
  const mix = (a) => { const x = a.slice(); for (let n = x.length - 1; n > 0; n -= 1) { const m = Math.floor(Math.random() * (n + 1)); [x[n], x[m]] = [x[m], x[n]]; } return x; };
  let questions = cfg.questions;
  let i = 0;
  let A = [];
  const correctOf = (q) => q.options.map((o, k) => (o.ok ? k : -1)).filter((k) => k >= 0);
  const isOk = (q, sel) => { const c = correctOf(q); return sel.length === c.length && c.every((k) => sel.includes(k)); };

  function opt(q, a, o, k) {
    const picked = a.sel.includes(k);
    const reveal = instant && a.checked;
    let cls = 'opt';
    let mark = LET[k];
    if (reveal) {
      if (o.ok) { cls += ' ok'; mark = '✓'; } else if (picked) { cls += ' bad'; mark = '✗'; }
    } else if (picked) cls += ' sel';
    const why = reveal && o.why ? `<div class="why">${inline(o.why)}</div>` : '';
    return `<button type="button" class="${cls}" data-o="${k}" aria-pressed="${picked}" ${reveal ? 'disabled' : ''}><span class="oh"><span class="ol">${mark}</span><span>${inline(o.t)}${why ? '' : ''}</span></span>${why}</button>`;
  }

  function paintQ() {
    const q = questions[i];
    const a = A[i];
    const last = i === questions.length - 1;
    const prog = questions.map((_, k) => {
      const s = A[k];
      const c = instant && s.checked ? (s.ok ? 'ok' : 'bad') : (!instant && s.sel.length ? 'ok' : '');
      return `<i class="${k === i ? 'cur ' : ''}${c}"></i>`;
    }).join('');
    let foot;
    if (instant && !a.checked) {
      foot = `${i > 0 ? '<button class="btn ghost" data-act="prev" type="button">Previous</button>' : ''}<span class="grow"></span><button class="btn primary" data-act="check" type="button" ${a.sel.length ? '' : 'disabled'}>Check answer</button>`;
    } else if (instant) {
      foot = `${i > 0 ? '<button class="btn ghost" data-act="prev" type="button">Previous</button>' : ''}<span class="verdict ${a.ok ? 'ok' : 'bad'}">${a.ok ? '✓ Correct' : '✗ Not quite'}</span><span class="grow"></span><button class="btn primary" data-act="next" type="button">${last ? 'See results' : 'Next'}</button>`;
    } else {
      foot = `${i > 0 ? '<button class="btn ghost" data-act="prev" type="button">Previous</button>' : ''}<span class="grow"></span><button class="btn primary" data-act="next" type="button">${last ? 'Finish' : 'Next'}</button>`;
    }
    const explain = instant && a.checked && q.explain ? `<div class="callout-box" style="margin-top:14px">${inline(q.explain)}</div>` : '';
    root.innerHTML = `<div class="quiz"><div class="qprog" aria-hidden="true">${prog}</div><div class="card qcard">
      <div class="qmeta"><span>Question ${i + 1} / ${questions.length}</span><span class="chip">${q.multi ? 'Select all that apply' : 'Single answer'}</span>${q.tag ? `<span class="chip">${esc(q.tag)}</span>` : ''}</div>
      <div class="qtext">${inline(q.q)}</div>
      <div class="opts">${q.options.map((o, k) => opt(q, a, o, k)).join('')}</div>${explain}
      <div class="qfoot">${foot}</div></div></div>`;
  }

  function paintResult() {
    const total = questions.length;
    const correct = A.filter((x) => x.ok).length;
    const pct = Math.round((100 * correct) / total);
    const pass = pct >= passPct;
    const res = { pct, correct, total, pass, answers: A, questions };
    const review = questions.map((q, k) => {
      const a = A[k];
      const right = correctOf(q).map((x) => `${LET[x]}. ${inline(q.options[x].t)}`).join('<br>');
      const mine = a.sel.length ? a.sel.map((x) => LET[x]).join(', ') : 'not answered';
      return `<div class="ri"><span class="verdict ${a.ok ? 'ok' : 'bad'}">${a.ok ? '✓' : '✗'}</span><div><div>${k + 1}. ${inline(q.q)}</div><div class="muted" style="font-size:13px;margin-top:4px">Your answer: ${mine}${a.ok ? '' : `<br>Correct: ${right}`}${q.options[correctOf(q)[0]] && q.options[correctOf(q)[0]].why ? `<br>${inline(q.options[correctOf(q)[0]].why)}` : ''}</div></div></div>`;
    }).join('');
    root.innerHTML = `<div class="quiz"><div class="card qresult">
      <div class="ring ${pass ? '' : 'bad'}" style="--p:${pct}"><span>${pct}%</span></div>
      <h2>${pass ? 'Passed' : 'Not passed'}</h2>
      <p class="muted">Correct ${correct} of ${total}. Pass mark ${passPct}%.${pass ? '' : ' Re-read the related theory, then try again.'}</p>${cfg.extra ? cfg.extra(res) : ''}
      <div class="row" style="justify-content:center;margin-top:14px"><button class="btn" data-act="restart" type="button">Retry</button><button class="btn ghost" data-act="review" type="button">Review all answers</button>${cfg.actions ? cfg.actions(res) : ''}</div>
      <div class="review hide" id="review-box">${review}</div></div></div>`;
    if (cfg.onFinish) cfg.onFinish(res);
  }

  function reset() {
    questions = cfg.questions.map((q) => (cfg.shuffle === false ? q : { ...q, options: mix(q.options) }));
    i = 0;
    A = questions.map(() => ({ sel: [], checked: false, ok: null }));
    paintQ();
  }

  root.onclick = (e) => {
    const o = e.target.closest('[data-o]');
    if (o) {
      const a = A[i];
      if (instant && a.checked) return;
      const k = Number(o.dataset.o);
      if (questions[i].multi) a.sel = a.sel.includes(k) ? a.sel.filter((x) => x !== k) : [...a.sel, k];
      else a.sel = [k];
      paintQ();
      return;
    }
    const b = e.target.closest('[data-act]');
    if (!b) return;
    const act = b.dataset.act;
    if (act === 'check') { A[i].checked = true; A[i].ok = isOk(questions[i], A[i].sel); paintQ(); } else if (act === 'prev') { i = Math.max(0, i - 1); paintQ(); } else if (act === 'next') {
      if (!instant) { A[i].checked = true; A[i].ok = isOk(questions[i], A[i].sel); }
      if (i < questions.length - 1) { i += 1; paintQ(); } else {
        if (!instant) A.forEach((x, k) => { x.ok = isOk(questions[k], x.sel); });
        paintResult();
      }
    } else if (act === 'restart') reset();
    else if (act === 'review') { const rb = root.querySelector('#review-box'); if (rb) rb.classList.toggle('hide'); }
  };

  function finish() { A.forEach((x, k) => { x.ok = isOk(questions[k], x.sel); }); paintResult(); }

  reset();
  return { reset, finish };
}
