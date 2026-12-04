#!/usr/bin/env python3
"""Claude Code Wrapped: turns your local Claude Code history into a shareable year in review.

Reads only files on this computer (~/.claude) and sends nothing anywhere. Your stats are
packed into the link it prints; the link's #fragment never reaches the web server.

  python3 collect.py --name "Your name"            # print your Wrapped link
  python3 collect.py --export pc.json              # save this computer's stats to merge later
  python3 collect.py --add pc.json --name "You"    # combine with another computer's stats
  python3 collect.py --hide "client-a,client-b"    # hide project names (or --hide-all-projects)
  python3 collect.py --vs "<friend's link>"        # print a head-to-head link

Needs Python 3.8+, no packages. Works on macOS, Linux and Windows.
"""
import argparse, base64, collections, datetime as dt, glob, json, os, platform, sys, webbrowser, zlib

SITE = "https://yearwrapped.thonbo.com/"
HOME = os.path.expanduser("~")

# API list prices per million tokens: input, output, cache read, cache write (5-minute)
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
       ".sh": "Shell", ".ps1": "PowerShell", ".sql": "SQL", ".json": "JSON", ".yml": "YAML", ".yaml": "YAML", ".glsl": "GLSL", ".vue": "Vue", ".svelte": "Svelte"}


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


def transcript_files():
    roots = [os.path.join(HOME, ".claude", "projects")]
    app = {"Darwin": os.path.join(HOME, "Library", "Application Support", "Claude"),
           "Windows": os.path.join(os.environ.get("APPDATA", ""), "Claude")}.get(platform.system(),
           os.path.join(HOME, ".config", "Claude"))
    files = glob.glob(os.path.join(roots[0], "*", "*.jsonl"))
    files += glob.glob(os.path.join(app, "local-agent-mode-sessions", "**", ".claude", "projects", "*", "*.jsonl"), recursive=True)
    return files


def collect(year):
    A = {"v": 2, "machine": platform.node() or "computer", "year": year, "sessions": 0, "prompts": 0, "words": 0,
         "days": collections.Counter(), "hours": [0] * 24, "weekdays": [0] * 7, "months": [0] * 12,
         "projects": collections.Counter(), "tools": collections.Counter(), "langs": collections.Counter(),
         "models": {}}
    seen = set()

    def prompt(t, text, proj):
        A["prompts"] += 1; A["words"] += len(text.split())
        A["days"][t.date().isoformat()] += 1; A["hours"][t.hour] += 1
        A["weekdays"][t.weekday()] += 1; A["months"][t.month - 1] += 1
        if proj: A["projects"][proj] += 1

    for f in transcript_files():
        try: fh = open(f, encoding="utf-8", errors="ignore")
        except OSError: continue
        with fh:
            for line in fh:
                try: e = json.loads(line)
                except ValueError: continue
                ts = e.get("timestamp") or ""
                if not ts.startswith(year): continue
                t = dt.datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone()
                if e.get("sessionId"): seen.add(e["sessionId"])
                msg = e.get("message") or {}
                if e.get("type") == "user" and not e.get("isMeta"):
                    c = msg.get("content"); text = None
                    if isinstance(c, str): text = c
                    elif isinstance(c, list) and not any(isinstance(b, dict) and b.get("type") == "tool_result" for b in c):
                        text = " ".join(b.get("text", "") for b in c if isinstance(b, dict) and b.get("type") == "text") or "[image]"
                    if text is not None and not text.lstrip().startswith(("<", "Caveat:")):
                        prompt(t, text, project_of(e.get("cwd")))
                elif e.get("type") == "assistant":
                    m = msg.get("model") or ""
                    if m and not m.startswith("<"):
                        u = msg.get("usage") or {}
                        r = A["models"].setdefault(m, [0, 0, 0, 0, 0])  # turns, in, out, cache read, cache write
                        r[0] += 1; r[1] += u.get("input_tokens") or 0; r[2] += u.get("output_tokens") or 0
                        r[3] += u.get("cache_read_input_tokens") or 0; r[4] += u.get("cache_creation_input_tokens") or 0
                    for b in msg.get("content") or []:
                        if isinstance(b, dict) and b.get("type") == "tool_use":
                            n = b.get("name", "")
                            if n.startswith("mcp__"):
                                srv = n.split("__")[1]
                                n = {"Claude_Browser": "Browser", "claude-in-chrome": "Chrome"}.get(srv, srv)
                                if len(n) > 24 or n.count("-") > 3: n = "Connectors"
                            if not n.startswith("ccd_"): A["tools"][n] += 1
                            fp = (b.get("input") or {}).get("file_path")
                            if n in ("Write", "Edit") and fp:
                                A["langs"][EXT.get(os.path.splitext(fp)[1].lower(), "Other")] += 1

    # The prompt log keeps typed prompts longer than session files do: add sessions we have no transcript for.
    hist = os.path.join(HOME, ".claude", "history.jsonl")
    extra = set()
    if os.path.exists(hist):
        for line in open(hist, encoding="utf-8", errors="ignore"):
            try: e = json.loads(line)
            except ValueError: continue
            sid, ts, text = e.get("sessionId"), e.get("timestamp"), e.get("display") or ""
            if not ts or sid in seen or text.startswith("/"): continue
            t = dt.datetime.fromtimestamp(ts / 1000) if isinstance(ts, (int, float)) else dt.datetime.fromisoformat(str(ts).replace("Z", "+00:00")).astimezone()
            if str(t.year) != year: continue
            prompt(t, text, project_of(e.get("project")))
            if sid: extra.add(sid)
    A["sessions"] = len(seen) + len(extra)
    return A


