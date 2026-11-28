// Unit page: three steps (Theory -> Practice -> Quiz) with one obvious next action.
import { esc, icon, levelChip, kindShort, fmtMin, pad3, guideLabel, guideTitle, $, $$ } from '../util.js';
import { render as md, inline } from '../md.js';
import { getUnit, getGuides, getLabStatus } from '../api.js';
import { store } from '../store.js';
import { unitMeta, status, neighbors, moduleOf, ucMap } from '../course.js';
import { mountQuiz } from '../quiz.js';

const LAB_NAME = { bootcamp: 'Bootcamp lab (Ethernet)', ib: 'InfiniBand simulator', uc1: 'Rail-fabric lab (uc1)', model: 'No lab needed (Python model)' };

function stepper(u, tab) {
  const s = status(u);
  const items = [
    ['theory', 'Theory', s.read ? 'Read' : `${u.minutes} min`, s.read],
    ['practice', 'Practice', s.pracTotal || (u.labs || []).length ? `${s.pracDone}/${s.pracTotal} ${s.pracTotal === 1 ? 'exercise' : 'exercises'} done` : 'No exercises', s.pracTotal > 0 && s.pracDone === s.pracTotal],
    ['quiz', 'Quiz', s.quiz ? `Best ${s.quiz.best}%${s.passed ? ' · passed' : ''}` : `${u.nq} questions`, s.passed],
  ];
  return `<nav class="stepper" aria-label="Learning steps">${items.map(([k, t, sub, done], n) => `<a href="#/unit/${u.id}${k === 'theory' ? '' : `/${k}`}" class="${tab === k ? 'on' : ''}${done ? ' done' : ''}" ${tab === k ? 'aria-current="step"' : ''}><span class="n">${done ? '✓' : n + 1}</span><span><b>${t}</b><small>${esc(sub)}</small></span></a>`).join('')}</nav>`;
}

function head(u, tab) {
  const m = moduleOf(u.module);
  return `<div class="crumbs"><a href="#/path">Learning path</a><span class="sep">/</span><a href="#/path">${esc(m.label)} · ${esc(m.title)}</a></div>
    <div class="unit-head"><div class="eyebrow">${esc(u.source)}</div><h1>${esc(u.title)}</h1><p class="lead">${esc(u.summary)}</p>
    <div class="row" style="margin-top:14px">${levelChip(u.level)}<span class="chip">${icon('clock', 13)} ${fmtMin(u.minutes)}</span><span class="chip">${u.nq} quiz questions</span>${(u.practice || []).length ? `<span class="chip">${u.practice.length} ${u.practice.length === 1 ? 'exercise' : 'exercises'}</span>` : ''}</div></div>
    ${stepper(u, tab)}`;
}

function nextUnitCard(u) {
  const nx = neighbors(u.id).next;
  return nx ? `<a class="nextcard" href="#/unit/${nx.id}"><small>Next unit</small><b>${esc(nx.title)} →</b></a>` : '';
}

