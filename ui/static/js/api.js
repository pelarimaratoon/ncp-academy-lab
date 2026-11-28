// Talking to ui/server.py. Every call carries the per-run token that the server put in the page.
import { toast } from './util.js';

const meta = document.querySelector('meta[name="ncp-token"]');
export const TOKEN = meta ? meta.content : '';

export async function api(path, body) {
  const opt = body === undefined
    ? { headers: { 'X-Token': TOKEN } }
    : { method: 'POST', headers: { 'X-Token': TOKEN, 'Content-Type': 'application/json' }, body: JSON.stringify(body) };
  const r = await fetch(path, opt);
  let j = {};
  try { j = await r.json(); } catch (e) { /* non-JSON error page */ }
  if (!r.ok) throw new Error(j.error || `HTTP ${r.status}`);
  return j;
}

const memo = new Map();
export function cached(key, fn) {
  if (!memo.has(key)) memo.set(key, fn().catch((e) => { memo.delete(key); throw e; }));
  return memo.get(key);
}
export const forget = (key) => memo.delete(key);

export const getCourse = () => cached('course', () => api('/api/academy/course'));
export const getUnit = (id) => cached(`unit:${id}`, () => api(`/api/academy/unit?id=${encodeURIComponent(id)}`));
export const getGlossary = () => cached('glossary', () => api('/api/academy/glossary'));
export const getCommands = () => cached('commands', () => api('/api/academy/commands'));
export const getQuizBank = () => cached('quizbank', () => api('/api/academy/quizbank'));
export const getSearch = () => cached('search', () => api('/api/academy/search'));
export const getGuide = (name) => cached(`guide:${name}`, () => api(`/api/academy/guide?name=${encodeURIComponent(name)}`));
export const getGuides = () => cached('guides', () => api('/api/academy/guides'));
export const getCurriculum = () => api('/api/curriculum');
export const getUC = (id) => api(`/api/uc?id=${id}`);
export const getLabStatus = () => api('/api/lab/status');

// Start a background job on the server and follow its log until it ends. onLog(text, done, rc).
export async function runJob(path, body, onLog) {
  const { job } = await api(path, body);
  for (;;) {
    const j = await api(`/api/job?id=${job}`);
    if (onLog) onLog(j.output.replace(/\x1b\[[0-9;]*m/g, ''), j.done, j.rc);
    if (j.done) return j;
    await new Promise((res) => setTimeout(res, 1000));
  }
}

export function reportError(e) { toast(e && e.message ? e.message : String(e), 'bad'); }
