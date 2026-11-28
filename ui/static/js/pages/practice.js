// Practice: the catalogue of hands-on items, the practice player (steps + solution + verify + live lab), and guided practices.
import { esc, icon, levelChip, kindShort, pad3, guideLabel, guideTitle, plain, $, $$, debounce } from '../util.js';
import { inline, render as md } from '../md.js';
import { getUC, getGuides, getGuide } from '../api.js';
import { store } from '../store.js';
import { units, ucMap, refreshUCs } from '../course.js';
import { mountLabPanel, runWithLog } from '../labctl.js';

const STATUS = {
  PASS: ['Passed automatic verification', 'ok'], FAIL: ['Failed on the last run', 'bad'], SKIP_VRF: ['Needs a kernel with VRF (not available on Docker Desktop)', 'warn'],
  NOT_EXECUTED: ['Not run on a laptop (exercise with an answer key)', ''], NO_LAB: ['Lab was not running on the last run', 'warn'],
};
const NEED = { bootcamp: 'bootcamp lab (<code>make up</code> or the Start button)', ib: 'InfiniBand simulator (<code>make ib-up</code>)', uc1: 'rail-fabric lab (<code>make uc UC=1 A=up</code>)', model: 'no lab needed (small Python model)' };
const KIND_GROUPS = [['', 'All kinds'], ['lab', 'Lab practice'], ['calc', 'Calculations'], ['drill', 'Drills and theory']];
const kindOk = (g, k) => !g || (g === 'lab' && (k === 'RUN' || k === 'RUNVRF')) || (g === 'calc' && k === 'CALC') || (g === 'drill' && (k === 'DRILL' || k === 'THEORY'));

function card(i) {
  const mine = store.practiceDone(i.id);
  const st = i.status === 'PASS' ? '<span class="dot ok" title="Passed automatic verification"></span>' : i.status === 'FAIL' ? '<span class="dot bad" title="Failed on the last run"></span>' : '<span class="dot" title="Not tested yet"></span>';
  return `<a class="card hover pc" href="#/practice/${i.id}"><span class="id">UC-${pad3(i.id)}</span><div><div class="t">${esc(i.title)}</div><div class="s"><span class="chip k-${i.kind}">${kindShort(i.kind)}</span><span class="chip lv${i.level}">L${i.level}</span><span>${esc(i.area)}</span><span>${i.mins} min</span></div></div><span class="row" style="gap:8px">${mine ? '<span class="chip on">✓ done</span>' : ''}${st}</span></a>`;
}