async function theoryTab(u, meta) {
  const r = md(u.md);
  const s = status(meta);
  const hasPrac = (meta.practice || []).length || (meta.labs || []).length;
  const toc = r.headings.map((h) => `<a href="#/unit/${u.id}" data-scroll="${h.id}" data-toc="${h.id}" class="${h.level === 3 ? 'sub' : ''}">${esc(h.text)}</a>`).join('');
  const obj = (u.objectives || []).length ? `<div class="objectives"><h4>After this unit you can</h4><ul>${u.objectives.map((o) => `<li>${inline(o)}</li>`).join('')}</ul></div>` : '';
  const pre = (u.prereq || []).map((p) => unitMeta(p)).filter(Boolean);
  const prereq = pre.length ? `<p class="muted" style="margin:-10px 0 20px;font-size:14px">You should have read: ${pre.map((p) => `<a href="#/unit/${p.id}">${esc(p.title)}</a>`).join(', ')}</p>` : '';
  return {
    body: `<div class="readbar"><i></i></div><div class="unit-layout"><article class="prose">${obj}${prereq}${r.html}
      <div class="endcard" id="endcard"><div class="grow"><h3>Finished reading?</h3><span class="muted">Mark it as read, then do the ${hasPrac ? 'practice' : 'quiz'}. A unit is complete when it is read and the quiz is passed (70%).</span></div>
        <button class="btn" id="readbtn" type="button">${s.read ? '✓ Read (undo)' : 'Mark as read'}</button>
        <a class="btn primary" href="#/unit/${u.id}/${hasPrac ? 'practice' : 'quiz'}">${hasPrac ? 'Continue to practice' : 'Continue to the quiz'} ${icon('arrow', 16)}</a></div>
      ${nextUnitCard(meta)}</article>
      <nav class="toc" aria-label="On this page"><h4>On this page</h4>${toc}</nav></div>`,
    mount(view) {
      const bar = $('.readbar i', view);
      const onScroll = () => {
        const h = document.documentElement;
        const max = h.scrollHeight - h.clientHeight;
        if (bar) bar.style.width = `${max > 0 ? Math.min(100, (100 * h.scrollTop) / max) : 0}%`;
      };
      window.addEventListener('scroll', onScroll, { passive: true });
      onScroll();
      const links = $$('[data-toc]', view);
      let io = null;
      if (window.IntersectionObserver && links.length) {
        io = new IntersectionObserver((entries) => {
          entries.forEach((en) => { if (en.isIntersecting) links.forEach((a) => a.classList.toggle('on', a.dataset.toc === en.target.id)); });
        }, { rootMargin: '-70px 0px -70% 0px' });
        $$('.prose h2[id], .prose h3[id]', view).forEach((h) => io.observe(h));
      }
      const btn = $('#readbtn', view);
      if (btn) {
        btn.onclick = () => {
          const on = !store.isRead(u.id);
          store.markRead(u.id, on);
          btn.textContent = on ? '✓ Read (undo)' : 'Mark as read';
          const st = $('.stepper', view);
          if (st) st.outerHTML = stepper(meta, 'theory');
        };
      }
      return () => { window.removeEventListener('scroll', onScroll); if (io) io.disconnect(); };
    },
  };
}

