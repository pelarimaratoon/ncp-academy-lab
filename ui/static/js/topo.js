// Live topology drawing (SVG) shared by the Lab page and the practice player.
const NS = 'http://www.w3.org/2000/svg';

function el(tag, attrs, parent) {
  const e = document.createElementNS(NS, tag);
  Object.keys(attrs).forEach((k) => e.setAttribute(k, attrs[k]));
  if (parent) parent.appendChild(e);
  return e;
}

export function ifState(status, node, port) {
  const s = status.nodes[node];
  return s && s.up && s.ifs && s.ifs[port] ? s.ifs[port] : null;
}

export function linkState(status, l) {
  const a = ifState(status, l.a, l.ap);
  const b = ifState(status, l.b, l.bp);
  if (!a || !b) return 'none';
  return a.state === 'UP' && b.state === 'UP' ? 'up' : 'down';
}

export function summarize(topo, status) {
  let nodesUp = 0;
  let bgpE = 0;
  let bgpT = 0;
  let linksUp = 0;
  topo.nodes.forEach((n) => {
    const s = status.nodes[n.id];
    if (s && s.up) nodesUp += 1;
    if (s && s.bgp) { bgpE += s.bgp.established; bgpT += s.bgp.total; }
  });
  topo.links.forEach((l) => { if (linkState(status, l) === 'up') linksUp += 1; });
  return { nodesUp, nodesTot: topo.nodes.length, bgpE, bgpT, linksUp, linksTot: topo.links.length };
}

export class Topo {
  constructor(svg, opts = {}) {
    this.svg = svg;
    this.o = Object.assign({ draggable: false, onSelect() {}, onMoved() {}, onLinkTarget: null }, opts);
    this.topo = { nodes: [], links: [] };
    this.status = { nodes: {} };
    this.sel = null;
    svg.innerHTML = `<defs>
      <pattern id="tgrid" width="28" height="28" patternUnits="userSpaceOnUse"><circle cx="1.5" cy="1.5" r="1.2" fill="var(--grid)"/></pattern>
      <linearGradient id="gsw" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="var(--swA)"/><stop offset="1" stop-color="var(--swB)"/></linearGradient>
      <linearGradient id="gho" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="var(--hoA)"/><stop offset="1" stop-color="var(--hoB)"/></linearGradient>
    </defs><rect width="1000" height="600" fill="url(#tgrid)"/><g class="gl"></g><g class="gn"></g>`;
    this.gl = svg.querySelector('.gl');
    this.gn = svg.querySelector('.gn');
  }

  set(topo, status, sel) {
    this.topo = topo;
    this.status = status || { nodes: {} };
    if (sel !== undefined) this.sel = sel;
    this.draw();
  }

  node(id) { return this.topo.nodes.find((n) => n.id === id); }

