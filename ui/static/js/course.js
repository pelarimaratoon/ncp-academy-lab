// Course model: modules/units from the server plus derived progress (read / practice / quiz).
import { api, getCourse, getCurriculum, cached, forget } from './api.js';
import { store } from './store.js';

let C = null;
let flat = [];
let byId = {};

export async function loadCourse() {
  C = await getCourse();
  flat = [];
  byId = {};
  C.modules.forEach((m) => m.units.forEach((u) => {
    u.module = m.id;
    u.moduleTitle = m.title;
    u.moduleLabel = m.label;
    flat.push(u);
    byId[u.id] = u;
  }));
  return C;
}

export const course = () => C;
export const units = () => flat;
export const unitMeta = (id) => byId[id] || null;
export const moduleOf = (id) => (C ? C.modules.find((m) => m.id === id) : null);

export function neighbors(id) {
  const i = flat.findIndex((u) => u.id === id);
  return { prev: i > 0 ? flat[i - 1] : null, next: i >= 0 && i < flat.length - 1 ? flat[i + 1] : null };
}

export function status(u) {
  const q = store.quiz(u.id);
  const read = store.isRead(u.id);
  const passed = !!q && q.best >= 70;
  const pracTotal = (u.practice || []).length;
  const pracDone = (u.practice || []).filter((id) => store.practiceDone(id)).length;
  return { read, quiz: q, passed, pracTotal, pracDone, mastered: read && passed };
}

export function moduleStats(m) {
  let mastered = 0;
  let minutes = 0;
  m.units.forEach((u) => { if (status(u).mastered) mastered += 1; minutes += u.minutes || 0; });
  return { n: m.units.length, mastered, minutes };
}

export function overall() {
  let mastered = 0;
  let quizSum = 0;
  let quizN = 0;
  const pr = new Set();
  flat.forEach((u) => {
    const s = status(u);
    if (s.mastered) mastered += 1;
    if (s.quiz) { quizSum += s.quiz.best; quizN += 1; }
    (u.practice || []).forEach((id) => pr.add(id));
  });
  const practiceDone = [...pr].filter((id) => store.practiceDone(id)).length;
  return { units: flat.length, mastered, practiceTotal: pr.size, practiceDone, avgQuiz: quizN ? Math.round(quizSum / quizN) : 0, quizN };
}

// The one thing to do next: first unit (in course order) that is not mastered yet.
export function nextStep() {
  for (const u of flat) {
    const s = status(u);
    if (s.mastered) continue;
    if (!s.read) return { unit: u, label: 'Read the theory', href: `#/unit/${u.id}`, kind: 'theory' };
    if (s.pracTotal && s.pracDone === 0) return { unit: u, label: 'Do the practice', href: `#/unit/${u.id}/practice`, kind: 'practice' };
    return { unit: u, label: 'Take the quiz', href: `#/unit/${u.id}/quiz`, kind: 'quiz' };
  }
  return null;
}

// Use cases (the hands-on catalogue) with the last verification status.
export const getUCs = () => cached('uc', () => getCurriculum());
export const refreshUCs = () => forget('uc');
export async function ucMap() {
  const d = await getUCs();
  const m = {};
  d.items.forEach((i) => { m[i.id] = i; });
  return { levels: d.levels, items: d.items, byId: m };
}

export { api };
