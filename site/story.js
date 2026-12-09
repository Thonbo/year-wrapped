// Year Wrapped story: renders a wrapped.json as tap-through cards into #deck.
(async () => {
const { f, short, hr, model, DAYS, MONTHS, date, dateY, esc, persona, SITE } = WR;
const deck = document.getElementById('deck');
const local = window.WRAPPED_LOCAL || null;
const src = WR.param('src');

let json;
try { json = local || await WR.fetchJson(src || WR.here + 'wrapped.json'); }
catch (e) { deck.innerHTML = `<p class="loading" style="padding:120px 28px">Couldn't load that Wrapped. <a style="color:#fff" href="${SITE}make.html">Make your own →</a></p>`; return; }
render(json, !local && !src);
WR.onDrop(document.body, j => render(j, false));

function render(j, isHome) {
let W;
try { W = WR.normalize(j); } catch (e) { alert("That file isn't a Year Wrapped file (wrapped.json)."); return; }
const me = W.name ? esc(W.name) : '';
const owner = me ? me + "'s" : 'Your';
document.title = (W.name ? W.name + "'s " : '') + 'Year Wrapped ' + W.year;

const max = a => Math.max(...a, 1);
const label = n => esc(String(n).length > 18 ? String(n).slice(0, 17) + '…' : n);
const list = (a, fmt, o = 1) => `<ol>${a.map(([n, v], i) => `<li><span class="n">${i + 1 + o}</span>${label(n)}<span class="v">${fmt(v)}</span></li>`).join('')}</ol>`;
const dots = (n, h) => `<div class="dots">${Array.from({ length: n }, (_, i) => `<i class="${i < h ? 'h' : ''}"></i>`).join('')}</div>`;
const P = persona(W);
const weekend = Math.round((W.weekdays[5] + W.weekdays[6]) / Math.max(1, W.prompts) * 100);

let cal = '';
if (W.first) {
  const cs = new Date(W.first + 'T12:00:00'); cs.setDate(cs.getDate() - ((cs.getDay() + 6) % 7));
  const ce = new Date(W.last + 'T12:00:00');
  for (const d = new Date(cs); d <= ce; d.setDate(d.getDate() + 1)) {
    const k = d.toISOString().slice(0, 10), v = W.days[k];
    cal += `<i class="${v ? 'h' : ''}" style="${v ? `opacity:${.35 + .65 * v / Math.max(1, W.busiestDay[1])}` : ''}"></i>`;
  }
}
const mm = max(W.months), firstM = Math.max(0, W.months.findIndex(v => v)), MON = MONTHS.map(m => m.slice(0, 3));
const mcols = W.months.map((v, i) => i < firstM ? '' : `<div class="${i == W.topMonth ? 'pk' : ''}"><div class="st">${'<i></i>'.repeat(Math.max(v ? 1 : 0, Math.round(v / mm * 14)))}</div><span>${MON[i]}</span></div>`).join('');
const novel = W.words > 70000 ? 'about the length of a novel' : W.words > 20000 ? 'a long essay collection' : 'and counting';
const crewTools = W.driven.map(a => [a.name, a.prompts ? f(a.prompts) + ' prompts' : f(a.sessions || 0) + ' chats']);
const spendModels = W.models.filter(m => m[2] > 0).sort((a, b) => b[2] - a[2]).slice(0, 4).map(([m, , c]) => [model(m), c]);
const multi = W.driven.length > 1;

// [background, text colour, html, decoration]
const C = [
 ['var(--coral)', '#120a06', `<div class="lead">${me ? me + ", it's" : "It's"} that time again.</div><div class="mega">${W.year}</div><h2>${owner} year of building with AI, told in prompts.</h2><p>Tap to start →</p>`,
  `<div class="shape" style="background:var(--sun);width:300px;height:300px;left:-120px;top:-60px"></div><div class="shape ring" style="border-color:#120a06;width:300px;height:300px;right:-120px;bottom:-130px"></div>`],
 ['var(--cobalt)', '#fff', `<div class="lead">This year, that's</div><div class="mega">${f(W.prompts)}</div><h2>prompts to AI agents.</h2><p><b>${f(W.words)} words</b>, ${novel}, over <b>${f(W.sessions)} sessions</b>.</p>`,
  `<div class="shape" style="background:var(--pink);width:220px;height:220px;right:-80px;top:110px"></div>${dots(120, Math.round(120 * Math.min(1, W.prompts / 4000)))}`],
 ...(W.firstSeen && W.firstSeen < W.first ? [['var(--lime)', '#0d1204', `<div class="lead">Before this story</div><div class="mega sm">${esc(dateY(W.firstSeen))}</div><h2>Where it really started.</h2><p>The first commit written with AI. This Wrapped starts on <b>${date(W.first)}</b> only because that's where your computers' history starts.${W.code && W.code.cloudSessions ? ` Claude Code on the web ran at least <b>${f(W.code.cloudSessions)} more sessions</b> that no computer remembers.` : ''} The real year is bigger than the numbers.</p>`,
  `<div class="shape ring" style="border-color:#0d1204;width:220px;height:220px;right:-90px;bottom:-70px"></div><div class="shape" style="background:var(--cobalt);width:110px;height:110px;right:40px;top:96px"></div>`]] : []),
 ...(W.crew && W.crew.agents ? [['var(--night)', 'var(--sun)', `<div class="lead" style="color:#fff">The crew</div><div class="mega">${f(W.crew.agents)}</div><h2>agents.</h2><p style="color:#fff"><b>${f(W.crew.built)} built</b> by hand${W.crew.runs ? `, sent on <b>${f(W.crew.runs)} runs</b> this year` : ''}${W.crew.workflows ? ` and ${f(W.crew.workflows)} multi-agent workflow${W.crew.workflows == 1 ? '' : 's'}` : ''}.</p>${W.crew.top.length ? `<div style="color:#fff">${list(W.crew.top.map(a => [a.name, a.runs]), v => f(v) + ' runs', 0)}</div>` : ''}`,
  `<div class="shape" style="background:var(--coral);width:200px;height:200px;right:-80px;top:-50px"></div>`]] : []),
 ...(multi ? [['var(--night)', 'var(--mint)', `<div class="lead" style="color:#fff">The tools</div><div class="mega sm">${W.driven.length} tools</div><p style="color:#fff">What you typed into each one.</p><div style="color:#fff">${list(crewTools, v => v, 0)}</div>`,
  `<div class="shape ring" style="border-color:var(--mint);width:200px;height:200px;right:-90px;top:-60px"></div>`]] : []),
 ['var(--sun)', '#141006', `<div class="lead">Showed up on</div><div class="mega">${W.activeDays}</div><h2>days.</h2><p>Longest run: <b>${W.streak} days in a row</b>. Biggest day: <b>${date(W.busiestDay[0])}</b>, with ${f(W.busiestDay[1])} prompts.</p><div class="cal">${cal}</div>`,
  `<div class="shape" style="background:var(--coral);width:160px;height:160px;right:-50px;top:70px"></div>`],
 ['var(--night)', 'var(--mint)', `<div class="lead" style="color:#fff">Peak hour</div><div class="mega">${hr(W.peakHour)}</div><div><div class="hist">${W.hours.map((v, i) => `<div class="${i == W.peakHour ? 'pk' : ''}" style="height:${3 + 97 * v / max(W.hours)}%;animation-delay:${i * 25}ms"></div>`).join('')}</div><div class="axis"><span>00</span><span>06</span><span>12</span><span>18</span><span>23</span></div></div><p style="color:#fff">Favourite day: <b>${DAYS[W.topDay]}</b>. ${weekend}% of prompts landed on a weekend.</p>`,
  `<div class="shape ring" style="border-color:var(--mint);width:240px;height:240px;right:-110px;top:-70px"></div>`],
 ['var(--pink)', '#16060f', `<div class="lead">Building personality</div><div class="mega" style="font-size:96px">${P[1]}</div><h2>${P[0]}</h2><p>${P[2]}</p>`,
  `<div class="shape" style="background:var(--sun);width:340px;height:340px;right:-170px;bottom:-150px"></div>`],
 ['var(--lime)', '#0d1204', `<div class="lead">Hottest month</div><div class="mega sm">${MONTHS[W.topMonth]}</div><p><b>${f(W.months[W.topMonth])} prompts</b> in a single month.</p><div class="cols">${mcols}</div>`,
  `<div class="shape" style="background:var(--cobalt);width:130px;height:130px;right:-30px;top:84px"></div>`],
 ...(W.projects.length ? [['var(--coral)', '#120a06', `<div class="lead">#1 project</div><div class="mega sm">${label(W.projects[0][0])}</div><p>${f(W.projects[0][1])} prompts, out of <b>${W.projectCount} projects</b> this year.</p>${list(W.projects.slice(1, 5), f)}`,
  `<div class="shape ring" style="border-color:#120a06;width:200px;height:200px;right:-90px;top:60px"></div>`]] : []),
 ...(W.tools.length ? [['var(--cobalt)', '#fff', `<div class="lead">The agents' favourite tool</div><div class="mega sm">${esc(W.tools[0][0])}</div><p>Used <b>${f(W.tools[0][1])} times</b>.</p>${list(W.tools.slice(1, 5), f)}`,
  `<div class="shape" style="background:var(--lime);width:180px;height:180px;right:-70px;bottom:-60px"></div>`]] : []),
 ...(W.langs.length ? [['var(--amber)', '#170c02', `<div class="lead">The files touched most</div><div class="mega sm">${esc(W.langs[0][0])}</div><p><b>${f(W.langs[0][1])}</b> edits and new files.</p>${list(W.langs.slice(1, 5), f)}`,
  `<div class="shape" style="background:var(--pink);width:150px;height:150px;left:-60px;top:70px"></div>`]] : []),
 ...(W.models.length ? [['var(--night)', 'var(--pink)', `<div class="lead" style="color:#fff">Main model</div><div class="mega sm">${esc(model(W.models[0][0]))}</div><p style="color:#fff">It answered <b>${f(W.models[0][1])} times</b>.</p><div style="color:#fff">${list(W.models.slice(1, 5).map(([m, v]) => [model(m), v]), f)}</div>`,
  `<div class="shape" style="background:var(--cobalt);width:260px;height:260px;right:-130px;top:-90px"></div>`]] : []),
 ...(W.jobs ? [['var(--night)', 'var(--lime)', `<div class="lead" style="color:#fff">The helpers</div><div class="mega">${f(W.jobs)}</div><h2>jobs handed to ${esc(W.jobsAgent)}.</h2><p style="color:#fff">Not typed by hand: ${W.driven.filter(a => a.name !== W.jobsAgent).map(a => esc(a.name)).join(' and ') || 'a script'} briefed it in the background${W.images ? `. Along the way, <b>${f(W.images)} images</b> were generated` : ''}.</p>`,
  `${dots(160, Math.min(160, Math.round((W.images || W.jobs) / 4)))}<div class="shape" style="background:var(--lime);width:170px;height:170px;right:-60px;top:70px"></div>`]] : []),
 ...(W.code ? [['var(--cobalt)', '#fff', `<div class="lead">Shipped</div><div class="mega">${f(W.code.commits)}</div><h2>commits in ${f(W.code.repos)} repos.</h2><p><b>${Math.round(W.code.aiShare * 100)}%</b> credit an AI agent as co-author. Longest commit streak: <b>${W.code.longestStreak} days</b>.</p>${list((W.code.top || []).map(r => [r.name, r.commits]), f, 0)}`,
  `<div class="shape" style="background:var(--mint);width:${Math.round(60 + 160 * Math.min(1, W.code.aiShare))}px;height:${Math.round(60 + 160 * Math.min(1, W.code.aiShare))}px;right:-50px;top:60px"></div>`]] : []),
 ...(W.tokensOut ? [['var(--mint)', '#04140e', `<div class="lead">The models wrote</div><div class="mega">${short(W.tokensOut)}</div><h2>tokens of output.</h2><p>And read <b>${short(W.tokensCtx)}</b> tokens of context to keep up.</p>`,
  `${dots(160, Math.round(160 * Math.min(1, W.tokensOut / 5e7)))}<div class="shape ring" style="border-color:#04140e;width:230px;height:230px;right:-100px;top:60px"></div>`]] : []),
 ...(W.spend ? [['var(--coral)', '#120a06', `<div class="lead">Token spend</div><div class="mega">$${f(W.spend)}</div><h2>at API prices.</h2><p>What the same tokens would cost at list price. On a subscription, the bill was a lot smaller.</p>${list(spendModels, v => '$' + f(v), 0)}`,
  `<div class="shape" style="background:var(--sun);width:190px;height:190px;right:-70px;top:70px"></div>`]] : []),
 ['var(--sun)', '#141006', `<div class="lead">That's a wrap.</div><h2 style="font-size:34px">${owner} ${W.year} of building with AI</h2><div class="grid2 tight">
   <div><b>${f(W.prompts)}</b><span>prompts</span></div>${W.code ? `<div><b>${f(W.code.commits)}</b><span>commits</span></div>` : `<div><b>${W.crew ? W.crew.agents : W.driven.length}</b><span>${W.crew ? 'agents' : 'tools'}</span></div>`}
   <div><b>${W.activeDays}</b><span>active days</span></div><div><b>${W.projects[0] ? label(W.projects[0][0]) : '–'}</b><span>top project</span></div></div>
   <div class="make"><span>Make yours: paste one prompt into your coding agent</span><div class="prompt">${esc(WR.PROMPT_SHORT)}<button class="copy" id="copyPrompt">Copy prompt</button></div></div>
   <div class="actions row">
     <a class="btn" href="${SITE}vs.html">${isHome && me ? `Take on ${me}` : 'Head to head'}</a>
     <button class="btn ghost" id="openFile">Open a file</button></div>
   <p class="foot">For AI agents: the full instructions are at <a href="${SITE}llms.txt">/llms.txt</a>; there is no script to run. ${isHome ? `This Wrapped's data is open at <a href="${SITE}wrapped.json">/wrapped.json</a>. ` : ''}Drop any wrapped.json on this page to view it; it stays in your browser. Counts only, no prompts or files. <a href="${SITE}make.html">How it works</a> · <a href="https://github.com/Thonbo/year-wrapped">Source</a></p>`,
  `<div class="shape" style="background:var(--coral);width:200px;height:200px;right:-80px;top:-40px"></div>`],
];

deck.innerHTML = `<div class="top"><div class="bars">${C.map(() => '<i><b></b></i>').join('')}</div><div class="meta"><span>Year Wrapped · ${W.year}</span><button class="pause" aria-label="Pause">❚❚</button></div></div>
 <div class="cards">${C.map(([bg, fg, h, s]) => `<section class="card" style="background:${bg};color:${fg}">${s}<div class="in">${h}</div></section>`).join('')}</div>
 <div class="nav"><div class="prev"></div><div class="next"></div></div>`;
const cards = [...deck.querySelectorAll('.card')], fills = [...deck.querySelectorAll('.bars b')], topEl = deck.querySelector('.top');
const DUR = 6500; let i = 0, t, paused = false;
function fit() {
  cards[i].querySelectorAll('.mega').forEach(el => {
    el.style.whiteSpace = 'nowrap'; el.style.fontSize = '';
    const w = el.parentElement.clientWidth; let fs = parseFloat(getComputedStyle(el).fontSize);
    while (el.scrollWidth > w && fs > 30) { fs -= 2; el.style.fontSize = fs + 'px'; }
  });
}
function go(n) {
  i = Math.max(0, Math.min(C.length - 1, n));
  cards.forEach((c, j) => { c.classList.remove('on'); if (j == i) { void c.offsetWidth; c.classList.add('on'); } });
  topEl.style.color = C[i][1].startsWith('#') ? C[i][1] : '#fff';
  fills.forEach((b, j) => { b.style.transition = 'none'; b.style.width = j < i ? '100%' : '0'; });
  cards[i].querySelector('.in').style.zIndex = i == C.length - 1 ? 6 : 2;
  clearTimeout(t); fit();
  if (i == C.length - 1) fills[i].style.width = '100%';   // last slide: nothing left to count down to
  else if (!paused) requestAnimationFrame(() => requestAnimationFrame(() => { fills[i].style.transition = `width ${DUR}ms linear`; fills[i].style.width = '100%'; }));
  if (!paused && i < C.length - 1) t = setTimeout(() => go(i + 1), DUR);
}
let swipedAt = 0;   // a swipe also ends in a tap on the tap zones: ignore that tap
deck.querySelector('.next').onclick = () => { if (Date.now() - swipedAt > 400 && i < C.length - 1) go(i + 1); };
deck.querySelector('.prev').onclick = () => { if (Date.now() - swipedAt > 400) go(i - 1); };
// Swipe left for the next slide, right for the previous one. Mostly-vertical moves are left alone.
let sx = 0, sy = 0, tracking = false;
deck.ontouchstart = e => { if (e.touches.length != 1) return; tracking = true; sx = e.touches[0].clientX; sy = e.touches[0].clientY; };
deck.ontouchend = e => {
  if (!tracking) return; tracking = false;
  const t = e.changedTouches[0], dx = t.clientX - sx, dy = t.clientY - sy;
  if (Math.abs(dx) < 40 || Math.abs(dx) < Math.abs(dy) * 1.2) return;
  swipedAt = Date.now();
  if (dx < 0 && i < C.length - 1) go(i + 1); else if (dx > 0) go(i - 1);
};
deck.ontouchcancel = () => { tracking = false; };
deck.querySelector('.pause').onclick = e => { e.stopPropagation(); paused = !paused; e.target.textContent = paused ? '▶' : '❚❚'; go(i); };
deck.querySelector('.actions').addEventListener('click', e => e.stopPropagation());
deck.querySelector('#copyPrompt').onclick = e => WR.copyPrompt(e.target);
deck.querySelector('#openFile').onclick = async () => { const j2 = await WR.pickFile(); if (j2) { clearTimeout(t); render(j2, false); } };
onkeydown = e => { if (e.key == 'ArrowRight' || e.key == ' ') { e.preventDefault(); go(i + 1); } if (e.key == 'ArrowLeft') go(i - 1); };
window.go = go; window.setPaused = v => { paused = v; };
go(0);
}
})();