def collect_codex(year):
    """Codex CLI history in ~/.codex: sessions you typed into, and jobs another tool (often Claude) handed it."""
    root = os.environ.get("CODEX_HOME") or os.path.join(HOME, ".codex")
    X = {"sessions": 0, "jobs": 0, "prompts": 0, "tokens": 0, "images": 0, "days": collections.Counter(), "models": collections.Counter()}
    if not os.path.isdir(root): return X
    files = glob.glob(os.path.join(root, "sessions", "**", "*.jsonl"), recursive=True)
    files += glob.glob(os.path.join(root, "archived_sessions", "**", "*.jsonl"), recursive=True)
    seen = set()
    for f in files:
        meta, last_total, prompts, day = None, 0, 0, None
        try: fh = open(f, encoding="utf-8", errors="ignore")
        except OSError: continue
        with fh:
            for line in fh:
                try: e = json.loads(line)
                except ValueError: continue
                p = e.get("payload") or {}
                if e.get("type") == "session_meta": meta = p
                elif e.get("type") == "turn_context" and p.get("model"): X["models"][p["model"]] += 1
                elif p.get("type") == "token_count":
                    tot = ((p.get("info") or {}).get("total_token_usage") or {}).get("total_tokens")
                    if tot: last_total = tot
                elif e.get("type") == "response_item" and p.get("type") == "message" and p.get("role") == "user":
                    text = " ".join(c.get("text", "") for c in p.get("content") or [] if isinstance(c, dict))
                    if text.strip() and not text.lstrip().startswith(("<", "#")): prompts += 1
        if not meta: continue
        ts = meta.get("timestamp") or ""
        sid = meta.get("id") or f
        if not ts.startswith(year) or sid in seen: continue
        seen.add(sid)
        day = dt.datetime.fromisoformat(ts.replace("Z", "+00:00")).astimezone().date().isoformat()
        X["days"][day] += 1; X["tokens"] += last_total
        if meta.get("originator") == "codex_exec" or meta.get("source") == "exec": X["jobs"] += 1
        else: X["sessions"] += 1; X["prompts"] += prompts
    img = os.path.join(root, "generated_images")
    for f in glob.glob(os.path.join(img, "**", "*"), recursive=True):
        if os.path.isfile(f) and dt.datetime.fromtimestamp(os.path.getmtime(f)).year == int(year): X["images"] += 1
    return X


def merge(a, b):
    for k in ("sessions", "prompts", "words"): a[k] += b[k]
    for k in ("hours", "weekdays", "months"): a[k] = [x + y for x, y in zip(a[k], b[k])]
    for k in ("days", "projects", "tools", "langs"): a[k] = collections.Counter(a[k]) + collections.Counter(b[k])
    for m, r in b["models"].items():
        a["models"][m] = [x + y for x, y in zip(a["models"].get(m, [0] * 5), r)]
    ca, cb = a.setdefault("codex", {}), b.get("codex") or {}
    for k in ("sessions", "jobs", "prompts", "tokens", "images"): ca[k] = ca.get(k, 0) + cb.get(k, 0)
    for k in ("days", "models"): ca[k] = collections.Counter(ca.get(k) or {}) + collections.Counter(cb.get(k) or {})
    a["machine"] = a["machine"] + " + " + b["machine"]
    return a


