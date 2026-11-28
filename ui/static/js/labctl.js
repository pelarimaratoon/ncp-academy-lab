// Lab control shared by the practice player, guided practices and the Lab page:
// start/stop jobs with a live log, and the side panel (mini topology + console + "is the lab up?").
import { esc, $, toast } from './util.js';
import { api, runJob } from './api.js';
import { Topo, summarize } from './topo.js';
import { makeConsole, SWITCH_QUICK, HOST_QUICK, IB_QUICK } from './console.js';

export const TOPO_OF = { bootcamp: 'ncp-bootcamp', uc1: 'ncp-uc1' };
export const LAB_NAME = { bootcamp: 'Bootcamp lab (Ethernet)', ib: 'InfiniBand simulator', uc1: 'Rail-fabric lab (uc1)', model: 'No lab needed (Python model)' };
export const IB_TARGETS = ['dgx01', 'dgx02', 'dgx03', 'dgx04'].flatMap((d) => [0, 1, 2, 3].map((n) => ({ id: `${d} mlx5_${n}`, label: `${d} · mlx5_${n}` }))).concat([{ id: 'ufm01', label: 'ufm01 (subnet manager)' }]);

// Run a server job and stream its log into <pre id=logId>. Returns the final job.
export async function runWithLog(logEl, title, path, body) {
  logEl.classList.remove('hide');
  logEl.textContent = `${title} …\n`;
  try {
    const j = await runJob(path, body, (text, done, rc) => {
      logEl.textContent = `${title} …\n${text}${done ? `\n— done (rc=${rc})` : ''}`;
      logEl.scrollTop = logEl.scrollHeight;
    });
    toast(`${title}: ${j.rc === 0 ? 'done' : `failed (rc=${j.rc})`}`, j.rc === 0 ? 'ok' : 'bad');
    window.dispatchEvent(new Event('lab-refresh'));
    return j;
  } catch (e) {
    logEl.textContent += `\nerror: ${e.message}`;
    toast(e.message, 'bad');
    return { rc: 1, error: e.message };
  }
}

export function startLab(lab, logEl) {
  if (lab === 'ib') return runWithLog(logEl, 'Start the InfiniBand simulator', '/api/lab/ib', { action: 'up' });
  return runWithLog(logEl, `Start ${LAB_NAME[lab]}`, '/api/deploy', { name: TOPO_OF[lab] });
}

export function stopLab(lab, logEl) {
  if (lab === 'ib') return runWithLog(logEl, 'Stop the InfiniBand simulator', '/api/lab/ib', { action: 'down' });
  return runWithLog(logEl, `Stop ${LAB_NAME[lab]}`, '/api/destroy', { name: TOPO_OF[lab] });
}

// Side panel for one lab: prerequisite status, a live mini topology and a console.
// Returns { destroy, logEl }.
export async function mountLabPanel(root, lab) {
  const isIb = lab === 'ib';
  root.innerHTML = `<div class="prereq" id="lp-pre"><span class="dot" id="lp-dot"></span><div class="grow"><b>${esc(LAB_NAME[lab] || lab)}</b><div class="muted" id="lp-txt" style="font-size:13px">checking…</div></div><button class="btn sm primary" id="lp-start" type="button">Start</button></div>
    ${isIb ? '' : '<div class="minitopo"><svg id="lp-svg" viewBox="0 0 1000 600" aria-label="Lab topology"></svg></div>'}
    <div id="lp-con"></div><pre class="joblog hide" id="lp-log" aria-live="polite"></pre>`;
  const logEl = $('#lp-log', root);
  let topoData = null;
  let topo = null;
  let cons = null;
  let alive = true;
  let status = { nodes: {} };

  if (!isIb) {
    try { topoData = await api(`/api/topology?name=${TOPO_OF[lab]}`); } catch (e) { $('#lp-txt', root).textContent = e.message; return { destroy() {}, logEl }; }
    topo = new Topo($('#lp-svg', root), { onSelect: (s) => { if (s.type === 'node' && cons) cons.select(s.id); topo.sel = s; topo.draw(); } });
    topo.set(topoData, status, null);
  }
  const quick = (t) => {
    if (isIb) return IB_QUICK;
    const n = topoData && topoData.nodes.find((x) => x.id === t);
    return n && n.kind === 'host' ? HOST_QUICK : SWITCH_QUICK;
  };
  const targets = isIb ? IB_TARGETS : [...topoData.nodes].sort((a, b) => (a.kind === b.kind ? a.id.localeCompare(b.id, undefined, { numeric: true }) : a.kind === 'switch' ? -1 : 1)).map((n) => ({ id: n.id, label: `${n.id} (${n.kind})` }));
  cons = makeConsole($('#lp-con', root), {
    key: lab,
    targets,
    quick,
    exec: async (t, cmd) => (isIb ? (await api('/api/ib/exec', { host: t, cmd })).output : (await api('/api/exec', { name: TOPO_OF[lab], node: t, cmd })).output),
  });

  const paint = (up, txt) => { $('#lp-dot', root).className = `dot ${up === 'ok' ? 'ok' : up === 'warn' ? 'warn' : up === 'bad' ? 'bad' : ''}`; $('#lp-txt', root).textContent = txt; $('#lp-start', root).classList.toggle('hide', up === 'ok'); };
  async function tick() {
    if (!alive) return;
    try {
      const ls = await api('/api/lab/status');
      const v = ls[lab] || { running: 0, total: 0 };
      if (!ls.docker) paint('bad', 'Docker is not running. Start Docker Desktop.');
      else if (v.total && v.running === v.total) paint('ok', isIb ? 'Simulator is running.' : `Ready: ${v.running}/${v.total} nodes up.`);
      else paint(v.running ? 'warn' : '', v.running ? `Partly up: ${v.running}/${v.total} nodes.` : 'Not running. Click Start (takes about 1 minute).');
      if (topo && ls.docker && v.running) {
        status = await api(`/api/status?name=${TOPO_OF[lab]}`);
        topo.set(topoData, status);
      } else if (topo) topo.set(topoData, { nodes: {} });
    } catch (e) { paint('bad', `Server unreachable: ${e.message}`); }
  }
  $('#lp-start', root).onclick = async () => {
    const b = $('#lp-start', root);
    b.disabled = true;
    await startLab(lab, logEl);
    b.disabled = false;
    tick();
  };
  tick();
  const timer = setInterval(() => { if (document.visibilityState === 'visible') tick(); }, 5000);
  return { destroy() { alive = false; clearInterval(timer); }, logEl, summarize: () => (topoData ? summarize(topoData, status) : null) };
}
