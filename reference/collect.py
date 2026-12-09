#!/usr/bin/env python3
"""Year Wrapped: your year of building with AI, from the history your coding agents keep on this computer.

Reads Claude Code (~/.claude) and Codex (~/.codex) history. Writes three files next to it:
  wrapped.json        your stats in the open Year Wrapped format (https://yearwrapped.thonbo.com/llms.txt)
  wrapped.html        your Wrapped as a story, open it in a browser
  head-to-head.html   with --vs: you against someone else's wrapped.json

Nothing is uploaded. Only counts are saved: no prompt text, no file contents.

  python3 collect.py --name "Ana" --open
  python3 collect.py --name "Ana" --vs https://yearwrapped.thonbo.com/wrapped.json --open
  python3 collect.py --export laptop.json          # on another computer, then: --add laptop.json
  python3 collect.py --hide "client-a,client-b"    # or --hide-all-projects

Python 3.8+, no packages. macOS, Linux and Windows.
"""
import argparse, collections, datetime as dt, glob, json, os, platform, re, shutil, subprocess, sys, urllib.error, urllib.request, webbrowser

SITE = "https://yearwrapped.thonbo.com/"
SCHEMA = "https://yearwrapped.thonbo.com/schema/v1"
HOME = os.path.expanduser("~")
C = collections.Counter
CWDS = set()   # folders agents worked in: used to find git repos

# Claude API list prices per million tokens: input, output, cache read, cache write (5-minute)
PRICES = {
    "claude-fable-5-2": (8, 40, .20, 10), "claude-fable-5-1": (10, 50, 1, 12.5), "claude-fable-5": (10, 50, 1, 12.5),
    "claude-opus-5-5": (4, 20, .20, 5), "claude-opus-5": (5, 25, .50, 6.25),
    "claude-opus-4-8": (5, 25, .50, 6.25), "claude-opus-4-7": (5, 25, .50, 6.25), "claude-opus-4-6": (5, 25, .50, 6.25),
    "claude-sonnet-5-5": (2, 10, .10, 2.5), "claude-sonnet-5": (2, 10, .20, 2.5), "claude-sonnet-4-6": (3, 15, .30, 3.75),
    "claude-haiku-5-5": (.10, .50, .01, .125), "claude-haiku-4-5": (1, 5, .10, 1.25),
}
FAMILY = {"fable": (10, 50, 1, 12.5), "mythos": (10, 50, 1, 12.5), "opus": (5, 25, .5, 6.25), "sonnet": (3, 15, .3, 3.75), "haiku": (1, 5, .1, 1.25)}
EXT = {".ts": "TypeScript", ".tsx": "TypeScript", ".js": "JavaScript", ".jsx": "JavaScript", ".mjs": "JavaScript",
       ".py": "Python", ".css": "CSS", ".scss": "CSS", ".html": "HTML", ".md": "Markdown", ".kt": "Kotlin",
       ".swift": "Swift", ".go": "Go", ".rs": "Rust", ".rb": "Ruby", ".java": "Java", ".cs": "C#", ".php": "PHP",
       ".sh": "Shell", ".ps1": "PowerShell", ".sql": "SQL", ".json": "JSON", ".yml": "YAML", ".yaml": "YAML",
       ".glsl": "GLSL", ".vue": "Vue", ".svelte": "Svelte"}


def price(model):
    if model in PRICES: return PRICES[model]
    for fam, p in FAMILY.items():
        if fam in model: return p
    return None


def project_of(cwd):
    if not cwd: return None
    cwd = cwd.replace("\\", "/").rstrip("/")
    if "/.claude/worktrees" in cwd: cwd = cwd.split("/.claude/worktrees")[0]
    if cwd.lower() == HOME.replace("\\", "/").rstrip("/").lower(): return None
    name = cwd.split("/")[-1]
    if not name or name.lower() in ("tmp", "temp", "scratchpad", "outputs", "private") or "local-agent-mode" in cwd or "scratch-workspaces" in cwd:
        return None
    return name.replace("-", " ") if name.count("-") > 1 and " " not in name else name