def summarise(A, name, hide, hide_all, show):
    days = sorted(A["days"])
    best = cur = 0; prev = None
    for d in days:
        d = dt.date.fromisoformat(d)
        cur = cur + 1 if prev and (d - prev).days == 1 else 1
        best = max(best, cur); prev = d
    y0 = dt.date(int(A["year"]), 1, 1)
    daygrid = [0] * 366
    for d, n in A["days"].items(): daygrid[(dt.date.fromisoformat(d) - y0).days] = n
    while daygrid and daygrid[-1] == 0: daygrid.pop()

    letters = iter("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
    def label(p):
        if hide_all or p.lower() in hide or (show and p.lower() not in show): return "Private project " + next(letters, "")
        return p
    projects = [[label(p), n] for p, n in A["projects"].most_common(5)]

    spend = 0.0; tok_out = tok_cache = 0; models = []
    for m, (turns, i, o, cr, cw) in A["models"].items():
        p = price(m); cost = (i * p[0] + o * p[1] + cr * p[2] + cw * p[3]) / 1e6 if p else 0
        spend += cost; tok_out += o; tok_cache += cr + cw + i
        models.append([m, turns, round(cost)])
    models.sort(key=lambda r: -r[1])
    busiest = max(A["days"].items(), key=lambda kv: kv[1]) if A["days"] else ("", 0)
    return {
        "v": 2, "n": name or "", "y": A["year"], "p": A["prompts"], "w": A["words"], "s": A["sessions"],
        "ad": len(days), "st": best, "bd": list(busiest), "h": A["hours"], "wd": A["weekdays"], "m": A["months"],
        "d": daygrid, "pr": projects, "pc": len(A["projects"]),
        "t": [[t, n] for t, n in A["tools"].most_common(5)],
        "l": [[l, n] for l, n in A["langs"].most_common(6) if l != "Other"][:5],
        "mo": models[:5], "to": tok_out, "tc": tok_cache, "$": round(spend),
        "cx": codex_summary(A.get("codex") or {}),
        "f": days[0] if days else "", "e": days[-1] if days else "", "pcs": A["machine"].count("+") + 1,
    }


def codex_summary(X):
    if not (X.get("sessions") or X.get("jobs") or X.get("images")): return None
    top = collections.Counter(X.get("models") or {}).most_common(1)
    return {"s": X.get("sessions", 0), "p": X.get("prompts", 0), "j": X.get("jobs", 0), "t": X.get("tokens", 0),
            "i": X.get("images", 0), "ad": len(X.get("days") or {}), "m": top[0][0] if top else ""}


def encode(obj):
    raw = zlib.compress(json.dumps(obj, separators=(",", ":")).encode(), 9)
    return base64.urlsafe_b64encode(raw).decode().rstrip("=")


def main():
    ap = argparse.ArgumentParser(description="Claude Code Wrapped")
    ap.add_argument("--name", default="", help="your first name, shown on the cards")
    ap.add_argument("--year", default=str(dt.date.today().year))
    ap.add_argument("--export", metavar="FILE", help="save this computer's stats to merge on another computer")
    ap.add_argument("--add", metavar="FILE", action="append", default=[], help="merge stats exported on another computer")
    ap.add_argument("--hide", default="", help="comma-separated project names to hide")
    ap.add_argument("--show", default="", help="only show these project names, hide the rest")
    ap.add_argument("--hide-all-projects", action="store_true")
    ap.add_argument("--vs", metavar="LINK", help="a friend's Wrapped link: prints your head-to-head link")
    ap.add_argument("--out", metavar="FILE", help="also write a data.js file (for hosting your own page)")
    ap.add_argument("--open", action="store_true", help="open the link in your browser")
    a = ap.parse_args()

    A = collect(a.year)
    A["codex"] = collect_codex(a.year)
    if a.export:
        cx = A["codex"]
        A2 = dict(A, days=dict(A["days"]), projects=dict(A["projects"]), tools=dict(A["tools"]), langs=dict(A["langs"]),
                  codex=dict(cx, days=dict(cx["days"]), models=dict(cx["models"])))
        json.dump(A2, open(a.export, "w", encoding="utf-8"))
        print(f"Saved {A['prompts']} prompts from {A['machine']} to {a.export}. Copy it to your other computer and run:\n"
              f"  python3 collect.py --add {os.path.basename(a.export)}")
        return
    for f in a.add:
        A = merge(A, json.load(open(f, encoding="utf-8")))
    if not A["prompts"]:
        sys.exit(f"No Claude Code history from {a.year} found in {os.path.join(HOME, '.claude')}.")
    low = lambda s: {x.strip().lower() for x in s.split(",") if x.strip()}
    S = summarise(A, a.name, low(a.hide), a.hide_all_projects, low(a.show))
    code = encode(S)
    link = SITE + "#d=" + code
    if a.out:
        open(a.out, "w", encoding="utf-8").write("window.WRAPPED_CODE = " + json.dumps(code) + ";\n")
    print(f"\n  {S['p']:,} prompts · {S['ad']} days · {S['s']} sessions · about ${S['$']:,} of tokens")
    if S["cx"]:
        c = S["cx"]
        print(f"  Codex: {c['p']:,} prompts in {c['s']} sessions, {c['j']} jobs handed to it, {c['i']} images")
    print(f"  Top projects: {', '.join(p for p, _ in S['pr'][:3])}  (hide names with --hide or --hide-all-projects)\n")
    if a.vs:
        other = a.vs.split("#d=")[-1].split("&")[0]
        link = SITE + "vs.html#a=" + code + "&b=" + other
        print("  Your head-to-head:\n  " + link + "\n")
    else:
        print("  Your Wrapped (your stats live in the link itself, nothing is uploaded):\n  " + link + "\n")
    if a.open: webbrowser.open(link)


if __name__ == "__main__":
    main()
