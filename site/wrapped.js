// Shared by index.html and vs.html: decode a Wrapped link and format its numbers.
window.WR = (() => {
  const SITE = location.origin + '/';
  async function decode(code) {
    const b64 = code.replace(/-/g, '+').replace(/_/g, '/');
    const bin = atob(b64 + '='.repeat((4 - b64.length % 4) % 4));
    const bytes = Uint8Array.from(bin, c => c.charCodeAt(0));
    const stream = new Blob([bytes]).stream().pipeThrough(new DecompressionStream('deflate'));
    return JSON.parse(await new Response(stream).text());
  }
  function expand(c) {
    const y = +c.y, days = {};
    c.d.forEach((n, i) => { if (n) { const d = new Date(Date.UTC(y, 0, 1 + i)); days[d.toISOString().slice(0, 10)] = n; } });
    return {
      name: c.n, year: c.y, prompts: c.p, words: c.w, sessions: c.s, activeDays: c.ad, streak: c.st,
      busiestDay: c.bd, hours: c.h, weekdays: c.wd, months: c.m, days, projects: c.pr, projectCount: c.pc,
      tools: c.t, langs: c.l, models: c.mo, tokensOut: c.to, tokensCtx: c.tc, spend: c['$'],
      first: c.f, last: c.e, computers: c.pcs || 1, codex: c.cx || null,
      peakHour: c.h.indexOf(Math.max(...c.h)), topDay: c.wd.indexOf(Math.max(...c.wd)), topMonth: c.m.indexOf(Math.max(...c.m)),
    };
  }
  function codeFrom(str, key = 'd') {
    const m = (str || '').match(new RegExp('[#&]' + key + '=([A-Za-z0-9_-]+)'));
    return m ? m[1] : null;
  }
  const f = n => Math.round(n).toLocaleString('en-US');
  const short = n => n >= 1e9 ? (n / 1e9).toFixed(1) + 'B' : n >= 1e6 ? (n / 1e6).toFixed(1) + 'M' : n >= 1e4 ? Math.round(n / 1e3) + 'K' : f(n);
  const hr = h => String(h).padStart(2, '0') + ':00';
  const model = m => /^gpt/i.test(m) ? m.replace(/^gpt-?/i, 'GPT-').replace(/-([a-z])/g, (_, x) => ' ' + x.toUpperCase()) : m.replace('claude-', '').replace(/-(\d+)-(\d+)$/, ' $1.$2').replace(/-(\d+)$/, ' $1').replace(/^./, c => c.toUpperCase());
  const DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
  const MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  const date = s => new Date(s + 'T12:00:00').toLocaleDateString('en-GB', { day: 'numeric', month: 'long' });
  const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  function persona(W) {
    const sum = a => a.reduce((x, y) => x + y, 0);
    const night = (sum(W.hours.slice(21)) + sum(W.hours.slice(0, 5))) / W.prompts;
    const office = sum(W.hours.slice(8, 17)) / W.prompts;
    const weekend = (W.weekdays[5] + W.weekdays[6]) / W.prompts;
    if (night > .3) return ['The Night Owl', '🦉', `${Math.round(night * 100)}% of your prompts came after 21:00. The best ideas show up when everyone else is asleep.`];
    if (weekend > .3) return ['The Weekend Warrior', '⚔️', `${Math.round(weekend * 100)}% of your prompts landed on a Saturday or Sunday.`];
    if (W.peakHour < 10) return ['The Early Bird', '🐦', `Your peak was ${hr(W.peakHour)}. You build before the inbox wakes up.`];
    return ['The Daylight Builder', '☀️', `${Math.round(office * 100)}% of your prompts were sent between 08 and 17. You build in office hours and still make it home for dinner.`];
  }
  async function copy(text, btn) {
    try { await navigator.clipboard.writeText(text); } catch (e) { prompt('Copy this link', text); return; }
    const t = btn.textContent; btn.textContent = 'Copied ✓'; setTimeout(() => btn.textContent = t, 1600);
  }
  return { SITE, decode, expand, codeFrom, f, short, hr, model, DAYS, MONTHS, date, esc, persona, copy };
})();
