// Live lab workspace: the real Docker topology, console, nv config and (optionally) the topology editor.
import { esc, icon, $, $$, toast } from '../util.js';
import { api } from '../api.js';
import { Topo, summarize, linkState } from '../topo.js';
import { makeConsole, SWITCH_QUICK, HOST_QUICK } from '../console.js';
import { runWithLog } from '../labctl.js';

export default async function lab() {
  const { names } = await api('/api/topologies');
  const first = names.includes('ncp-bootcamp') ? 'ncp-bootcamp' : names[0];
  return {
    title: 'Live lab',
    html: `<div class="page"><div class="page-head" style="margin-bottom:16px"><div class="eyebrow">Lab</div><h1>Live lab</h1>
      <p class="lead">A live topology of the Docker containers on your laptop. Steps: <b>1.</b> Start it, <b>2.</b> click a node, <b>3.</b> open the Console or Config nv tab. For guided exercises, open the Practice tab of a unit.</p></div>
      <div class="lab-bar"><select id="labsel" aria-label="Choose topology">${names.map((n) => `<option${n === first ? ' selected' : ''}>${esc(n)}</option>`).join('')}</select>
        <button class="btn primary" id="b-up" type="button">${icon('play', 15)} Start</button><button class="btn danger" id="b-down" type="button">${icon('stop', 15)} Stop</button>
        <button class="btn" id="b-reset" type="button" title="Wipe the config of all switches and hosts">Reset to factory state</button><span class="grow"></span>
        <button class="btn" id="b-edit" type="button">${icon('edit', 15)} Edit mode</button></div>
      <div class="lab-bar" style="margin-top:-4px"><span class="chips-live" id="chips"></span></div>
      <div class="lab-bar hide" id="editbar"><b>Edit mode</b><button class="btn sm" id="e-sw" type="button">+ Switch</button><button class="btn sm" id="e-host" type="button">+ Host</button><button class="btn sm" id="e-link" type="button">+ Link</button>
        <button class="btn sm danger" id="e-del" type="button">Delete selection</button><button class="btn sm primary" id="e-save" type="button">Save</button><button class="btn sm" id="e-new" type="button">New lab…</button><span id="dirty" style="color:var(--warn)"></span></div>
      <div class="lab-main"><div class="lab-canvas"><svg id="lab-svg" viewBox="0 0 1000 600" aria-label="Lab topology"></svg><div class="lab-hint hide" id="hint"></div>
        <div class="lab-legend"><span><i style="background:var(--ok)"></i>up</span><span><i style="background:var(--bad)"></i>one end down</span><span><i style="background:var(--line2)"></i>not running</span></div></div>
        <div class="lab-pane"><div class="tabs" role="tablist"><button class="tab on" data-t="info" role="tab" type="button">Info</button><button class="tab" data-t="con" role="tab" type="button">Console</button><button class="tab" data-t="cfg" role="tab" type="button">Config nv</button></div><div class="pane" id="pane"></div></div></div>
      <pre class="joblog hide" id="joblog" style="margin-top:14px" aria-live="polite"></pre></div>`,
    mount(view) {
      const S = { topo: null, status: { nodes: {} }, sel: null, edit: false, addLink: null, dirty: false, tab: 'info', busy: false };
      const nodeById = (id) => S.topo.nodes.find((n) => n.id === id);
      const logEl = $('#joblog', view);
      let cons = null;
      let alive = true;

      const topo = new Topo($('#lab-svg', view), {
        draggable: true,
        onSelect: (s) => { S.sel = s; if (s.type === 'node' && S.tab === 'cfg' && nodeById(s.id).kind !== 'switch') S.tab = 'info'; draw(); },
        onMoved: () => { S.dirty = true; api('/api/topology', S.topo).then(() => { S.dirty = false; paintBar(); }).catch(() => {}); },
        onLinkTarget: (n) => {
          if (!S.addLink) return false;
          if (!S.addLink.first) { S.addLink.first = n.id; paintHint(); return true; }
          if (S.addLink.first === n.id) return true;
          const nextPort = (id) => { const used = new Set(); S.topo.links.forEach((l) => { if (l.a === id) used.add(l.ap); if (l.b === id) used.add(l.bp); }); const base = nodeById(id).kind === 'switch' ? 'swp' : 'eth'; let i = 1; while (used.has(base + i)) i += 1; return base + i; };
          const ans = window.prompt(`Ports for ${S.addLink.first} and ${n.id} (separate with a comma)`, `${nextPort(S.addLink.first)},${nextPort(n.id)}`);
          const first = S.addLink.first;
          S.addLink = null;
          $('#e-link', view).classList.remove('on');
          if (ans) { const [x, y] = ans.split(',').map((v) => v.trim()); if (x && y) { S.topo.links.push({ a: first, ap: x, b: n.id, bp: y }); S.dirty = true; } }
          draw();
          return true;
        },
      });

      function paintBar() {
        const sum = summarize(S.topo, S.status);
        $('#chips', view).innerHTML = `<span class="chip"><span class="dot ${sum.nodesUp === sum.nodesTot && sum.nodesUp ? 'ok' : ''}"></span>${sum.nodesUp}/${sum.nodesTot} nodes</span><span class="chip"><span class="dot ${sum.bgpT && sum.bgpE === sum.bgpT ? 'ok' : sum.bgpT ? 'bad' : ''}"></span>BGP ${sum.bgpT ? `${sum.bgpE}/${sum.bgpT}` : '-'}</span><span class="chip"><span class="dot ${sum.linksUp === sum.linksTot && sum.linksUp ? 'ok' : ''}"></span>${sum.linksUp}/${sum.linksTot} links</span>`;
        $('#dirty', view).textContent = S.dirty ? '● unsaved' : '';
        $('#b-reset', view).classList.toggle('hide', S.topo.name !== 'ncp-bootcamp');
      }
      function paintHint() {
        const h = $('#hint', view);
        h.classList.toggle('hide', !(S.addLink || S.edit));
        h.textContent = S.addLink ? (S.addLink.first ? 'Click the target node' : 'Click the source node') : 'Edit mode: drag nodes, click a node or link to select it';
      }
      function draw() { topo.set(S.topo, S.status, S.sel); paintBar(); paintHint(); paintPane(); }

      function paneInfo(pane) {
        const sel = S.sel;
        if (!sel) {
          pane.innerHTML = '<div class="card pad"><b>Start here</b><ol style="margin:8px 0 0;padding-left:20px"><li>Click <b>Start</b> (about 1 minute)</li><li>Click a <b>node</b> in the diagram</li><li>Open the tab <b>Console</b> or <b>Config nv</b></li></ol></div><p class="muted" style="font-size:13px;margin-top:12px">A moving green line = link up at both ends. Red = one end is down. Grey = lab not running.</p>';
          return;
        }
        if (sel.type === 'link') {
          const l = S.topo.links[sel.id];
          if (!l) { pane.innerHTML = ''; return; }
          const st = linkState(S.status, l);
          const txt = { up: 'up at both ends', down: 'one end down', none: 'lab not running' }[st];
          pane.innerHTML = `<div class="card pad"><h3>Link</h3><p style="margin:6px 0"><code>${esc(l.a)}:${esc(l.ap)}</code> ⇄ <code>${esc(l.b)}:${esc(l.bp)}</code></p><div class="status-line"><span class="dot ${st === 'up' ? 'ok' : st === 'down' ? 'bad' : ''}"></span>${txt}</div></div>${S.edit ? '<button class="btn danger" id="dellink" style="margin-top:12px" type="button">Delete link</button>' : '<p class="muted" style="font-size:13px">Turn on Edit mode to delete links.</p>'}`;
          const d = $('#dellink', pane);
          if (d) d.onclick = delSel;
          return;
        }
        const n = nodeById(sel.id);
        if (!n) { pane.innerHTML = ''; return; }
        const st = S.status.nodes[n.id] || { up: false, ifs: {} };
        let h = `<div class="card pad"><h3><span class="dot ${st.up ? 'ok' : ''}"></span> ${esc(n.id)} <span class="muted" style="font-weight:400">(${n.kind})</span></h3>`;
        if (!st.up) h += '<p class="muted" style="margin:6px 0 0">Containers are not running. Click Start.</p>';
        else if (st.bgp) h += `<p style="margin:6px 0 0">BGP: ${st.bgp.established} of ${st.bgp.total} peers Established</p>`;
        h += '</div>';
        if (st.up) {
          const names = Object.keys(st.ifs).filter((k) => /^(swp|eth|bond|vlan|br|vxlan|lo)/.test(k)).sort((a, b) => a.localeCompare(b, undefined, { numeric: true }));
          h += `<table class="tbl-mini" style="margin-top:12px"><tr><th>Interface</th><th>State</th><th>Address</th></tr>${names.map((k) => `<tr><td><code>${esc(k)}</code></td><td><span class="dot ${['UP', 'UNKNOWN'].includes(st.ifs[k].state) ? 'ok' : 'bad'}"></span> ${esc(st.ifs[k].state)}</td><td>${esc(st.ifs[k].addrs.join(', '))}</td></tr>`).join('')}</table>`;
        }
        pane.innerHTML = h;
      }
      function paneConsole(pane) {
        const targets = [...S.topo.nodes].map((n) => ({ id: n.id, label: `${n.id} (${n.kind})` }));
        cons = makeConsole(pane, {
          key: `lab:${S.topo.name}`,
          targets,
          quick: (t) => { const n = nodeById(t); return n && n.kind === 'host' ? HOST_QUICK : SWITCH_QUICK; },
          exec: async (t, cmd) => (await api('/api/exec', { name: S.topo.name, node: t, cmd })).output,
        });
        if (S.sel && S.sel.type === 'node') cons.select(S.sel.id);
      }
      function paneConfig(pane) {
        const n = S.sel && S.sel.type === 'node' ? nodeById(S.sel.id) : null;
        if (!n) { pane.innerHTML = '<p class="muted">Pick a <b>switch</b> in the diagram first.</p>'; return; }
        if (n.kind !== 'switch') { pane.innerHTML = '<p class="muted">Config nv is for switches only. Configure hosts from the Console tab, for example <code>ip addr add 10.0.0.2/24 dev eth2</code>.</p>'; return; }
        pane.innerHTML = `<p class="muted" style="margin-top:0">One command per line (<code>nv set ...</code>) for <b>${esc(n.id)}</b>. <b>Apply</b> replaces the pending config with this box and then runs <code>nv config apply</code>.</p>
          <textarea id="nvtxt" rows="9" placeholder="nv set interface swp1-2&#10;nv set router bgp autonomous-system 65101" spellcheck="false"></textarea>
          <div class="row" style="margin:10px 0"><button class="btn" id="nvload" type="button">Load (without apply)</button><button class="btn primary" id="nvapply" type="button">Apply</button></div><pre class="joblog" id="nvout" style="max-height:220px"></pre>`;
        const go = async (apply) => {
          $('#nvout', pane).textContent = '…';
          try { const r = await api('/api/config', { name: S.topo.name, node: n.id, commands: $('#nvtxt', pane).value, apply }); $('#nvout', pane).textContent = `${r.rc === 0 ? 'OK' : 'FAILED'}\n${r.output}`; refreshStatus(); } catch (e) { $('#nvout', pane).textContent = `error: ${e.message}`; }
        };
        $('#nvload', pane).onclick = () => go(false);
        $('#nvapply', pane).onclick = () => go(true);
      }
      function paintPane() {
        $$('.tab', view).forEach((b) => b.classList.toggle('on', b.dataset.t === S.tab));
        const pane = $('#pane', view);
        if (S.tab === 'con') paneConsole(pane); else if (S.tab === 'cfg') paneConfig(pane); else paneInfo(pane);
      }

      function delSel() {
        const s = S.sel;
        if (!s) return;
        if (s.type === 'link') S.topo.links.splice(s.id, 1);
        else { S.topo.nodes = S.topo.nodes.filter((n) => n.id !== s.id); S.topo.links = S.topo.links.filter((l) => l.a !== s.id && l.b !== s.id); }
        S.sel = null;
        S.dirty = true;
        draw();
      }
      async function save() { try { await api('/api/topology', S.topo); S.dirty = false; draw(); toast('Topology saved', 'ok'); } catch (e) { toast(`Could not save: ${e.message}`, 'bad'); } }
      async function job(title, path, body, saveFirst = true) {
        if (S.busy) return;
        S.busy = true;
        if (saveFirst && S.dirty) await save();
        await runWithLog(logEl, title, path, Object.assign({ name: S.topo.name }, body || {}));
        S.busy = false;
        refreshStatus();
      }
      async function refreshStatus() {
        if (!S.topo || !alive) return;
        try { S.status = await api(`/api/status?name=${encodeURIComponent(S.topo.name)}`); if (!(S.edit && S.dirty)) draw(); } catch (e) { /* ignore transient errors */ }
      }
      async function loadTopo(name) {
        S.topo = await api(`/api/topology?name=${encodeURIComponent(name)}`);
        S.sel = null;
        S.dirty = false;
        S.status = { nodes: {} };
        draw();
        refreshStatus();
      }

      $('#labsel', view).onchange = (e) => loadTopo(e.target.value).catch((er) => toast(er.message, 'bad'));
      $('#b-up', view).onclick = () => {
        // Deploy uses --reconfigure: containers are recreated and unsaved switch config is lost, so ask when the lab is already up.
        const live = S.status && S.status.running > 0;
        if (live && !window.confirm(`Lab ${S.topo.name} is already running (${S.status.running} nodes). Starting it again recreates all containers and erases configuration that has not been saved. Continue?`)) return;
        job(`Start ${S.topo.name}`, '/api/deploy', {});
      };
      $('#b-down', view).onclick = () => { if (window.confirm(`Delete all containers of lab ${S.topo.name}?`)) job(`Stop ${S.topo.name}`, '/api/destroy', {}); };
      $('#b-reset', view).onclick = () => job('Reset to factory state', '/api/reset', {});
      $('#b-edit', view).onclick = () => {
        S.edit = !S.edit;
        $('#b-edit', view).classList.toggle('on', S.edit);
        $('#editbar', view).classList.toggle('hide', !S.edit);
        S.addLink = null;
        $('#e-link', view).classList.remove('on');
        draw();
      };
      const addNode = (kind) => {
        const base = kind === 'switch' ? 'sw' : 'host';
        let i = 1;
        while (nodeById(base + i)) i += 1;
        const name = window.prompt('Node name', base + i);
        if (!name) return;
        if (nodeById(name)) { toast('Name already in use', 'bad'); return; }
        S.topo.nodes.push({ id: name, kind, x: 500 + Math.round(Math.random() * 80 - 40), y: 300 + Math.round(Math.random() * 80 - 40) });
        S.dirty = true;
        S.sel = { type: 'node', id: name };
        draw();
      };
      $('#e-sw', view).onclick = () => addNode('switch');
      $('#e-host', view).onclick = () => addNode('host');
      $('#e-link', view).onclick = () => { S.addLink = S.addLink ? null : { first: null }; $('#e-link', view).classList.toggle('on', !!S.addLink); paintHint(); };
      $('#e-del', view).onclick = delSel;
      $('#e-save', view).onclick = save;
      $('#e-new', view).onclick = async () => {
        const name = window.prompt('New lab name (letters/digits/-)', 'ncp-custom');
        if (!name) return;
        const subnet = window.prompt('Management subnet (must differ from other running labs)', '172.20.30.0/24');
        const t = { name, mgmt: { network: `${name}-mgmt`, subnet: subnet || '172.20.30.0/24' }, nodes: [{ id: 'leaf1', kind: 'switch', x: 350, y: 200 }, { id: 'leaf2', kind: 'switch', x: 650, y: 200 }, { id: 'host1', kind: 'host', x: 350, y: 420 }, { id: 'host2', kind: 'host', x: 650, y: 420 }], links: [{ a: 'leaf1', ap: 'swp1', b: 'leaf2', bp: 'swp1' }, { a: 'leaf1', ap: 'swp8', b: 'host1', bp: 'eth2' }, { a: 'leaf2', ap: 'swp8', b: 'host2', bp: 'eth2' }] };
        try {
          await api('/api/topology', t);
          const sel = $('#labsel', view);
          sel.insertAdjacentHTML('beforeend', `<option>${esc(name)}</option>`);
          sel.value = name;
          await loadTopo(name);
        } catch (e) { toast(e.message, 'bad'); }
      };
      $$('.tab', view).forEach((b) => { b.onclick = () => { S.tab = b.dataset.t; paintPane(); }; });

      loadTopo(first).catch((e) => toast(e.message, 'bad'));
      const timer = setInterval(() => { if (!S.busy && document.visibilityState === 'visible') refreshStatus(); }, 5000);
      return () => { alive = false; clearInterval(timer); };
    },
  };
}