def when(ts):
    if isinstance(ts, (int, float)): return dt.datetime.fromtimestamp(ts / 1000)
    return dt.datetime.fromisoformat(str(ts).replace("Z", "+00:00")).astimezone()


def new_raw(year):
    return {"format": "yearwrapped-export/1", "machine": platform.node() or "computer", "year": year,
            "prompts": 0, "words": 0, "days": C(), "hours": [0] * 24, "weekdays": [0] * 7, "months": [0] * 12,
            "projects": C(), "agents": {}}


def add_prompt(R, t, text, proj):
    R["prompts"] += 1; R["words"] += len(text.split())
    R["days"][t.date().isoformat()] += 1; R["hours"][t.hour] += 1
    R["weekdays"][t.weekday()] += 1; R["months"][t.month - 1] += 1
    if proj: R["projects"][proj] += 1


# ---------- Claude Code ----------

def claude_files():
    app = {"Darwin": os.path.join(HOME, "Library", "Application Support", "Claude"),
           "Windows": os.path.join(os.environ.get("APPDATA", ""), "Claude")}.get(platform.system(), os.path.join(HOME, ".config", "Claude"))
    files = glob.glob(os.path.join(HOME, ".claude", "projects", "*", "*.jsonl"))
    files += glob.glob(os.path.join(app, "local-agent-mode-sessions", "**", ".claude", "projects", "*", "*.jsonl"), recursive=True)
    return files


def collect_claude(R, year):
    A = {"vendor": "Anthropic", "prompts": 0, "sessions": 0, "days": C(), "models": {}, "tools": C(), "fileTypes": C(),
         "subagents": C(), "workflows": 0}
    seen = set()
    for f in claude_files():
        try: fh = open(f, encoding="utf-8", errors="ignore")
        except OSError: continue
        with fh:
            for line in fh:
                try: e = json.loads(line)
                except ValueError: continue
                ts = e.get("timestamp") or ""
                if not ts.startswith(year): continue
                t = when(ts)
                if e.get("sessionId"): seen.add(e["sessionId"])
                msg = e.get("message") or {}
                if e.get("type") == "user" and not e.get("isMeta") and not e.get("isSidechain"):
                    c = msg.get("content"); text = None
                    if isinstance(c, str): text = c
                    elif isinstance(c, list) and not any(isinstance(b, dict) and b.get("type") == "tool_result" for b in c):
                        text = " ".join(b.get("text", "") for b in c if isinstance(b, dict) and b.get("type") == "text") or "[image]"
                    if text is not None and not text.lstrip().startswith(("<", "Caveat:")):
                        add_prompt(R, t, text, project_of(e.get("cwd"))); A["prompts"] += 1; A["days"][t.date().isoformat()] += 1
                        if e.get("cwd"): CWDS.add(e["cwd"])
                elif e.get("type") == "assistant":
                    m = msg.get("model") or ""
                    if m and not m.startswith("<"):
                        u = msg.get("usage") or {}
                        r = A["models"].setdefault(m, [0, 0, 0, 0, 0])  # turns, input, output, cache read, cache write
                        r[0] += 1; r[1] += u.get("input_tokens") or 0; r[2] += u.get("output_tokens") or 0
                        r[3] += u.get("cache_read_input_tokens") or 0; r[4] += u.get("cache_creation_input_tokens") or 0
                    for b in msg.get("content") or []:
                        if isinstance(b, dict) and b.get("type") == "tool_use":
                            n = b.get("name", "")
                            if n in ("Agent", "Task"):
                                A["subagents"][(b.get("input") or {}).get("subagent_type") or "general-purpose"] += 1
                            elif n == "Workflow": A["workflows"] += 1
                            if n.startswith("mcp__"):
                                srv = n.split("__")[1]
                                n = {"Claude_Browser": "Browser", "claude-in-chrome": "Chrome"}.get(srv, srv)
                                if len(n) > 24 or n.count("-") > 3: n = "Connectors"
                            if not n.startswith("ccd_"): A["tools"][n] += 1
                            fp = (b.get("input") or {}).get("file_path")
                            if n in ("Write", "Edit") and fp:
                                A["fileTypes"][EXT.get(os.path.splitext(fp)[1].lower(), "Other")] += 1
    # The prompt log keeps typed prompts longer than the session files: add sessions with no transcript left.
    extra = set(); hist = os.path.join(HOME, ".claude", "history.jsonl")
    if os.path.exists(hist):
        for line in open(hist, encoding="utf-8", errors="ignore"):
            try: e = json.loads(line)
            except ValueError: continue
            sid, ts, text = e.get("sessionId"), e.get("timestamp"), e.get("display") or ""
            if not ts or sid in seen or text.startswith("/"): continue
            t = when(ts)
            if str(t.year) != year: continue
            add_prompt(R, t, text, project_of(e.get("project"))); A["prompts"] += 1; A["days"][t.date().isoformat()] += 1
            if sid: extra.add(sid)
    A["sessions"] = len(seen) + len(extra)
    if A["prompts"] or A["models"]: R["agents"]["Claude Code"] = A


