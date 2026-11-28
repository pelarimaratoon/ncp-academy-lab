// NCP Academy: app shell (navigation, theme, search, lab status) and route table.
import { $, $$, icon, copyText, toast } from './util.js';
import { route, start, onRoute } from './router.js';
import { store, applyTheme } from './store.js';
import { loadCourse, overall } from './course.js';
import { getLabStatus } from './api.js';
import { openSearch } from './pages/search.js';
import home from './pages/home.js';
import path from './pages/path.js';
import unit from './pages/unit.js';
import { practiceList, practicePlayer, guidePage } from './pages/practice.js';
import lab from './pages/lab.js';
import exam from './pages/exam.js';
import { reference } from './pages/reference.js';
import progress from './pages/progress.js';
import settings from './pages/settings.js';

const NAV = [
  ['#/', 'home', 'Home', '/'],
  ['#/path', 'path', 'Learning path', '/path'],
  ['#/practice', 'flask', 'Practice', '/practice'],
  ['#/lab', 'server', 'Live lab', '/lab'],
  ['#/exam', 'target', 'Practice exam', '/exam'],
  ['#/ref', 'book', 'Reference', '/ref'],
  ['#/progress', 'chart', 'Progress', '/progress'],
  ['#/settings', 'sliders', 'Settings', '/settings'],
];

function buildChrome() {
  $('#nav').innerHTML = NAV.map(([href, ic, label]) => `<a href="${href}" data-nav="${href}">${icon(ic, 18)}<span>${label}</span><span class="count" data-count="${href}"></span></a>`).join('');
  $('#burger').innerHTML = icon('menu', 20);
  $('#searchico').innerHTML = icon('search', 16);
  $('#themebtn').innerHTML = icon('moon', 18);
  $('#burger').onclick = () => $('#side').classList.toggle('open');
  $('#themebtn').onclick = () => {
    const dark = document.documentElement.dataset.theme === 'dark';
    store.setSetting('theme', dark ? 'light' : 'dark');
    applyTheme();
  };
  $('#searchbtn').onclick = () => openSearch();
  $('#labchip').onclick = () => { location.hash = '#/lab'; };
  document.addEventListener('keydown', (e) => {
    const tag = (document.activeElement && document.activeElement.tagName) || '';
    if ((e.key === 'k' && (e.metaKey || e.ctrlKey)) || (e.key === '/' && !/INPUT|TEXTAREA|SELECT/.test(tag))) { e.preventDefault(); openSearch(); }
  });
  document.addEventListener('click', (e) => {
    const cp = e.target.closest('[data-copy]');
    if (cp) {
      const pre = cp.closest('.codeblock') && cp.closest('.codeblock').querySelector('pre');
      if (pre) copyText(pre.textContent);
      return;
    }
    const sc = e.target.closest('[data-scroll]');
    if (sc) {
      e.preventDefault();
      const el = document.getElementById(sc.dataset.scroll);
      if (el) el.scrollIntoView({ behavior: 'smooth', block: 'start' });
      return;
    }
    if (e.target.closest('#nav a')) $('#side').classList.remove('open');
  });
  onRoute((p) => {
    $$('#nav a').forEach((a) => {
      const h = a.dataset.nav.slice(1);
      const on = h === '/' ? p === '/' : p === h || p.startsWith(`${h}/`) || (h === '/path' && p.startsWith('/unit'));
      a.classList.toggle('on', on);
    });
  });
}

function updateCounts() {
  try {
    const o = overall();
    const el = $('[data-count="#/path"]');
    if (el) el.textContent = `${o.mastered}/${o.units}`;
  } catch (e) { /* course not loaded yet */ }
}

async function refreshLab() {
  const dot = $('#labdot');
  try {
    const s = await getLabStatus();
    window.dispatchEvent(new CustomEvent('labstatus', { detail: s }));
    const b = s.bootcamp;
    if (!s.docker) { dot.className = 'dot bad'; $('#labtitle').textContent = 'Docker is not running'; $('#labsub').textContent = 'Start Docker Desktop'; return; }
    if (b.total && b.running === b.total) { dot.className = 'dot ok'; $('#labtitle').textContent = 'Bootcamp lab is running'; $('#labsub').textContent = `${b.running}/${b.total} nodes up`; }
    else if (b.running > 0) { dot.className = 'dot warn'; $('#labtitle').textContent = 'Lab partly running'; $('#labsub').textContent = `${b.running}/${b.total} nodes up`; }
    else { dot.className = 'dot'; $('#labtitle').textContent = 'Lab is not running'; $('#labsub').textContent = 'Click to start'; }
  } catch (e) {
    dot.className = 'dot bad';
    $('#labtitle').textContent = 'Server unreachable';
    $('#labsub').textContent = 'run: make ui';
  }
}

async function main() {
  applyTheme();
  buildChrome();
  route('/', home);
  route('/path', path);
  route('/unit/:id', unit);
  route('/unit/:id/:tab', unit);
  route('/practice', practiceList);
  route('/practice/:id', practicePlayer);
  route('/guide/:name', guidePage);
  route('/lab', lab);
  route('/exam', exam);
  route('/ref', reference);
  route('/ref/:tab', reference);
  route('/progress', progress);
  route('/settings', settings);
  try { await loadCourse(); } catch (e) { toast(`Could not load the course: ${e.message}`, 'bad'); }
  updateCounts();
  store.on(updateCounts);
  start($('#main-content'));
  refreshLab();
  setInterval(() => { if (document.visibilityState === 'visible') refreshLab(); }, 8000);
  window.addEventListener('lab-refresh', refreshLab);
}

main();