export async function practiceList() {
  const [{ items }, guides] = await Promise.all([ucMap(), getGuides().catch(() => [])]);
  const owner = {};
  units().forEach((u) => (u.practice || []).forEach((id) => { if (!(id in owner)) owner[id] = u; }));
  const F = { q: '', lv: 0, kind: '', state: '' };
  const byId = {};
  items.forEach((i) => { byId[i.id] = i; });

  function list() {
    const q = F.q.toLowerCase();
    const ok = (i) => (!F.lv || i.level === F.lv) && kindOk(F.kind, i.kind) && (!q || `${i.title} ${i.area} UC-${pad3(i.id)}`.toLowerCase().includes(q))
      && (!F.state || (F.state === 'done' ? store.practiceDone(i.id) : !store.practiceDone(i.id)));
    let html = '';
    let n = 0;
    units().forEach((u) => {
      const xs = (u.practice || []).filter((id) => owner[id] === u).map((id) => byId[id]).filter(Boolean).filter(ok);
      if (!xs.length) return;
      n += xs.length;
      html += `<div class="grp-h"><h3>${esc(u.moduleLabel)} · ${esc(u.title)}</h3><small><a href="#/unit/${u.id}/practice">open unit</a></small></div><div class="pc-list">${xs.sort((a, b) => a.level - b.level || a.id - b.id).map(card).join('')}</div>`;
    });
    const orphans = items.filter((i) => !owner[i.id] && ok(i));
    if (orphans.length) { n += orphans.length; html += `<div class="grp-h"><h3>Other</h3></div><div class="pc-list">${orphans.map(card).join('')}</div>`; }
    return { html: html || '<div class="empty">No items match the filter.</div>', n };
  }
  const chips = (arr, cur, attr) => arr.map(([v, l]) => `<button type="button" class="chip btnish${String(cur) === String(v) ? ' on' : ''}" data-${attr}="${v}">${l}</button>`).join('');
  const gh = guides.length ? `<div class="grp-h" style="margin-top:0"><h3>Guided practices</h3><small>learning order: P01, P02, P03, P04, P04b, P05, P06, P07, then the InfiniBand simulator</small></div>
    <div class="grid g3">${guides.map((g) => `<a class="card hover pad" href="#/guide/${g.name}" style="padding:14px 16px"><div class="mono faint" style="font-size:12px">${esc(guideLabel(g.code))}</div><div style="font-weight:650;margin-top:2px">${esc(guideTitle(g.title))}</div></a>`).join('')}</div>` : '';
  const r0 = list();
  return {
    title: 'Practice',
    html: `<div class="page"><div class="page-head"><div class="eyebrow">Hands-on</div><h1>Practice and exercises</h1>
      <p class="lead">${items.length} items, grouped by NCP unit. <b>Lab practice</b> items run in containers and are verified automatically; <b>Calculations</b> are checked with Python; <b>Drills and theory</b> use an answer key. Easiest way in: start from a unit page, Practice tab.</p></div>
      ${gh}
      <div class="grp-h"><h3>All exercises</h3><small id="pcount">${r0.n} ${r0.n === 1 ? 'item' : 'items'}</small></div>
      <div class="filters"><input type="search" id="pq" placeholder="Search by title or area…" aria-label="Search exercises"><span id="fkind" class="row" style="gap:6px">${chips(KIND_GROUPS, '', 'k')}</span></div>
      <div class="filters" style="margin-top:-8px"><span id="flv" class="row" style="gap:6px">${chips([[0, 'All levels'], [1, 'L1'], [2, 'L2'], [3, 'L3'], [4, 'L4'], [5, 'L5'], [6, 'L6']], 0, 'l')}</span><span class="grow"></span><span id="fst" class="row" style="gap:6px">${chips([['', 'All'], ['todo', 'Not done'], ['done', 'Done']], '', 's')}</span></div>
      <div id="plist">${r0.html}</div></div>`,
    mount(view) {
      const redraw = () => { const r = list(); $('#plist', view).innerHTML = r.html; $('#pcount', view).textContent = `${r.n} ${r.n === 1 ? 'item' : 'items'}`; };
      $('#pq', view).oninput = debounce((e) => { F.q = e.target.value; redraw(); }, 120);
      const hook = (id, attr, key, num) => {
        $(`#${id}`, view).onclick = (e) => {
          const b = e.target.closest('[data-' + attr + ']');
          if (!b) return;
          F[key] = num ? Number(b.dataset[attr]) : b.dataset[attr];
          $$(`#${id} .chip`, view).forEach((c) => c.classList.toggle('on', c === b));
          redraw();
        };
      };
      hook('fkind', 'k', 'kind', false);
      hook('flv', 'l', 'lv', true);
      hook('fst', 's', 'state', false);
      return null;
    },
  };
}

function codeFence(text, lang = 'bash') {
  return text.includes('```') ? `<pre class="joblog">${esc(text)}</pre>` : md(`\`\`\`${lang}\n${text}\n\`\`\``).html;
}