# ---------- Codex ----------

def collect_codex(R, year):
    root = os.environ.get("CODEX_HOME") or os.path.join(HOME, ".codex")
    if not os.path.isdir(root): return
    A = {"vendor": "OpenAI", "prompts": 0, "sessions": 0, "backgroundJobs": 0, "images": 0, "tokens": 0,
         "days": C(), "models": C(), "tools": C()}
    files = glob.glob(os.path.join(root, "sessions", "**", "*.jsonl"), recursive=True)
    files += glob.glob(os.path.join(root, "archived_sessions", "**", "*.jsonl"), recursive=True)
    seen = set()
    for f in files:
        meta, total, typed, tools, models = None, 0, [], C(), C()
        try: fh = open(f, encoding="utf-8", errors="ignore")
        except OSError: continue
        with fh:
            for line in fh:
                try: e = json.loads(line)
                except ValueError: continue
                p = e.get("payload") or {}
                if e.get("type") == "session_meta": meta = p
                elif e.get("type") == "turn_context" and p.get("model"): models[p["model"]] += 1
                elif p.get("type") == "token_count":
                    total = ((p.get("info") or {}).get("total_token_usage") or {}).get("total_tokens") or total
                elif e.get("type") == "response_item" and p.get("type") in ("custom_tool_call", "function_call"):
                    tools[p.get("name") or "tool"] += 1
                elif e.get("type") == "response_item" and p.get("type") == "message" and p.get("role") == "user":
                    text = " ".join(c.get("text", "") for c in p.get("content") or [] if isinstance(c, dict))
                    if text.strip() and not text.lstrip().startswith(("<", "#")): typed.append((e.get("timestamp"), text))
        if not meta or not str(meta.get("timestamp", "")).startswith(year): continue
        if meta.get("cwd"): CWDS.add(meta["cwd"])
        sid = meta.get("id") or f
        if sid in seen: continue
        seen.add(sid)
        day = when(meta["timestamp"]).date().isoformat()
        A["days"][day] += 1; A["tokens"] += total; A["models"].update(models); A["tools"].update(tools)
        if meta.get("originator") == "codex_exec" or meta.get("source") == "exec":
            A["backgroundJobs"] += 1          # started by a script or another agent, not typed by you
        else:
            A["sessions"] += 1
            for ts, text in typed:
                add_prompt(R, when(ts or meta["timestamp"]), text, project_of(meta.get("cwd"))); A["prompts"] += 1
    for f in glob.glob(os.path.join(root, "generated_images", "**", "*"), recursive=True):
        if os.path.isfile(f) and dt.datetime.fromtimestamp(os.path.getmtime(f)).year == int(year): A["images"] += 1
    if A["prompts"] or A["backgroundJobs"] or A["images"]: R["agents"]["Codex"] = A


# ---------- Git commits ----------

AI_CREDIT = re.compile(r"co-authored-by:[^\n]*\b(claude|codex|copilot|cursor|gemini|aider|devin|windsurf|openai|anthropic)\b|claude\.ai/code|generated with \[claude", re.I)
AI_AUTHOR = re.compile(r"^(claude|codex|copilot|cursor|devin|aider|gemini)\b", re.I)
CODE_DIRS = ["Documents/GitHub", "GitHub", "code", "Code", "src", "dev", "projects", "Projects", "repos", "source/repos", "work", "Developer"]


