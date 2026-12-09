// Year Wrapped: shared helpers for story.js and vs.js.
// Data is the open wrapped.json format: https://yearwrapped.thonbo.com/llms.txt
window.WR = (() => {
  const SITE = 'https://yearwrapped.thonbo.com/';
  const here = location.protocol.startsWith('http') ? location.origin + location.pathname.replace(/[^/]*$/, '') : SITE;

  async function fetchJson(url) {
    const u = /\.json($|\?)/.test(url) ? url : url.replace(/\/?$/, '/') + 'wrapped.json';
    const r = await fetch(u, { cache: 'no-cache' });
    if (!r.ok) throw new Error('Could not load ' + u);
    return r.json();
  }
  function readFile(file) {
    return new Promise((res, rej) => { const fr = new FileReader(); fr.onload = () => { try { res(JSON.parse(fr.result)); } catch (e) { rej(e); } }; fr.onerror = rej; fr.readAsText(file); });
  }
  function pickFile() {
    return new Promise(res => { const i = document.createElement('input'); i.type = 'file'; i.accept = '.json,application/json'; i.onchange = () => res(i.files[0] ? readFile(i.files[0]) : null); i.click(); });
  }
  function onDrop(el, cb) {
    el.addEventListener('dragover', e => { e.preventDefault(); el.classList.add('dragging'); });
    el.addEventListener('dragleave', () => el.classList.remove('dragging'));
    el.addEventListener('drop', async e => { e.preventDefault(); el.classList.remove('dragging'); const f = e.dataTransfer.files[0]; if (f) cb(await readFile(f)); });
  }
  const param = k => new URLSearchParams(location.search).get(k);

  // Flatten wrapped.json into what the cards need. Missing fields fall back to zero.
  function normalize(j) {
    if (!j || !j.totals || !j.rhythm) throw new Error('Not a Year Wrapped file');
    const T = j.totals, R = j.rhythm, agents = j.tools || j.agents || [];
    const sumBy = (key, sub, val) => {
      const m = {};
      agents.forEach(a => (a[key] || []).forEach(x => { m[x[sub]] = (m[x[sub]] || 0) + (x[val] || 0); }));
      return Object.entries(m).sort((a, b) => b[1] - a[1]);
    };
    const spendBy = {}; agents.forEach(a => (a.models || []).forEach(m => { if (m.spendUSD) spendBy[m.model] = (spendBy[m.model] || 0) + m.spendUSD; }));
    const days = R.byDay || {}, dk = Object.keys(days).sort();
    const top = a => a.indexOf(Math.max(...a));
    const cDay = j.code?.byDay || {}, activity = { ...days };
    Object.keys(cDay).forEach(k => { activity[k] = (activity[k] || 0) + cDay[k]; });
    const monthsAll = (R.byMonth || Array(12).fill(0)).map((v, i) => v + ((j.code?.byMonth || [])[i] || 0));
    const jobsAgent = agents.filter(a => a.backgroundJobs).sort((a, b) => b.backgroundJobs - a.backgroundJobs)[0];
    return {
      raw: j, name: j.name || '', year: j.year, prompts: T.prompts || 0, words: T.words || 0, sessions: T.sessions || 0,
      activeDays: T.activeDays || dk.length, streak: T.longestStreak || 0,
      busiestDay: [T.busiestDay?.date || dk[0], T.busiestDay?.prompts || 0],
      hours: R.byHour || Array(24).fill(0), weekdays: R.byWeekday || Array(7).fill(0), months: R.byMonth || Array(12).fill(0), days,
      projects: (j.projects?.top || []).map(p => [p.name, p.prompts]), projectCount: j.projects?.count || 0,
      agents, tools: sumBy('tools', 'name', 'uses'), langs: sumBy('fileTypes', 'name', 'edits'),
      models: sumBy('models', 'model', 'turns').map(([m, t]) => [m, t, spendBy[m] || 0]),
      tokensOut: T.tokensOutput || 0, tokensCtx: T.tokensContext || 0, spend: T.spendUSD || 0,
      jobs: agents.reduce((s, a) => s + (a.backgroundJobs || 0), 0), jobsAgent: jobsAgent ? jobsAgent.name : '',
      images: agents.reduce((s, a) => s + (a.images || 0), 0),
      code: j.code || null,
      driven: agents.filter(a => a.role ? a.role !== 'helper' : (a.prompts || 0) > 0),
      helpers: agents.filter(a => a.role ? a.role === 'helper' : !(a.prompts > 0)),
      crew: j.crew || null,
      first: j.period?.from || dk[0], last: j.period?.to || dk[dk.length - 1], computers: j.computers || 1,
      peakHour: top(R.byHour || [0]), topDay: top(R.byWeekday || [0]), topMonth: top(monthsAll), monthsAll, activity,
    };
  }

  const f = n => Math.round(n || 0).toLocaleString('en-US');
  const short = n => n >= 1e9 ? (n / 1e9).toFixed(1) + 'B' : n >= 1e6 ? (n / 1e6).toFixed(1) + 'M' : n >= 1e4 ? Math.round(n / 1e3) + 'K' : f(n);
  const hr = h => String(h).padStart(2, '0') + ':00';
  const model = m => /^gpt/i.test(m) ? m.replace(/^gpt-?/i, 'GPT-').replace(/-([a-z])/g, (_, x) => ' ' + x.toUpperCase())
    : /^claude-/.test(m) ? m.replace('claude-', '').replace(/-(\d+)-(\d+)$/, ' $1.$2').replace(/-(\d+)$/, ' $1').replace(/^./, c => c.toUpperCase()) : m;
  const DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
  const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  const date = s => s ? new Date(s + 'T12:00:00').toLocaleDateString('en-GB', { day: 'numeric', month: 'long' }) : '';
  const esc = s => String(s ?? '').replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  function persona(W) {
    const sum = a => a.reduce((x, y) => x + y, 0), n = Math.max(1, W.prompts);
    const night = (sum(W.hours.slice(21)) + sum(W.hours.slice(0, 5))) / n, office = sum(W.hours.slice(8, 17)) / n;
    const weekend = (W.weekdays[5] + W.weekdays[6]) / n;
    if (night > .3) return ['The Night Owl', '🦉', `${Math.round(night * 100)}% of the prompts came after 21:00. The best ideas show up when everyone else is asleep.`];
    if (weekend > .3) return ['The Weekend Warrior', '⚔️', `${Math.round(weekend * 100)}% of the prompts landed on a Saturday or Sunday.`];
    if (W.peakHour < 10) return ['The Early Bird', '🐦', `Peak hour ${hr(W.peakHour)}. Building before the inbox wakes up.`];
    return ['The Daylight Builder', '☀️', `${Math.round(office * 100)}% of the prompts were sent between 08 and 17. Built in office hours, still home for dinner.`];
  }
  async function copy(text, btn) {
    try { await navigator.clipboard.writeText(text); } catch (e) { window.prompt('Copy this', text); return; }
    const t = btn.textContent; btn.textContent = 'Copied ✓'; setTimeout(() => btn.textContent = t, 1600);
  }
  // The prompt people paste into their own agent: the full, self-contained text of /prompt.txt.
  const PROMPT_SHORT = 'Make my Year Wrapped from my local AI history (counts only, nothing uploaded) and put me head to head with Philip. You do both, in the chat.';
  const DEFAULT_OTHER = "COMPARE WITH: https://yearwrapped.thonbo.com/wrapped.json (Philip's).";
  async function getPrompt(otherUrl) {
    let t = '';
    for (const base of [here, SITE]) { try { const r = await fetch(base + 'prompt.txt'); if (r.ok) { t = await r.text(); break; } } catch (e) {} }
    if (!t) return 'Read https://yearwrapped.thonbo.com/llms.txt and follow it to make my Year Wrapped and put me head to head with Philip.';
    if (otherUrl && /^https?:\/\//.test(otherUrl)) t = t.replace(DEFAULT_OTHER, 'COMPARE WITH: ' + otherUrl + ' (the person who sent me this challenge).');
    return t;
  }
  async function copyPrompt(btn, otherUrl) { return copy(await getPrompt(otherUrl), btn); }
  return { SITE, here, fetchJson, readFile, pickFile, onDrop, param, normalize, getPrompt, copyPrompt, PROMPT_SHORT, f, short, hr, model, DAYS, MONTHS, date, esc, persona, copy };
})();
