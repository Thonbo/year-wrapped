# Year Wrapped

Your year of building with AI, told as a tap-through story, with head-to-head scoreboards against anyone who publishes theirs.

**See one: [yearwrapped.thonbo.com](https://yearwrapped.thonbo.com)** · **Make yours: [yearwrapped.thonbo.com/make.html](https://yearwrapped.thonbo.com/make.html)**

- **Any agent, any model.** Reads Claude Code and Codex out of the box. Other tools can be added by your agent, following [`llms.txt`](site/llms.txt).
- **Open format.** Your result is a plain `wrapped.json` with counts only ([schema](site/schema/v1), [example](site/wrapped.json)). No prompt text, no file contents.
- **Nothing uploaded.** Everything runs on your computer. The site reads a dropped file in your browser.

## Make yours

Ask your coding agent:

```text
Make my Year Wrapped from yearwrapped.thonbo.com and put me head to head with Philip.
```

It reads [`/llms.txt`](https://yearwrapped.thonbo.com/llms.txt), runs the collector on your history, asks which project names to hide, and opens your Wrapped and the scoreboard.

Or run it yourself:

```bash
curl -fsSL https://yearwrapped.thonbo.com/collect.py -o collect.py
python3 collect.py --name "Your name" --vs https://yearwrapped.thonbo.com/wrapped.json --open
```

On Windows, use `curl.exe` and `python`. Python 3.8 or newer, no packages.

In Claude Code you can also install it as a plugin and type `/wrapped`:

```text
/plugin marketplace add Thonbo/year-wrapped
/plugin install wrapped@year-wrapped
```

### Options

| Option | What it does |
|---|---|
| `--name "Ana"` | Your first name on the cards |
| `--vs <url or file>` | Writes `head-to-head.html` against someone's wrapped.json (a site URL works if it publishes `/wrapped.json`) |
| `--hide "client-a,client-b"` | Shows these projects as "Private project" |
| `--show "a,b"` | Shows only these project names |
| `--hide-all-projects` | No project names at all |
| `--export pc.json` / `--add pc.json` | Combine computers: export on one, add on the other |
| `--render wrapped.json` | Rebuild the pages from an edited wrapped.json |
| `--out <folder>` | Where to write the files (default: current folder) |
| `--year 2025` | Another year |
| `--open` | Open the result in your browser |

## Sharing and head to head

Publish your `wrapped.json` anywhere: your own site, a gist, a repo. Then:

- `https://yearwrapped.thonbo.com/?src=<url>` plays it as a story
- `https://yearwrapped.thonbo.com/vs.html?a=<url>&b=<url>` puts two side by side
- or drop the file on either page; it's read in the browser and never uploaded

## What it counts

| Source | What |
|---|---|
| Claude Code: `~/.claude/projects`, `~/.claude/history.jsonl`, Claude desktop Cowork sessions | prompts, words, sessions, days and hours, projects, models, tools, file types edited, tokens, spend at API list prices |
| Codex: `~/.codex/sessions`, `~/.codex/generated_images` | prompts you typed, background jobs other agents or scripts handed it (`codex exec`), models, images generated, tokens |
| Anything else | Added by your agent as an `agents` entry, see `llms.txt` |

## Layout

```text
plugin/skills/wrapped/collect.py   the collector (served at /collect.py)
plugin/skills/wrapped/SKILL.md     the /wrapped skill for Claude Code
site/                              the static site: story (index), head to head (vs), make, llms.txt, schema
netlify.toml                       publishes site/ and copies collect.py into it
```

## Credits

Inspired by [lpcode808/Wrapped-Claude-Code](https://github.com/lpcode808/Wrapped-Claude-Code) and [Philip Lau's Claude Wrapped 2026](https://lauphilip.github.io/claude-wrapped-2026/). MIT licensed.