def run(cmd, timeout=60):
    try: return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, encoding="utf-8", errors="ignore").stdout
    except (OSError, subprocess.SubprocessError): return ""


def git_roots(extra_dirs, agent_cwds):
    roots = set()
    def add(path):
        path = os.path.abspath(path)
        while path and path != os.path.dirname(path):
            if os.path.isdir(os.path.join(path, ".git")) or os.path.isfile(os.path.join(path, ".git")):
                if "/.claude/worktrees/" not in path.replace("\\", "/"): roots.add(path)
                return
            path = os.path.dirname(path)
    for base in [os.path.join(HOME, d) for d in CODE_DIRS] + list(extra_dirs):
        if not os.path.isdir(base): continue
        add(base)
        for d in glob.glob(os.path.join(base, "*")) + glob.glob(os.path.join(base, "*", "*")):
            if os.path.isdir(os.path.join(d, ".git")): roots.add(os.path.abspath(d))
    for c in agent_cwds:
        if os.path.isdir(c): add(c)
    return roots


def collect_code(R, year, extra_dirs, agent_cwds, use_github):
    if not shutil.which("git"): return
    me_names = {run(["git", "config", "--global", "user.name"]).strip().lower()} - {""}
    me_emails = {run(["git", "config", "--global", "user.email"]).strip().lower()} - {""}
    login = run(["gh", "api", "user", "--jq", ".login"], 20).strip() if use_github and shutil.which("gh") else ""
    if login: me_names.add(login.lower())
    X = R.setdefault("code", {"commits": 0, "aiCommits": 0, "repos": C(), "days": C(), "hours": [0] * 24, "sources": []})
    seen, local_remotes = set(), set()
    since, until = f"{year}-01-01", f"{int(year) + 1}-01-01"

    def count(sha, name, email, when_iso, msg, repo):
        if sha in seen: return
        seen.add(sha)
        ai_author = bool(AI_AUTHOR.match(name or ""))
        if not ai_author and (name or "").lower() not in me_names and (email or "").lower() not in me_emails: return
        if "bot" in (name or "").lower(): return
        t = when(when_iso)
        if str(t.year) != year: return
        X["commits"] += 1; X["aiCommits"] += int(ai_author or bool(AI_CREDIT.search(msg or "")))
        X["repos"][repo] += 1; X["days"][t.date().isoformat()] += 1; X["hours"][t.hour] += 1

    cloud = set(); first_ai = []
    for root in git_roots(extra_dirs, agent_cwds):
        url = run(["git", "-C", root, "remote", "get-url", "origin"], 10).strip()
        m = re.search(r"github\.com[:/](.+?)(?:\.git)?$", url)
        if m: local_remotes.add(m.group(1).lower())
        repo = m.group(1).split("/")[-1] if m else os.path.basename(root)
        out = run(["git", "-C", root, "log", "--all", f"--since={since}", f"--until={until}",
                   "--format=%H%x1f%an%x1f%ae%x1f%aI%x1f%B%x1e"], 120)
        for rec in out.split("\x1e"):
            f = rec.strip().split("\x1f")
            if len(f) >= 5: count(f[0], f[1], f[2], f[3], f[4], repo)
        # Claude Code on the web makes one claude/... branch per session: the cloud keeps what no computer remembers
        for ref in run(["git", "-C", root, "for-each-ref", "--format=%(refname:short)", "refs/remotes", "refs/heads"], 30).split():
            name = ref.split("origin/", 1)[-1]
            if name.startswith("claude/"): cloud.add((repo, name))
        # the first commit written by or crediting an AI agent, in any year
        for rec in run(["git", "-C", root, "log", "--all", "--format=%aI%x1f%an%x1f%B%x1e"], 120).split("\x1e"):
            f = rec.strip().split("\x1f")
            if len(f) >= 3 and (AI_AUTHOR.match(f[1] or "") or AI_CREDIT.search(f[2] or "")): first_ai.append(f[0][:10])
    if "local" not in X["sources"]: X["sources"].append("local")

    if login:   # repos on GitHub that aren't on this computer (work pushed from other machines)
        listing = run(["gh", "repo", "list", login, "--limit", "500", "--json", "nameWithOwner,isFork,pushedAt"], 60)
        try: repos = json.loads(listing or "[]")
        except ValueError: repos = []
        for r in repos:
            n = r["nameWithOwner"]
            if r.get("isFork") or n.lower() in local_remotes or (r.get("pushedAt") or "") < since: continue
            for b in run(["gh", "api", f"repos/{n}/branches?per_page=100", "--paginate", "--jq", ".[].name"], 60).split():
                if b.startswith("claude/"): cloud.add((n.split("/")[-1], b))
            page = 1
            while True:
                out = run(["gh", "api", f"repos/{n}/commits?since={since}T00:00:00Z&until={until}T00:00:00Z&per_page=100&page={page}",
                           "--jq", ".[] | [.sha, .commit.author.name, .commit.author.email, .commit.author.date, .commit.message, (.author.login // \"\")] | @json"], 60)
                rows = [json.loads(x) for x in out.splitlines() if x.strip()]
                for sha, name, email, date, msg, author_login in rows:
                    if author_login and author_login.lower() == login.lower(): name = name or login; me_names.add((name or "").lower())
                    count(sha, name, email, date, msg, n.split("/")[-1])
                if len(rows) < 100: break
                page += 1
        if "github" not in X["sources"]: X["sources"].append("github")
    X["cloud"] = len(cloud); X["firstAi"] = min(first_ai) if first_ai else None


