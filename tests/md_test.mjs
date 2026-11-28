// Node test for the Markdown renderer: node tests/md_test.mjs   (no dependencies; run by `make test` when node exists)
import assert from 'node:assert/strict';
import { render, inline, slugify } from '../ui/static/js/md.js';

const t = (name, fn) => { try { fn(); console.log('ok   -', name); } catch (e) { console.error('FAIL -', name, '\n', e.message); process.exitCode = 1; } };

t('inline code is escaped and protected from emphasis', () => {
  assert.equal(inline('`a<b>*c*`'), '<code>a&lt;b&gt;*c*</code>');
  assert.equal(inline('**bold** and *italic*'), '<strong>bold</strong> and <em>italic</em>');
});
t('identifiers with underscores are not italicised', () => {
  assert.ok(!inline('port mlx5_0 and mlx5_1').includes('<em>'));
});
t('links: external opens in new tab, javascript: is dropped', () => {
  assert.match(inline('[x](https://a.b/c)'), /target="_blank"/);
  assert.ok(!/<a |href=/.test(inline('[x](javascript:alert(1))')), 'unsafe scheme must not become a link');
  assert.match(inline('[unit](#/unit/d1-u1)'), /href="#\/unit\/d1-u1"/);
});
t('html is escaped', () => {
  assert.equal(inline('<script>alert(1)</script>'), '&lt;script&gt;alert(1)&lt;/script&gt;');
});
t('headings produce ids and a TOC list (h2/h3 only)', () => {
  const r = render('## Konsep Inti\n\n### Sub bagian\n\n#### kecil\n\n## Konsep Inti');
  assert.deepEqual(r.headings.map((h) => h.id), ['konsep-inti', 'sub-bagian', 'konsep-inti-2']);
});
t('tables render with header and body; pipes inside code are kept', () => {
  const r = render('| A | B |\n|---|---|\n| `x\\|y` | 2 |\n| 3 | `a | b` |');
  assert.match(r.html, /<th>A<\/th>/);
  assert.match(r.html, /<td><code>x\|y<\/code><\/td>/);
  assert.match(r.html, /<td><code>a \| b<\/code><\/td>/);
});
t('nested and ordered lists', () => {
  const r = render('- satu\n  - bersarang\n- dua\n\n3. tiga\n4. empat');
  assert.match(r.html, /<ul><li>satu<ul><li>bersarang<\/li><\/ul><\/li><li>dua<\/li><\/ul>/);
  assert.match(r.html, /<ol start="3">/);
});
t('fenced code: escaped, with comment and prompt highlighting', () => {
  const r = render('```bash\n# komentar\n$ nv config apply <x>\n```');
  assert.match(r.html, /class="c-com"/);
  assert.match(r.html, /class="c-prm"/);
  assert.match(r.html, /&lt;x&gt;/);
});
t('callouts and folds', () => {
  const r = render('> [!TIP] Title\n> body **important**\n\n:::try What is the SM?\nSubnet Manager.\n:::');
  assert.match(r.html, /callout tip/);
  assert.match(r.html, /<div class="co-t">Title<\/div>/);
  assert.match(r.html, /<details class="try"><summary>What is the SM\?<\/summary>/);
});
t('paragraph lines are joined; blockquote falls back', () => {
  assert.match(render('a\nb').html, /<p>a b<\/p>/);
  assert.match(render('> a quote').html, /<blockquote>/);
});
t('slugify', () => assert.equal(slugify('How it works: LID & GID'), 'how-it-works-lid-gid'));
t('indented fenced code inside a list item stays in the item, in reading order', () => {
  const r = render('1. Set the name:\n   ```bash\n   nv set system hostname leaf1\n   nv config apply\n   ```\n   Then check.\n2. Step two');
  assert.ok(!r.html.includes('```'), 'no raw fence must leak into the output');
  assert.match(r.html, /<li>Set the name:<div class="codeblock"/);
  assert.match(r.html, /nv set system hostname leaf1\nnv config apply/);
  assert.ok(r.html.indexOf('nv config apply') < r.html.indexOf('Then check.'), 'text after the code block stays after it');
  assert.match(r.html, /<li>Step two<\/li>/);
});
t('a fence indented by up to three spaces is still a code block at top level', () => {
  assert.match(render('  ```text\n  a\n  ```').html, /<pre/);
});