export async function practicePlayer({ id }) {
  const uid = Number(id);
  const uc = await getUC(uid);
  const parents = units().filter((u) => (u.practice || []).includes(uid));
  const runnable = uc.kind === 'RUN' || uc.kind === 'RUNVRF';
  const panel = runnable && ['bootcamp', 'ib', 'uc1'].includes(uc.lab);
  const checked = store.practice(uid).steps;
  const nDone = uc.steps.filter((_, i) => checked[i]).length;
  const stt = STATUS[uc.status] || ['Not tested yet', ''];
  const mine = store.practiceDone(uid);
  const stepHtml = uc.steps.map((x, i) => `<label class="stepi${checked[i] ? ' done' : ''}"><input type="checkbox" data-step="${i}"${checked[i] ? ' checked' : ''}><span>${inline(x)}</span></label>`).join('');
  const crumb = parents[0] ? `<a href="#/unit/${parents[0].id}/practice">${esc(parents[0].title)}</a>` : '<a href="#/practice">All practice</a>';
  const sol = uc.solution ? `<details class="try"><summary>Show the solution (try it yourself first)</summary><div>${codeFence(uc.solution)}</div></details>` : '';
  const drill = (uc.drill || []).length ? `<div class="sec-t"><span>Command drill (answer key)</span></div>${uc.drill.map(([c, e]) => `<details class="try"><summary>${inline(e)}</summary><div>${codeFence(c)}</div></details>`).join('')}` : '';
  const qa = (uc.qa || []).length ? `<div class="sec-t"><span>Questions and answers</span></div>${uc.qa.map(([q, a]) => `<details class="try qa"><summary>${inline(q)}</summary><div><p>${inline(a)}</p></div></details>`).join('')}` : '';
  const calc = uc.kind === 'CALC' ? `<div class="sec-t"><span>Verified expression</span></div>${codeFence(`${uc.calc}  =  ${JSON.stringify(uc.expect)}`, 'python')}` : '';
  const checks = (uc.checks || []).length ? `<div class="sec-t"><span>Automatic checks</span></div><ul style="margin:0;padding-left:20px">${uc.checks.map((c) => `<li>${esc(c)}</li>`).join('')}</ul>` : '';
  const needLine = runnable ? `<div class="callout-box" style="margin-bottom:6px">Prerequisite: ${NEED[uc.lab] || esc(uc.lab)}</div>` : '';
  const verifyBtn = (runnable || uc.kind === 'CALC') ? `<button class="btn" id="b-verify" type="button">${icon('check', 16)} Verify</button>` : '';
  const applyBtn = runnable ? `<button class="btn primary" id="b-apply" type="button">${icon('zap', 16)} Apply the solution to the lab</button>` : '';
  return {
    title: `UC-${pad3(uid)} ${uc.title}`,
    html: `<div class="page"><div class="crumbs"><a href="#/practice">Practice</a><span class="sep">/</span>${crumb}</div>
      <div class="page-head"><div class="eyebrow">UC-${pad3(uid)} · ${esc(uc.area)}</div><h1>${esc(uc.title)}</h1>
        <div class="row" style="margin-top:12px"><span class="chip k-${uc.kind}">${kindShort(uc.kind)}</span>${levelChip(uc.level)}<span class="chip">${uc.mins} min</span><span class="chip">Source: ${esc(uc.src)}</span></div>
        <div class="status-line" style="margin-top:12px" id="statline"><span class="dot ${stt[1]}"></span><span>${esc(stt[0])}${uc.when && uc.status === 'PASS' ? ` <span class="muted">(${esc(uc.when)})</span>` : ''}</span></div></div>
      <div class="pp" style="${panel ? '' : 'grid-template-columns:minmax(0,1fr);max-width:860px'}"><div class="pp-main">
        <div class="sec-t" style="margin-top:0"><span>Goal</span></div><p style="margin:0 0 12px">${inline(uc.goal)}</p>${needLine}
        <div class="sec-t"><span>Steps</span><span id="stepcount" style="letter-spacing:0;text-transform:none">${nDone}/${uc.steps.length}</span></div>
        <div class="bar" style="margin-bottom:12px"><i id="stepbar" style="width:${uc.steps.length ? Math.round((100 * nDone) / uc.steps.length) : 0}%"></i></div>
        <div class="steplist" id="steps">${stepHtml}</div>${calc}${sol}${drill}${checks}${qa}
        <div class="actionbar">${applyBtn}${verifyBtn}<button class="btn ${mine ? 'on' : ''}" id="b-done" type="button">${mine ? '✓ Done (undo)' : 'Mark as done'}</button></div>
        ${!runnable && uc.kind !== 'CALC' ? '<p class="muted" style="font-size:13px">This item does not run on a laptop (it needs GPU/BCM/K8s). Work through it as an exercise, compare it with the solution, then mark it as done.</p>' : ''}
        ${panel ? '' : '<pre class="joblog hide" id="mainlog"></pre>'}
      </div>${panel ? '<aside class="pp-side" id="sidepanel"></aside>' : ''}</div></div>`,
    mount(view) {
      let pnl = null;
      let logEl = $('#mainlog', view);
      if (panel) mountLabPanel($('#sidepanel', view), uc.lab).then((p) => { if (!view.isConnected) { p.destroy(); return; } pnl = p; logEl = p.logEl; });
      $('#steps', view).onchange = (e) => {
        const cb = e.target.closest('[data-step]');
        if (!cb) return;
        store.setStep(uid, Number(cb.dataset.step), cb.checked);
        cb.closest('.stepi').classList.toggle('done', cb.checked);
        const n = $$('#steps input', view).filter((x) => x.checked).length;
        $('#stepcount', view).textContent = `${n}/${uc.steps.length}`;
        $('#stepbar', view).style.width = `${uc.steps.length ? Math.round((100 * n) / uc.steps.length) : 0}%`;
      };
      const busy = (on) => $$('.actionbar .btn', view).forEach((b) => { b.disabled = on; });
      const refresh = async () => {
        refreshUCs();
        try {
          const f = await getUC(uid);
          const s = STATUS[f.status] || ['Not tested yet', ''];
          $('#statline', view).innerHTML = `<span class="dot ${s[1]}"></span><span>${esc(s[0])}${f.when && f.status === 'PASS' ? ` <span class="muted">(${esc(f.when)})</span>` : ''}</span>`;
          if (f.status === 'PASS' && !store.practiceDone(uid)) { store.setPracticeDone(uid, true); $('#b-done', view).className = 'btn on'; $('#b-done', view).textContent = '✓ Done (undo)'; }
        } catch (e) { /* keep old status */ }
      };
      const ap = $('#b-apply', view);
      if (ap) ap.onclick = async () => { busy(true); await runWithLog(logEl, `Apply solution UC-${pad3(uid)}`, '/api/uc/apply', { id: uid }); busy(false); };
      const vf = $('#b-verify', view);
      if (vf) vf.onclick = async () => { busy(true); await runWithLog(logEl, `Verify UC-${pad3(uid)}`, '/api/uc/run', { id: uid }); await refresh(); busy(false); };
      $('#b-done', view).onclick = () => {
        const on = !store.practiceDone(uid);
        store.setPracticeDone(uid, on);
        $('#b-done', view).className = `btn ${on ? 'on' : ''}`;
        $('#b-done', view).textContent = on ? '✓ Done (undo)' : 'Mark as done';
      };
      return () => { if (pnl) pnl.destroy(); };
    },
  };
}