# ---------- Agents the user has built ----------

BUILTIN_AGENTS = {"general-purpose", "explore", "plan", "claude-code-guide", "web-fetch", "statusline-setup", "fork", "claude"}


def collect_crew(R, extra_dirs, agent_cwds):
    """Agent definitions (Claude Code subagents) in ~/.claude/agents and in projects' .claude/agents."""
    folders = {os.path.join(HOME, ".claude", "agents")}
    for root in git_roots(extra_dirs, agent_cwds) if shutil.which("git") else []:
        folders.add(os.path.join(root, ".claude", "agents"))
    for c in agent_cwds:
        folders.add(os.path.join(c, ".claude", "agents"))
    for base in [os.path.join(HOME, d) for d in CODE_DIRS] + list(extra_dirs):
        folders.update(glob.glob(os.path.join(base, "*", ".claude", "agents")) + glob.glob(os.path.join(base, "*", "*", ".claude", "agents")))
    defined = R.setdefault("crewDefined", C())
    for d in folders:
        if "/.claude/worktrees/" in d.replace("\\", "/"): continue
        for f in glob.glob(os.path.join(d, "*.md")):
            name = os.path.splitext(os.path.basename(f))[0]
            try:
                head = open(f, encoding="utf-8", errors="ignore").read(800)
                m = re.search(r"^name:\s*['\"]?([\w .-]+?)['\"]?\s*$", head, re.M)
                if m: name = m.group(1)
            except OSError: pass
            defined[name] = 1


# ---------- combine, summarise, write ----------

def merge(a, b):
    """Add one export to another: numbers add, lists add per position, dicts merge key by key."""
    if isinstance(a, dict):
        out = dict(a)
        for k, v in b.items():
            out[k] = merge(a[k], v) if k in a else v
        return out
    if isinstance(a, list): return [merge(x, y) for x, y in zip(a, b)]
    if isinstance(a, (int, float)) and isinstance(b, (int, float)): return a + b
    if isinstance(a, str) and isinstance(b, str) and a != b: return a + " + " + b
    return a


def plain(x):
    return {k: plain(v) for k, v in x.items()} if isinstance(x, dict) else x


