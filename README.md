# Claude Code Wrapped

Your year with Claude Code, told as a tap-through story, plus head-to-head scoreboards against your friends.

**See one: [yearwrapped.thonbo.com](https://yearwrapped.thonbo.com)** · **Make yours: [yearwrapped.thonbo.com/make.html](https://yearwrapped.thonbo.com/make.html)**

It's built from your own local Claude Code history. Nothing is uploaded: the script packs your totals into the part of the link after `#`, which browsers never send to a server.

## Make yours

### Let Claude Code do it

Paste this into Claude Code:

```text
Make my Claude Code Wrapped. Download https://yearwrapped.thonbo.com/collect.py and run it with python, using --name and my first name. Before you show me the link, list my top projects and ask whether any names should be hidden (then rerun with --hide).
```

Or install it as a plugin and type `/wrapped`:

```text
/plugin marketplace add Thonbo/claude-code-wrapped
/plugin install wrapped@claude-code-wrapped
```

### Or run it yourself

```bash
curl -fsSL https://yearwrapped.thonbo.com/collect.py -o collect.py
python3 collect.py --name "Your name" --open
```

On Windows, use `curl.exe` and `python`. Python 3.8 or newer, no packages.

| Option | What it does |
|---|---|
| `--name "Ana"` | Your first name on the cards |
| `--hide "client-a,client-b"` | Shows these projects as "Private project" |
| `--show "a,b"` | Shows only these project names and hides the rest |
| `--hide-all-projects` | No project names at all |
| `--export pc.json` | Saves this computer's stats to combine on another computer |
| `--add pc.json` | Combines stats exported on another computer (repeatable) |
| `--vs "<link>"` | Prints a head-to-head link against a friend's Wrapped |
| `--year 2025` | Another year |
| `--open` | Opens the link in your browser |

### More than one computer

Claude Code keeps history on each computer, not in your account. Run `--export` on each other computer, copy the files over, and `--add` them.

## What it counts

From `~/.claude/projects` (session transcripts), `~/.claude/history.jsonl` (the prompt log, which often goes back further than the transcripts) and Claude desktop Cowork sessions:

- prompts you typed, words, sessions, active days and longest streak
- hours, weekdays and months
- projects (folder names), Claude's tools, models and the file types it edited
- tokens, and spend estimated at Claude API list prices
- Codex, if you use it (`~/.codex`): prompts you typed into Codex, background jobs other tools handed it (like Claude rendering images through `codex exec`), and images it generated

Prompts and file contents never leave your computer. Only the counts go into the link.

## Head to head

Every Wrapped ends with **Challenge a friend**, which opens `vs.html#b=<your stats>`. Your friend runs the script with `--vs` (or pastes their own link), and gets `vs.html#a=<theirs>&b=<yours>`: a scoreboard with both sets of stats in the link. No accounts, no database.

## Layout

```text
plugin/skills/wrapped/collect.py   the collector (also served at /collect.py)
plugin/skills/wrapped/SKILL.md     the /wrapped skill
site/                              the static site: index.html (story), vs.html (scoreboard), make.html
netlify.toml                       publishes site/ and copies collect.py into it
```

To host your own page, run `collect.py --out site/data.js` and deploy `site/`.

## Credits

Inspired by [lpcode808/Wrapped-Claude-Code](https://github.com/lpcode808/Wrapped-Claude-Code) and [Philip Lau's Claude Wrapped 2026](https://lauphilip.github.io/claude-wrapped-2026/). MIT licensed.