  draw() {
    const { topo, status, gl, gn } = this;
    gl.innerHTML = '';
    gn.innerHTML = '';
    topo.links.forEach((l, i) => {
      const a0 = this.node(l.a);
      const b0 = this.node(l.b);
      if (!a0 || !b0) return;
      const st = linkState(status, l);
      const sel = this.sel && this.sel.type === 'link' && this.sel.id === i;
      const same = topo.links.map((m, k) => [m, k]).filter(([m]) => (m.a === l.a && m.b === l.b) || (m.a === l.b && m.b === l.a));
      const idx = same.findIndex(([, k]) => k === i);
      const off = (idx - (same.length - 1) / 2) * 16;
      const dx = b0.x - a0.x;
      const dy = b0.y - a0.y;
      const len = Math.hypot(dx, dy) || 1;
      const ox = (-dy / len) * off;
      const oy = (dx / len) * off;
      const a = { x: a0.x + ox, y: a0.y + oy };
      const b = { x: b0.x + ox, y: b0.y + oy };
      const col = st === 'up' ? 'var(--ok)' : st === 'down' ? 'var(--bad)' : 'var(--line2)';
      el('line', { x1: a.x, y1: a.y, x2: b.x, y2: b.y, class: `lnk ${st}`, stroke: col, 'stroke-width': sel ? 6 : 3.2 }, gl);
      const hit = el('line', { x1: a.x, y1: a.y, x2: b.x, y2: b.y, class: 'hit' }, gl);
      hit.addEventListener('click', (e) => { e.stopPropagation(); this.o.onSelect({ type: 'link', id: i }); });
      [[a, b, l.ap], [b, a, l.bp]].forEach(([p, q, name]) => {
        const x = p.x + (q.x - p.x) * 0.2;
        const y = p.y + (q.y - p.y) * 0.2;
        const w = name.length * 6.2 + 10;
        el('rect', { x: x - w / 2, y: y - 9, width: w, height: 15, rx: 7, fill: 'var(--panel)', stroke: 'var(--line2)', 'stroke-width': 1 }, gl);
        el('text', { x, y: y + 2, class: 'port', 'text-anchor': 'middle' }, gl).textContent = name;
      });
    });
    topo.nodes.forEach((n) => {
      const st = status.nodes[n.id] || { up: false, ifs: {} };
      const isSel = this.sel && this.sel.type === 'node' && this.sel.id === n.id;
      const g = el('g', { class: `node${isSel ? ' sel' : ''}`, transform: `translate(${n.x},${n.y})`, tabindex: 0, role: 'button', 'aria-label': n.id }, gn);
      const sw = n.kind === 'switch';
      if (sw) {
        el('rect', { class: 'body', x: -58, y: -27, width: 116, height: 54, rx: 14, fill: 'url(#gsw)', stroke: 'var(--cyan)', 'stroke-width': 2 }, g);
        const upPorts = Object.keys(st.ifs || {}).filter((k) => /^swp/.test(k) && st.ifs[k].state === 'UP').length;
        for (let i = 0; i < 8; i += 1) el('rect', { x: -42 + i * 11, y: 14, width: 7, height: 5, rx: 1.5, fill: st.up ? (i < upPorts ? 'var(--ok)' : 'var(--mute)') : 'var(--line2)', opacity: 0.9 }, g);
      } else {
        el('rect', { class: 'body', x: -50, y: -24, width: 100, height: 48, rx: 24, fill: 'url(#gho)', stroke: 'var(--ok)', 'stroke-width': 2 }, g);
      }
      el('text', { y: sw ? -3 : 4, class: 'nm', 'text-anchor': 'middle' }, g).textContent = n.id;
      const cx = sw ? 46 : 36;
      const cy = sw ? -16 : -17;
      if (st.up) el('circle', { class: 'pulse', cx, cy, r: 5, fill: 'var(--ok)' }, g);
      el('circle', { cx, cy, r: 5, fill: st.up ? 'var(--ok)' : 'var(--faint)' }, g);
      const sub = sw ? (st.bgp ? `BGP ${st.bgp.established}/${st.bgp.total}` : 'switch')
        : ((st.ifs && Object.entries(st.ifs).filter(([k, v]) => /^eth[1-9]/.test(k) && v.addrs.length).map(([, v]) => v.addrs[0])[0]) || 'host');
      el('text', { y: sw ? 44 : 40, class: 'sub', 'text-anchor': 'middle' }, g).textContent = sub;
      g.addEventListener('mousedown', (e) => this.down(e, n));
      g.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); this.o.onSelect({ type: 'node', id: n.id }); } });
    });
  }

  down(e, n) {
    e.preventDefault();
    if (this.o.onLinkTarget && this.o.onLinkTarget(n)) return;
    this.o.onSelect({ type: 'node', id: n.id });
    if (!this.o.draggable) return;
    const svg = this.svg;
    const pt = svg.createSVGPoint();
    let moved = false;
    const mv = (ev) => {
      pt.x = ev.clientX;
      pt.y = ev.clientY;
      const p = pt.matrixTransform(svg.getScreenCTM().inverse());
      n.x = Math.round(Math.max(60, Math.min(940, p.x)));
      n.y = Math.round(Math.max(40, Math.min(560, p.y)));
      moved = true;
      this.draw();
    };
    const up = () => {
      window.removeEventListener('mousemove', mv);
      window.removeEventListener('mouseup', up);
      if (moved) this.o.onMoved();
    };
    window.addEventListener('mousemove', mv);
    window.addEventListener('mouseup', up);
  }
}