def summarise(R, name, hide, hide_all, show):
    days = sorted(k for k, v in R["days"].items() if v)
    best = cur = 0; prev = None
    for d in days:
        d = dt.date.fromisoformat(d)
        cur = cur + 1 if prev and (d - prev).days == 1 else 1
        best = max(best, cur); prev = d
    letters = iter("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    def label(p):
        if hide_all or p.lower() in hide or (show and p.lower() not in show): return "Private project " + next(letters, "")
        return p
    busiest = max(R["days"].items(), key=lambda kv: kv[1]) if R["days"] else ("", 0)

    agents, out_tok, ctx_tok, spend = [], 0, 0, 0.0
    for an, A in R["agents"].items():
        e = {"name": an, "vendor": A.get("vendor"), "prompts": A.get("prompts", 0), "sessions": A.get("sessions", 0),
             "activeDays": len([v for v in A.get("days", {}).values() if v])}
        if an == "Claude Code":
            models, s_out, s_ctx, s_usd = [], 0, 0, 0.0
            for m, (turns, i, o, cr, cw) in A["models"].items():
                p = price(m); usd = (i * p[0] + o * p[1] + cr * p[2] + cw * p[3]) / 1e6 if p else None
                models.append({"model": m, "turns": turns, "spendUSD": round(usd) if usd is not None else None})
                s_out += o; s_ctx += i + cr + cw; s_usd += usd or 0
            models.sort(key=lambda r: -r["turns"])
            e.update(tokensOutput=s_out, tokensContext=s_ctx, spendUSD=round(s_usd), models=models[:6])
            out_tok += s_out; ctx_tok += s_ctx; spend += s_usd
        else:
            e.update(backgroundJobs=A.get("backgroundJobs", 0), images=A.get("images", 0), tokensTotal=A.get("tokens", 0),
                     spendUSD=None, models=[{"model": m, "turns": n} for m, n in C(A.get("models") or {}).most_common(4)])
        # an agent is something the user types into; a helper only runs jobs other agents or scripts hand it
        e["role"] = "driven" if (e["prompts"] or e["sessions"]) else "helper"
        e["tools"] = [{"name": n, "uses": u} for n, u in C(A.get("tools") or {}).most_common(5)]
        if A.get("fileTypes"):
            e["fileTypes"] = [{"name": n, "edits": u} for n, u in C(A["fileTypes"]).most_common(6) if n != "Other"][:5]
        agents.append(e)
    agents.sort(key=lambda a: -(a["prompts"] + a.get("backgroundJobs", 0)))

    # The crew: agents the user built or put to work (Claude Code subagents)
    agent_letters = iter("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    def agent_label(n):
        if n.lower() in BUILTIN_AGENTS: return n
        if hide_all or n.lower() in hide or (show and n.lower() not in show): return "Private agent " + next(agent_letters, "")
        return n
    runs = C()
    for A in R["agents"].values(): runs.update(A.get("subagents") or {})
    built = {n for n, v in (R.get("crewDefined") or {}).items() if v}
    crew = None
    if built or runs:
        crew = {"agents": len(built | set(runs)), "built": len(built), "usedThisYear": len([n for n, v in runs.items() if v]),
                "runs": sum(runs.values()), "workflows": sum(A.get("workflows", 0) for A in R["agents"].values()),
                "top": [{"name": agent_label(n), "runs": v} for n, v in runs.most_common(5)]}

    code = None
    X = R.get("code")
    if X and X.get("commits"):
        cd = sorted(k for k, v in X["days"].items() if v); cb = cc = 0; pv = None
        for d in cd:
            d = dt.date.fromisoformat(d); cc = cc + 1 if pv and (d - pv).days == 1 else 1; cb = max(cb, cc); pv = d
        code = {"commits": X["commits"], "aiCommits": X["aiCommits"],
                "aiShare": round(X["aiCommits"] / X["commits"], 3), "repos": len([r for r, v in X["repos"].items() if v]),
                "activeDays": len(cd), "longestStreak": cb, "byHour": X["hours"],
                "top": [{"name": label(r), "commits": n} for r, n in C(X["repos"]).most_common(3)],
                "cloudSessions": X.get("cloud", 0), "firstAiCommit": X.get("firstAi"),
                "sources": sorted(set(X.get("sources") or []))}

    return {
        "$schema": SCHEMA,
        "name": name or None, "year": int(R["year"]),
        "generated": dt.date.today().isoformat(),
        "period": {"from": days[0] if days else None, "to": days[-1] if days else None,
                   "firstSeen": min([d for d in (days[0] if days else None, (R.get("code") or {}).get("firstAi")) if d] or [None])},
        "computers": R["machine"].count(" + ") + 1,
        "totals": {"prompts": R["prompts"], "words": R["words"], "sessions": sum(a["sessions"] for a in agents),
                   "activeDays": len(days), "longestStreak": best,
                   "busiestDay": {"date": busiest[0], "prompts": busiest[1]},
                   "tokensOutput": out_tok, "tokensContext": ctx_tok, "spendUSD": round(spend)},
        "rhythm": {"byHour": R["hours"], "byWeekday": R["weekdays"], "byMonth": R["months"],
                   "byDay": {d: R["days"][d] for d in days}},
        "projects": {"count": len([p for p, v in R["projects"].items() if v]),
                     "top": [{"name": label(p), "prompts": n} for p, n in C(R["projects"]).most_common(5)]},
        "tools": agents,
        "crew": crew,
        "code": code,
    }


def page(kind, data, base):
    """A local HTML page that renders with the site's open-source viewer and embeds the data inline."""
    blob = json.dumps(data, separators=(",", ":")).replace("</", "<\\/")
    title = "Year Wrapped" if kind == "story" else "Year Wrapped · head to head"
    body = '<div class="deck" id="deck"></div>' if kind == "story" else '<div class="page" id="page"></div>'
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><link href="https://fonts.googleapis.com/css2?family=Archivo:wght@500;700;900&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{base}site.css"></head><body class="{kind}">{body}
<script>window.WRAPPED_LOCAL = {blob};</script>
<script src="{base}wrapped.js"></script><script src="{base}{'story' if kind == 'story' else 'vs'}.js"></script></body></html>
"""


def load_json(src):
    if src.startswith(("http://", "https://")):
        if "wrapped.json" not in src and not src.endswith(".json"): src = src.rstrip("/") + "/wrapped.json"
        try:
            with urllib.request.urlopen(urllib.request.Request(src, headers={"User-Agent": "year-wrapped"}), timeout=20) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.URLError as e:
            # Python from python.org on macOS often has no CA certificates installed. curl uses the
            # system's trust store and still verifies the certificate, so fetch with curl instead.
            if "CERTIFICATE_VERIFY_FAILED" not in str(e): raise
            out = subprocess.run(["curl.exe" if platform.system() == "Windows" else "curl", "-fsSL", src],
                                 capture_output=True, text=True, timeout=30)
            if out.returncode: raise SystemExit(f"Could not download {src}: {out.stderr.strip()}")
            return json.loads(out.stdout)
    return json.load(open(src, encoding="utf-8"))


def main():
    ap = argparse.ArgumentParser(description="Year Wrapped: your year of building with AI")
    ap.add_argument("--name", default="", help="your first name, shown on the cards")
    ap.add_argument("--year", default=str(dt.date.today().year))
    ap.add_argument("--out", default=".", help="folder to write wrapped.json and the html pages to")
    ap.add_argument("--export", metavar="FILE", help="save this computer's raw counts, to --add on another computer")
    ap.add_argument("--add", metavar="FILE", action="append", default=[], help="combine an --export file from another computer")
    ap.add_argument("--hide", default="", help="comma-separated project names to show as 'Private project'")
    ap.add_argument("--show", default="", help="only show these project names")
    ap.add_argument("--hide-all-projects", action="store_true")
    ap.add_argument("--vs", metavar="URL_OR_FILE", help="someone's wrapped.json (or a site that publishes one) for a head-to-head")
    ap.add_argument("--render", metavar="FILE", help="rebuild wrapped.html from an existing wrapped.json (after adding other agents to it)")
    ap.add_argument("--github", action="store_true", help="also count commits in your GitHub repos that aren't on this computer (needs the gh CLI, signed in)")
    ap.add_argument("--repos", metavar="DIR", action="append", default=[], help="another folder with git repos to count")
    ap.add_argument("--no-git", action="store_true", help="don't count git commits")
    ap.add_argument("--open", action="store_true", help="open the result in your browser")
    ap.add_argument("--site", default=SITE, help=argparse.SUPPRESS)
    a = ap.parse_args()

    if a.render:
        W = json.load(open(a.render, encoding="utf-8"))
        hp = os.path.join(a.out, "wrapped.html")
        open(hp, "w", encoding="utf-8").write(page("story", W, a.site))
        print(f"  Wrote {hp}")
        if a.vs:
            vp = os.path.join(a.out, "head-to-head.html")
            open(vp, "w", encoding="utf-8").write(page("vs", {"a": W, "b": load_json(a.vs)}, a.site)); print(f"  Wrote {vp}"); hp = vp
        if a.open: webbrowser.open("file://" + os.path.abspath(hp).replace("\\", "/"))
        return

    R = new_raw(a.year)
    collect_claude(R, a.year)
    collect_codex(R, a.year)
    if not a.no_git: collect_code(R, a.year, a.repos, CWDS, a.github)
    collect_crew(R, a.repos, CWDS)
    if a.export:
        json.dump(plain(R), open(a.export, "w", encoding="utf-8"))
        print(f"Saved {R['prompts']:,} prompts from {R['machine']} to {a.export}.\n"
              f"Copy it to your main computer and add --add {os.path.basename(a.export)} when you run this there.")
        return
    for f in a.add:
        R = merge(plain(R), json.load(open(f, encoding="utf-8")))
    R["days"], R["projects"] = C(R["days"]), C(R["projects"])
    R["crewDefined"] = C(R.get("crewDefined") or {})
    if not R["prompts"] and not R["agents"]:
        sys.exit(f"No AI agent history from {a.year} found (looked in ~/.claude and ~/.codex).")

    low = lambda s: {x.strip().lower() for x in s.split(",") if x.strip()}
    W = summarise(R, a.name, low(a.hide), a.hide_all_projects, low(a.show))
    os.makedirs(a.out, exist_ok=True)
    jp, hp = os.path.join(a.out, "wrapped.json"), os.path.join(a.out, "wrapped.html")
    json.dump(W, open(jp, "w", encoding="utf-8"), indent=1)
    open(hp, "w", encoding="utf-8").write(page("story", W, a.site))
    t = W["totals"]
    print(f"\n  {t['prompts']:,} prompts · {t['activeDays']} days · {t['sessions']} sessions · ~${t['spendUSD']:,} of Claude tokens")
    print("  Tools: " + (", ".join(f"{g['name']} ({g['prompts']:,} prompts)" for g in W["tools"] if g["role"] == "driven") or "none"))
    helpers = [g for g in W["tools"] if g["role"] == "helper"]
    if W.get("crew"):
        k = W["crew"]
        print(f"  Crew: {k['agents']} agents ({k['built']} built, {k['usedThisYear']} used this year, {k['runs']} runs). Top: " + ", ".join(a["name"] for a in k["top"]))
    if helpers: print("  Helpers: " + ", ".join(f"{g['name']} ({g.get('backgroundJobs', 0)} jobs handed to it)" for g in helpers))
    if W.get("code"):
        k = W["code"]
        print(f"  Commits: {k['commits']:,} in {k['repos']} repos, {round(k['aiShare'] * 100)}% credited to an AI agent ({', '.join(k['sources'])})")
    print("  Top projects: " + ", ".join(p["name"] for p in W["projects"]["top"][:5]) + "   (hide names with --hide or --hide-all-projects)")
    print(f"\n  Wrote {jp}\n  Wrote {hp}")
    target = hp
    if a.vs:
        other = load_json(a.vs)
        vp = os.path.join(a.out, "head-to-head.html")
        open(vp, "w", encoding="utf-8").write(page("vs", {"a": W, "b": other}, a.site))
        print(f"  Wrote {vp}  (you vs {other.get('name') or 'them'})")
        target = vp
    print("\n  Share wrapped.json to let others go head to head with you; drop it on yearwrapped.thonbo.com to view it there.\n")
    if a.open: webbrowser.open("file://" + os.path.abspath(target).replace("\\", "/"))


if __name__ == "__main__":
    main()
