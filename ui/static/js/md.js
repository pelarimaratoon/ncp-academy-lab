// Small Markdown renderer for the NCP Academy lessons. Pure functions (no DOM), so it can be tested with node.
// Supported: headings, paragraphs, **bold**, *italic*, `code`, links, images, lists (nested, task), tables,
// fenced code (```bash, ```diagram ...), blockquotes, callouts (> [!TIP] Title), and ":::try Title ... :::" folds.

export const esc = (s) => String(s ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

export function slugify(text) {
  const s = String(text).toLowerCase().replace(/[`*_]/g, '').replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '');
  return s || 'section';
}

const CALLOUTS = {
  NOTE: ['note', 'Note'], TIP: ['tip', 'Tip'], WARNING: ['warning', 'Warning'], ANALOGY: ['analogy', 'Analogy'],
  EXAM: ['exam', 'Exam focus'], LAB: ['lab', 'In this lab'],
};

function safeUrl(u) { return /^(https?:\/\/|#|\/|mailto:)/i.test(u); }

export function inline(src) {
  const codes = [];
  let s = String(src).replace(/`([^`]+)`/g, (_, c) => { codes.push(c); return `\u0000${codes.length - 1}\u0000`; });
  s = esc(s);
  s = s.replace(/!\[([^\]]*)\]\(([^)\s]+)\)/g, (m, a, u) => (safeUrl(u) ? `<img src="${u}" alt="${a}" loading="lazy">` : a));
  s = s.replace(/\[([^\]]+)\]\(([^)\s]+)\)/g, (m, t, u) => {
    if (!safeUrl(u)) return t;
    const ext = /^https?:/i.test(u);
    return `<a href="${u}"${ext ? ' target="_blank" rel="noopener noreferrer"' : ''}>${t}</a>`;
  });
  s = s.replace(/\*\*([^*]+?)\*\*/g, '<strong>$1</strong>');
  s = s.replace(/(^|[\s(>])\*([^*\s][^*]*?)\*(?=[\s).,;:!?<]|$)/g, '$1<em>$2</em>');
  return s.replace(/\u0000(\d+)\u0000/g, (_, i) => `<code>${esc(codes[Number(i)])}</code>`);
}

