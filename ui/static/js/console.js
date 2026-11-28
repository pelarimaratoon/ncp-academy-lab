// A small command console: pick a target (node), type one command, see the output.
// The server runs one command per request (docker exec), so this is not an interactive terminal.
import { esc } from './util.js';

const history = new Map(); // target key -> text

export function makeConsole(root, cfg) {
  // cfg: { targets: [{id,label}], exec(targetId, cmd) -> Promise<string>, quick(targetId) -> [[label, cmd]], title }
  let target = cfg.targets[0] ? cfg.targets[0].id : '';
  const key = (t) => `${cfg.key || 'c'}:${t}`;

  function paint() {
    const q = (cfg.quick ? cfg.quick(target) : []) || [];
    root.innerHTML = `<div class="console">
      <div class="console-bar"><span class="led"><i></i><i></i><i></i></span>
        <select aria-label="Target node">${cfg.targets.map((t) => `<option value="${esc(t.id)}"${t.id === target ? ' selected' : ''}>${esc(t.label || t.id)}</option>`).join('')}</select>
        <span class="grow"></span><button class="btn sm ghost" data-clear type="button" style="color:#8da1ba">clear</button></div>
      <pre class="console-out" tabindex="0" aria-live="polite"></pre>
      <div class="console-quick">${q.map((x, i) => `<button type="button" data-q="${i}">${esc(x[0])}</button>`).join('')}</div>
      <div class="console-in"><span>$</span><input type="text" autocomplete="off" spellcheck="false" placeholder="type a command on ${esc(target)}, then press Enter" aria-label="Command"></div></div>`;
    const out = root.querySelector('.console-out');
    out.innerHTML = history.get(key(target)) || '<span style="color:#5b6d85">Pick a quick command below or type your own.</span>';
    out.scrollTop = out.scrollHeight;
    const input = root.querySelector('input');
    const append = (html) => {
      history.set(key(target), ((history.get(key(target)) || '') + html).slice(-60000));
      out.innerHTML = history.get(key(target));
      out.scrollTop = out.scrollHeight;
    };
    const run = async (cmd) => {
      const tgt = target;
      append(`<span class="prm">${esc(tgt)} $</span> ${esc(cmd)}\n`);
      try { const o = await cfg.exec(tgt, cmd); if (tgt === target) append(`${esc(o)}\n`); else history.set(key(tgt), `${history.get(key(tgt)) || ''}${esc(o)}\n`); } catch (e) { append(`<span class="err">error: ${esc(e.message)}</span>\n`); }
    };
    root.querySelector('select').onchange = (e) => { target = e.target.value; paint(); };
    root.querySelector('[data-clear]').onclick = () => { history.delete(key(target)); paint(); };
    root.querySelectorAll('[data-q]').forEach((b) => { b.onclick = () => run(q[Number(b.dataset.q)][1]); });
    input.onkeydown = (e) => { if (e.key === 'Enter' && input.value.trim()) { run(input.value); input.value = ''; } };
  }

  paint();
  return {
    select(id) { if (cfg.targets.some((t) => t.id === id)) { target = id; paint(); } },
    setTargets(targets) { cfg.targets = targets; if (!targets.some((t) => t.id === target)) target = targets[0] ? targets[0].id : ''; paint(); },
    focus() { const i = root.querySelector('input'); if (i) i.focus(); },
  };
}

export const SWITCH_QUICK = [['BGP', "vtysh -c 'show bgp summary'"], ['Routes', "vtysh -c 'show ip route'"], ['EVPN', "vtysh -c 'show evpn vni'"], ['Bridge', 'bridge vlan show'],
  ['Link', 'ip -br link'], ['Address', 'ip -br addr'], ['nv diff', 'nv config diff'], ['LLDP', 'lldpctl | head -30']];
export const HOST_QUICK = [['Address', 'ip -br addr'], ['Routes', 'ip route'], ['Neighbors', 'ip neigh'], ['Ping gateway', "ping -c 2 -W 1 $(ip route | awk '/default/{print $3}' | head -1)"]];
export const IB_QUICK = [['ibstat', 'ibstat'], ['iblinkinfo', 'iblinkinfo | head -30'], ['ibhosts', 'ibhosts'], ['ibswitches', 'ibswitches'], ['sminfo', 'sminfo'], ['perfquery', 'perfquery']];
