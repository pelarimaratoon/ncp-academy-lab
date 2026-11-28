// Learning progress, kept in this browser (localStorage) with export/import. No server involved.
import { todayStr } from './util.js';

const KEY = 'ncp.academy.v1';
const listeners = new Set();

const blank = () => ({ v: 1, read: {}, quiz: {}, practice: {}, activity: {}, cards: {}, exams: [], settings: { theme: 'system' }, legacyImported: false });

function load() {
  try {
    const raw = localStorage.getItem(KEY);
    if (raw) return Object.assign(blank(), JSON.parse(raw));
  } catch (e) { /* storage blocked or corrupt: start fresh */ }
  return blank();
}

let S = load();

function persist() {
  try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) { /* ignore */ }
  listeners.forEach((fn) => fn(S));
}

function bump() {
  const d = todayStr();
  S.activity[d] = (S.activity[d] || 0) + 1;
}

// One-time import of what the old UI stored (ncp.done = [use case ids], ncp.steps.<id> = [bool]).
function importLegacy() {
  if (S.legacyImported) return;
  try {
    const done = JSON.parse(localStorage.getItem('ncp.done') || '[]');
    done.forEach((id) => { S.practice[id] = Object.assign({ steps: [] }, S.practice[id], { done: true }); });
    for (let i = 0; i < localStorage.length; i += 1) {
      const k = localStorage.key(i);
      const m = k && k.match(/^ncp\.steps\.(\d+)$/);
      if (m) S.practice[m[1]] = Object.assign({ done: false }, S.practice[m[1]], { steps: JSON.parse(localStorage.getItem(k)) });
    }
  } catch (e) { /* ignore */ }
  S.legacyImported = true;
  persist();
}

export function applyTheme() {
  const t = S.settings.theme || 'system';
  const light = t === 'light' || (t === 'system' && !!window.matchMedia && matchMedia('(prefers-color-scheme: light)').matches);
  document.documentElement.dataset.theme = light ? 'light' : 'dark';
}

export const store = {
  get s() { return S; },
  on(fn) { listeners.add(fn); return () => listeners.delete(fn); },
  isRead: (id) => !!S.read[id],
  markRead(id, on = true) { if (on) { S.read[id] = todayStr(); bump(); } else delete S.read[id]; persist(); },
  quiz: (id) => S.quiz[id] || null,
  quizPassed: (id) => !!S.quiz[id] && S.quiz[id].best >= 70,
  saveQuiz(id, pct, correct, total) {
    const prev = S.quiz[id];
    S.quiz[id] = { best: Math.max(pct, prev ? prev.best : 0), last: pct, correct, total, attempts: (prev ? prev.attempts : 0) + 1, at: todayStr() };
    bump();
    persist();
  },
  practice: (id) => S.practice[id] || { done: false, steps: [] },
  practiceDone: (id) => !!(S.practice[id] && S.practice[id].done),
  setStep(id, i, on) {
    const p = Object.assign({ done: false, steps: [] }, S.practice[id]);
    p.steps = p.steps.slice();
    p.steps[i] = on;
    S.practice[id] = p;
    if (on) bump();
    persist();
  },
  setPracticeDone(id, on) {
    S.practice[id] = Object.assign({ steps: [] }, S.practice[id], { done: on, at: todayStr() });
    if (on) bump();
    persist();
  },
  setting: (k) => S.settings[k],
  setSetting(k, v) { S.settings[k] = v; persist(); },
  card: (id) => S.cards[id] || null,
  saveCard(id, c) { S.cards[id] = c; bump(); persist(); },
  addExam(e) { S.exams.push(e); bump(); persist(); },
  streak() {
    let n = 0;
    const d = new Date();
    if (!S.activity[todayStr(d)]) d.setDate(d.getDate() - 1);
    while (S.activity[todayStr(d)]) { n += 1; d.setDate(d.getDate() - 1); }
    return n;
  },
  exportJson: () => JSON.stringify(S, null, 1),
  importJson(text) {
    const o = JSON.parse(text);
    if (!o || typeof o !== 'object' || o.v !== 1) throw new Error('This file is not an NCP Academy progress export');
    S = Object.assign(blank(), o);
    persist();
  },
  reset() { S = blank(); S.legacyImported = true; persist(); },
  importLegacy,
};

importLegacy();