function highlight(lang, text) {
  const shellish = /^(bash|sh|nv|shell|console|text|yaml|conf|)$/i.test(lang);
  return text.split('\n').map((line) => {
    const e = esc(line);
    if (!shellish) return e;
    if (/^\s*#/.test(line)) return `<span class="c-com">${e}</span>`;
    const m = line.match(/^(\s*)(\$ |# )(.*)$/);
    if (m && m[2] === '$ ') return `${esc(m[1])}<span class="c-prm">$ </span>${esc(m[3])}`;
    return e;
  }).join('\n');
}

function codeblock(lang, text) {
  const diagram = lang === 'diagram';
  const label = diagram ? 'diagram' : (lang || 'text');
  return `<div class="codeblock${diagram ? ' diagram' : ''}"><div class="cb-head"><span>${esc(label)}</span><button class="copy" type="button" data-copy>Copy</button></div><pre><code>${highlight(lang, text)}</code></pre></div>`;
}

function splitRow(line) {
  let s = line.trim();
  if (s.startsWith('|')) s = s.slice(1);
  if (s.endsWith('|') && !s.endsWith('\\|')) s = s.slice(0, -1);
  const cells = [];
  let cur = '';
  let tick = false;
  for (let i = 0; i < s.length; i += 1) {
    const c = s[i];
    if (c === '`') tick = !tick;
    if (c === '\\' && s[i + 1] === '|') { cur += '|'; i += 1; continue; }
    if (c === '|' && !tick) { cells.push(cur.trim()); cur = ''; continue; }
    cur += c;
  }
  cells.push(cur.trim());
  return cells;
}

const LIST_RE = /^(\s*)([-*+]|\d+\.)\s+(.*)$/;
const SEP_RE = /^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$/;

function parseList(lines, start) {
  const first = lines[start].match(LIST_RE);
  const indent = first[1].length;
  const ordered = /\d/.test(first[2]);
  const startNum = ordered ? parseInt(first[2], 10) : 1;
  const items = [];
  let i = start;
  while (i < lines.length) {
    const m = lines[i].match(LIST_RE);
    if (!m || m[1].length < indent) break;
    if (m[1].length > indent) {
      const sub = parseList(lines, i);
      if (items.length) items[items.length - 1].sub += sub.html;
      i = sub.next;
      continue;
    }
    if (/\d/.test(m[2]) !== ordered) break;
    const item = { text: m[3], sub: '' };
    items.push(item);
    i += 1;
    // Continuation lines belong to the item. An indented ``` fence becomes a code block inside the item, and text
    // that follows a code block becomes its own paragraph so the reading order is kept.
    let para = [];
    let afterBlock = false;
    const flush = () => { if (para.length) { item.sub += `<p>${inline(para.join(' '))}</p>`; para = []; } };
    while (i < lines.length && /^\s+\S/.test(lines[i]) && !LIST_RE.test(lines[i]) && lines[i].search(/\S/) > indent) {
      const fm = lines[i].match(/^(\s+)```\s*([\w+-]*)\s*$/);
      if (fm) {
        flush();
        const pad = fm[1].length;
        const buf = [];
        i += 1;
        while (i < lines.length && !/^\s*```\s*$/.test(lines[i])) { buf.push(lines[i].replace(new RegExp(`^ {0,${pad}}`), '')); i += 1; }
        i += 1;
        item.sub += codeblock(fm[2], buf.join('\n'));
        afterBlock = true;
        continue;
      }
      if (afterBlock) para.push(lines[i].trim()); else item.text += ` ${lines[i].trim()}`;
      i += 1;
    }
    flush();
    if (i + 1 < lines.length && /^\s*$/.test(lines[i]) && LIST_RE.test(lines[i + 1]) && lines[i + 1].match(LIST_RE)[1].length >= indent) i += 1;
  }
  const tag = ordered ? 'ol' : 'ul';
  const html = `<${tag}${ordered && startNum !== 1 ? ` start="${startNum}"` : ''}>${items.map((it) => {
    const t = it.text.match(/^\[( |x|X)\]\s+(.*)$/);
    const body = t ? `<input type="checkbox" disabled${t[1] !== ' ' ? ' checked' : ''}> ${inline(t[2])}` : inline(it.text);
    return `<li>${body}${it.sub}</li>`;
  }).join('')}</${tag}>`;
  return { html, next: i };
}

const isBlockStart = (l) => /^```/.test(l) || /^#{1,4}\s/.test(l) || /^>/.test(l) || LIST_RE.test(l) || /^:::/.test(l) || /^\s*(-{3,}|\*{3,})\s*$/.test(l);

export function render(md) {
  const lines = String(md).replace(/\r\n?/g, '\n').split('\n');
  const out = [];
  const headings = [];
  const used = new Set();
  let i = 0;
  while (i < lines.length) {
    const line = lines[i];
    if (/^\s*$/.test(line)) { i += 1; continue; }
    let m = line.match(/^ {0,3}```\s*([\w+-]*)\s*$/);
    if (m) {
      const buf = [];
      i += 1;
      while (i < lines.length && !/^ {0,3}```\s*$/.test(lines[i])) { buf.push(lines[i]); i += 1; }
      i += 1;
      out.push(codeblock(m[1], buf.join('\n')));
      continue;
    }
    m = line.match(/^:::(\w+)\s*(.*)$/);
    if (m) {
      const buf = [];
      i += 1;
      while (i < lines.length && !/^:::\s*$/.test(lines[i])) { buf.push(lines[i]); i += 1; }
      i += 1;
      const inner = render(buf.join('\n'));
      out.push(`<details class="try"><summary>${inline(m[2] || 'Try answering first')}</summary><div>${inner.html}</div></details>`);
      continue;
    }
    m = line.match(/^(#{1,4})\s+(.*?)\s*#*\s*$/);
    if (m) {
      const level = m[1].length;
      const text = m[2];
      let id = slugify(text);
      let n = 2;
      while (used.has(id)) { id = `${slugify(text)}-${n}`; n += 1; }
      used.add(id);
      if (level === 2 || level === 3) headings.push({ level, text: text.replace(/[`*]/g, ''), id });
      out.push(`<h${level} id="${id}">${inline(text)}</h${level}>`);
      i += 1;
      continue;
    }
    if (/^\s*(-{3,}|\*{3,})\s*$/.test(line)) { out.push('<hr>'); i += 1; continue; }
    if (line.includes('|') && i + 1 < lines.length && SEP_RE.test(lines[i + 1]) && lines[i + 1].includes('-')) {
      const head = splitRow(line);
      const aligns = splitRow(lines[i + 1]).map((c) => (/^:-+:$/.test(c) ? 'center' : /-:$/.test(c) ? 'right' : ''));
      i += 2;
      const rows = [];
      while (i < lines.length && lines[i].includes('|') && !/^\s*$/.test(lines[i])) { rows.push(splitRow(lines[i])); i += 1; }
      const cell = (tag, c, k) => `<${tag}${aligns[k] ? ` style="text-align:${aligns[k]}"` : ''}>${inline(c)}</${tag}>`;
      out.push(`<div class="tblwrap"><table><thead><tr>${head.map((c, k) => cell('th', c, k)).join('')}</tr></thead><tbody>${rows.map((r) => `<tr>${head.map((_, k) => cell('td', r[k] ?? '', k)).join('')}</tr>`).join('')}</tbody></table></div>`);
      continue;
    }
    if (/^>/.test(line)) {
      const buf = [];
      while (i < lines.length && /^>/.test(lines[i])) { buf.push(lines[i].replace(/^>\s?/, '')); i += 1; }
      const cm = buf[0] && buf[0].match(/^\[!(\w+)\]\s*(.*)$/);
      if (cm && CALLOUTS[cm[1].toUpperCase()]) {
        const [cls, label] = CALLOUTS[cm[1].toUpperCase()];
        out.push(`<aside class="callout ${cls}"><div class="co-t">${esc(cm[2] || label)}</div>${render(buf.slice(1).join('\n')).html}</aside>`);
      } else {
        out.push(`<blockquote>${render(buf.join('\n')).html}</blockquote>`);
      }
      continue;
    }
    if (LIST_RE.test(line)) {
      const res = parseList(lines, i);
      out.push(res.html);
      i = res.next;
      continue;
    }
    const buf = [line.trim()];
    i += 1;
    while (i < lines.length && !/^\s*$/.test(lines[i]) && !isBlockStart(lines[i]) && !(lines[i].includes('|') && i + 1 < lines.length && SEP_RE.test(lines[i + 1]))) { buf.push(lines[i].trim()); i += 1; }
    out.push(`<p>${inline(buf.join(' '))}</p>`);
  }
  return { html: out.join('\n'), headings };
}