async function practiceTab(u, meta) {
  const [{ byId }, guides] = await Promise.all([ucMap(), getGuides().catch(() => [])]);
  const items = (meta.practice || []).map((id) => byId[id]).filter(Boolean).sort((a, b) => a.level - b.level || a.id - b.id);
  const gs = (meta.labs || []).map((n) => guides.find((g) => g.name === n)).filter(Boolean);
  const labs = [...new Set(items.filter((i) => i.lab).map((i) => i.lab))];
  const card = (i) => {
    const mine = store.practiceDone(i.id);
    const st = i.status === 'PASS' ? '<span class="dot ok" title="Passed automatic verification"></span>' : i.status === 'FAIL' ? '<span class="dot bad" title="Failed on the last run"></span>' : '<span class="dot" title="Not tested yet"></span>';
    return `<a class="card hover pc" href="#/practice/${i.id}"><span class="id">UC-${pad3(i.id)}</span><div><div class="t">${esc(i.title)}</div><div class="s"><span class="chip k-${i.kind}">${kindShort(i.kind)}</span><span class="chip lv${i.level}">L${i.level}</span><span>${esc(i.area)}</span><span>${i.mins} min</span></div></div><span class="row" style="gap:8px">${mine ? '<span class="chip on">✓ done</span>' : ''}${st}</span></a>`;
  };
  const groups = [['Lab practice', (i) => i.kind === 'RUN' || i.kind === 'RUNVRF'], ['Calculations', (i) => i.kind === 'CALC'], ['Command drills and theory', (i) => i.kind === 'DRILL' || i.kind === 'THEORY']];
  const list = groups.map(([t, f]) => { const xs = items.filter(f); return xs.length ? `<div class="grp-h"><h3>${t}</h3><small>${xs.length} ${xs.length === 1 ? 'item' : 'items'}</small></div><div class="pc-list">${xs.map(card).join('')}</div>` : ''; }).join('');
  const guideHtml = gs.length ? `<div class="grp-h"><h3>Guided practices</h3><small>step by step, with a solution per switch</small></div><div class="pc-list">${gs.map((g) => `<a class="card hover pc" href="#/guide/${g.name}"><span class="id">${esc(guideLabel(g.code))}</span><div><div class="t">${esc(guideTitle(g.title))}</div><div class="s"><span class="chip k-RUN">GUIDE</span><span>Reset, do it, then verify</span></div></div><span>${icon('arrow', 16)}</span></a>`).join('')}</div>` : '';
  const need = labs.length ? `<div class="prereq" id="prereq"><span class="dot" id="prdot"></span><div class="grow"><b>Lab required:</b> ${labs.map((l) => LAB_NAME[l] || l).join(', ')}<div class="muted" id="prtxt" style="font-size:13px">checking status…</div></div><a class="btn sm" href="#/lab">Open the live lab</a></div>` : '';
  const empty = !items.length && !gs.length ? '<div class="card pad"><p style="margin:0">This unit has no lab exercises. Focus on the theory, then test yourself with the quiz. More exercises are in the <a href="#/practice">practice catalog</a>.</p></div>' : '';
  return {
    body: `<div class="page-head" style="margin-bottom:10px"><p class="lead" style="margin-top:0">Suggested way to work: start the lab, open an exercise, <b>try it yourself first</b>, then look at the solution, and run <b>Verify</b>. Mark it as done when the result is green.</p></div>
      ${need}${guideHtml}${list}${empty}
      <div class="endcard"><div class="grow"><h3>Tried the practice?</h3><span class="muted">Continue to the quiz to lock in what you learned.</span></div><a class="btn primary" href="#/unit/${u.id}/quiz">Continue to the quiz ${icon('arrow', 16)}</a></div>`,
    mount() {
      if (!labs.length) return null;
      const paint = (s) => {
        const dot = $('#prdot');
        const txt = $('#prtxt');
        if (!dot || !txt) return;
        if (!s.docker) { dot.className = 'dot bad'; txt.textContent = 'Docker is not running. Start Docker Desktop.'; return; }
        const parts = labs.filter((l) => s[l]).map((l) => `${LAB_NAME[l]}: ${s[l].running}/${s[l].total}`);
        const ok = labs.filter((l) => s[l]).every((l) => s[l].total && s[l].running === s[l].total);
        dot.className = `dot ${ok ? 'ok' : 'warn'}`;
        txt.textContent = ok ? `Ready. ${parts.join(' · ')}` : `Not ready. ${parts.join(' · ')}. Start it from the Live lab page.`;
      };
      getLabStatus().then(paint).catch(() => {});
      const h = (e) => paint(e.detail);
      window.addEventListener('labstatus', h);
      return () => window.removeEventListener('labstatus', h);
    },
  };
}

async function quizTab(u, meta) {
  const nx = neighbors(u.id).next;
  return {
    body: `<div class="page-head" style="margin-bottom:14px"><p class="lead" style="margin-top:0">${u.quiz.length} questions. After you check an answer, every option is explained, right or wrong. Pass mark 70%. Your best result is saved in this browser.</p></div><div id="quizroot"></div>`,
    mount(view) {
      mountQuiz($('#quizroot', view), {
        questions: u.quiz,
        onFinish: (r) => {
          store.saveQuiz(u.id, r.pct, r.correct, r.total);
          const st = $('.stepper', view);
          if (st) st.outerHTML = stepper(meta, 'quiz');
        },
        actions: (r) => (r.pass && nx ? `<a class="btn primary" href="#/unit/${nx.id}">Next unit ${icon('arrow', 16)}</a>` : (!r.pass ? `<a class="btn primary" href="#/unit/${u.id}">Re-read the theory</a>` : '')),
      });
      return null;
    },
  };
}

export default async function unitPage({ id, tab }) {
  const meta = unitMeta(id);
  if (!meta) throw new Error(`Unit not found: ${id}`);
  const u = await getUnit(id);
  u.nq = meta.nq;
  const T = ['practice', 'quiz'].includes(tab) ? tab : 'theory';
  const part = await ({ theory: theoryTab, practice: practiceTab, quiz: quizTab }[T])(u, meta);
  const wrap = T === 'theory' ? 'page' : 'page narrow';
  return {
    title: u.title,
    html: `<div class="${wrap}">${head(meta, T)}${part.body}</div>`,
    mount: part.mount,
  };
}
