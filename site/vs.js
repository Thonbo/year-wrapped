// Year Wrapped head to head: two wrapped.json files side by side, rendered into #page.
(async () => {
const { f, short, hr, model, DAYS, esc, persona, copy, SITE, PROMPT_SHORT } = WR;
const page = document.getElementById('page');
const local = window.WRAPPED_LOCAL || null;          // {a, b}
let A = null, B = null;
try {
  if (local) { A = local.a; B = local.b; }
  else {
    const a = WR.param('a'), b = WR.param('b');
    [A, B] = await Promise.all([a ? WR.fetchJson(a) : null, WR.fetchJson(b || WR.here + 'wrapped.json')]);
  }
} catch (e) { page.innerHTML = `<p class="loading" style="padding:60px 24px">Couldn't load one of the Wrapped files. <a style="color:#fff" href="${SITE}make.html">Make your own →</a></p>`; return; }

WR.onDrop(document.body, j => { A = j; draw(); });
draw();

function draw() {
  let a, b;
  try { b = WR.normalize(B); a = A ? WR.normalize(A) : null; }
  catch (e) { alert("That file isn't a Year Wrapped file (wrapped.json)."); A = null; return draw(); }
  if (!a) return challenge(b);
  scoreboard(a, b);
}

function challenge(W) {
  const nb = W.name ? esc(W.name) : 'them';
  page.innerHTML = `<div class="hero"><div class="c1"></div><div class="k">Year Wrapped · ${W.year} · head to head</div>
   <h1>You vs ${nb}.</h1><p>${nb}: ${f(W.prompts)} prompts to AI agents, ${W.activeDays} active days and a ${W.streak}-day streak. Your move.</p></div>
   <div class="panel"><h2>Get your score</h2><ol>
   <li><b>1. Give your coding agent the prompt.</b> Paste it into Claude Code, Codex or any agent that can read files on your computer. It counts your local history with its own code, makes your wrapped.json, then fetches ${nb}'s and scores the two of you itself, right in the chat. No script to download, nothing uploaded.
     <pre><span class="cmd">${esc(PROMPT_SHORT)}</span><button class="copy">Copy full prompt</button></pre></li>
   <li><b>2. Prefer to see it as a page?</b> Drop your wrapped.json here for the scoreboard. It's read in your browser and never leaves it.
     <div class="drop" id="drop">Drop wrapped.json, or click to choose</div></li>
   </ol><div class="actions"><a class="btn ghost" style="color:#fff" href="${SITE}">Watch ${nb}'s Wrapped</a></div></div>`;
  const c = page.querySelector('.copy'); c.onclick = () => WR.copyPrompt(c, WR.param('b'));
  page.querySelector('#drop').onclick = async () => { const j = await WR.pickFile(); if (j) { A = j; draw(); } };
}

function scoreboard(A, B) {
  const na = A.name ? esc(A.name) : 'You', nb = B.name ? esc(B.name) : 'Them';
  const toolNames = W => W.driven.map(x => x.name).join(' + ') || '–';
  const rows = [
    ['Prompts', W => W.prompts, f, 1],
    ['Words typed', W => W.words, short, 1],
    ['Active days', W => W.activeDays, f, 1],
    ['Longest streak', W => W.streak, v => v + (v == 1 ? ' day' : ' days'), 1],
    ['Sessions', W => W.sessions, f, 1],
    ['Projects', W => W.projectCount, f, 1],
    ['Agents in the crew', W => W.crew ? W.crew.agents : 0, f, 1],
    ['Agent runs', W => W.crew ? W.crew.runs : 0, f, 1],
    ...((A.jobs || B.jobs) ? [['Jobs handed to helpers', W => W.jobs, f, 1]] : []),
    ...((A.images || B.images) ? [['Images generated', W => W.images, f, 1]] : []),
    ...((A.code || B.code) ? [
      ['Commits', W => W.code ? W.code.commits : 0, f, 1],
      ['Commits with AI credit', W => W.code ? Math.round(W.code.aiShare * 100) : 0, v => v + '%', 1],
      ['Commit streak', W => W.code ? W.code.longestStreak : 0, v => v + (v == 1 ? ' day' : ' days'), 1],
      ['Repos', W => W.code ? W.code.repos : 0, f, 1]] : []),
    ['Tokens written', W => W.tokensOut, short, 1],
    ['Token spend', W => W.spend, v => '$' + short(v), 1],
    ['Peak hour', W => W.peakHour, hr, 0],
    ['Favourite day', W => W.topDay, d => DAYS[d], 0],
    ['Main model', W => W.models[0] ? W.models[0][0] : '–', v => esc(model(v)), 0],
    ['Tools', W => 0, (v, W) => esc(toolNames(W)), 0],
    ['Personality', W => 0, (v, W) => persona(W)[1] + ' ' + persona(W)[0].replace('The ', ''), 0],
  ];
  let sa = 0, sb = 0;
  const html = rows.map(([label, get, fmt, scored]) => {
    const va = get(A), vb = get(B); let ka = '', kb = '';
    if (scored && va != vb) { if (va > vb) { sa++; ka = 'win'; kb = 'lose'; } else { sb++; kb = 'win'; ka = 'lose'; } }
    return `<div class="row"><div class="v a ${ka}">${fmt(va, A)}</div><div class="l">${label}</div><div class="v b ${kb}">${fmt(vb, B)}</div></div>`;
  }).join('');
  const lead = sa == sb ? 'Dead even.' : `${sa > sb ? na : nb} takes it.`;
  const ratio = Math.max(A.prompts, B.prompts) / Math.max(1, Math.min(A.prompts, B.prompts));
  const verdict = sa == sb ? 'Same score, different styles.' :
    (ratio > 1.5 ? `${A.prompts > B.prompts ? na : nb} sent ${ratio.toFixed(1)}× as many prompts. ` : 'Close on volume. ') +
    (A.peakHour >= 20 || B.peakHour >= 20 ? 'At least one of you is up far too late.' : 'Both of you build in daylight.');
  document.title = `${A.name || 'You'} vs ${B.name || 'Them'} · Year Wrapped`;
  page.innerHTML = `<div class="hero"><div class="c1"></div><div class="k">Year Wrapped · ${A.year} · head to head</div><h1>${na} vs ${nb}.</h1><p>Two years of building with AI, side by side. A dot marks the winner of each row.</p></div>
   <div class="names"><div class="a">${na}</div><div class="vs">VS</div><div class="b">${nb}</div></div>${html}
   <div class="score"><div class="big">${sa}–${sb}</div><p><b>${lead}</b> ${verdict}</p>
   <div class="actions"><a class="btn" href="${SITE}make.html">Make your own</a><a class="btn ghost" href="${SITE}">Watch Philip's Wrapped</a></div>
   <p class="foot">Each side comes from its own wrapped.json: counts from each person's AI agent history, no prompts or files. Token spend is at API list prices where known.</p></div>`;
}
})();