const NV_CODES = /^\d{2}b?$/;

export async function guidePage({ name }) {
  const g = await getGuide(name);
  const r = md(g.md.replace(/^# .*\n/, ''));
  const code = g.code;
  const lab = code === 'ib' ? 'ib' : code === 'uc1' ? 'uc1' : 'bootcamp';
  const files = Object.keys(g.solution || {});
  const solHtml = files.length ? `<div class="sec-t"><span>Solution per node</span></div>${files.map((f) => `<details class="try"><summary>${esc(f)}</summary><div>${codeFence(g.solution[f], 'nv')}</div></details>`).join('')}${g.hosts ? `<details class="try"><summary>hosts.conf</summary><div>${codeFence(g.hosts, 'text')}</div></details>` : ''}` : '';
  const btns = `${NV_CODES.test(code) ? `<button class="btn" id="g-reset" type="button">Reset (factory state)</button><button class="btn primary" id="g-solve" type="button">${icon('zap', 16)} Apply solution</button>` : ''}${code ? `<button class="btn" id="g-verify" type="button">${icon('check', 16)} Verify</button>` : ''}`;
  const panel = lab === 'bootcamp' || lab === 'uc1' || lab === 'ib';
  return {
    title: plain(g.title),
    html: `<div class="page"><div class="crumbs"><a href="#/practice">Practice</a><span class="sep">/</span><span>Guided practices</span></div>
      <div class="page-head"><div class="eyebrow">Guided practices${code ? ` · ${esc(code.toUpperCase())}` : ''}</div><h1>${esc(plain(g.title))}</h1></div>
      <div class="pp"><div class="pp-main"><div class="prose">${r.html}</div>${solHtml}
        <div class="actionbar">${btns}</div><p class="muted" style="font-size:13px">Suggested flow: <b>Reset</b>, work it out yourself in the console, then <b>Verify</b>. If you get stuck, open the solution or use <b>Apply solution</b>.</p></div>
        ${panel ? '<aside class="pp-side" id="sidepanel"></aside>' : ''}</div></div>`,
    mount(view) {
      let pnl = null;
      mountLabPanel($('#sidepanel', view), lab).then((p) => { if (!view.isConnected) { p.destroy(); return; } pnl = p; });
      const busy = (on) => $$('.actionbar .btn', view).forEach((b) => { b.disabled = on; });
      const run = async (title, path, body) => { busy(true); await runWithLog(pnl ? pnl.logEl : document.createElement('pre'), title, path, body); busy(false); };
      const bind = (idv, fn) => { const b = $(idv, view); if (b) b.onclick = fn; };
      bind('#g-reset', () => run('Reset the lab to factory state', '/api/reset', { name: 'ncp-bootcamp' }));
      bind('#g-solve', () => run(`Apply solution ${code}`, '/api/solve', { name: 'ncp-bootcamp', practice: code }));
      bind('#g-verify', () => run(`Verify ${code}`, '/api/verify', { name: 'ncp-bootcamp', practice: code }));
      return () => { if (pnl) pnl.destroy(); };
    },
  };
}
