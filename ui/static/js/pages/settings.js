// Settings: theme, and backup/restore of the progress stored in this browser.
import { $, toast } from '../util.js';
import { store, applyTheme } from '../store.js';

export default async function settings() {
  const theme = store.setting('theme') || 'system';
  const opt = (v, cur, l) => `<option value="${v}"${v === cur ? ' selected' : ''}>${l}</option>`;
  return {
    title: 'Settings',
    html: `<div class="page narrow"><div class="page-head"><div class="eyebrow">Preferences</div><h1>Settings</h1></div>
      <div class="card pad stack">
        <div class="row"><div class="grow"><b>Theme</b><div class="muted" style="font-size:13px">Dark, light, or follow the system.</div></div><select id="s-theme" aria-label="Theme">${opt('system', theme, 'Follow system')}${opt('dark', theme, 'Dark')}${opt('light', theme, 'Light')}</select></div></div>
      <div class="card pad stack" style="margin-top:14px"><div><b>Progress data</b><div class="muted" style="font-size:13px">Stored only in this browser (same address and port). Export it for a backup or to move to another browser.</div></div>
        <div class="row"><button class="btn" id="s-exp" type="button">Export progress</button><label class="btn" style="cursor:pointer">Import progress<input type="file" id="s-imp" accept="application/json" class="sr-only"></label><button class="btn danger" id="s-reset" type="button">Delete all progress</button></div></div>
      <div class="card pad" style="margin-top:14px"><b>Legacy UI</b><div class="muted" style="font-size:13px;margin-bottom:8px">The previous interface (one screen with the topology and the list of 116 use cases) is still available if you need it.</div><a class="btn" href="/legacy">Open the legacy UI</a></div></div>`,
    mount(view) {
      $('#s-theme', view).onchange = (e) => { store.setSetting('theme', e.target.value); applyTheme(); };
      $('#s-exp', view).onclick = () => {
        const a = document.createElement('a');
        a.href = URL.createObjectURL(new Blob([store.exportJson()], { type: 'application/json' }));
        a.download = `ncp-academy-progress-${new Date().toLocaleDateString('sv-SE')}.json`;
        a.click();
        setTimeout(() => URL.revokeObjectURL(a.href), 1000);
      };
      $('#s-imp', view).onchange = async (e) => {
        const f = e.target.files[0];
        if (!f) return;
        try { store.importJson(await f.text()); toast('Progress imported', 'ok'); } catch (er) { toast(er.message, 'bad'); }
      };
      $('#s-reset', view).onclick = () => { if (window.confirm('Delete all learning progress in this browser? This cannot be undone.')) { store.reset(); toast('Progress deleted', 'ok'); } };
      return null;
    },
  };
}
