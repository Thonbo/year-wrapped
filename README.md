# Year Wrapped

Your year of building with AI, told as a tap-through story, with head-to-head scoreboards against anyone who has one.

**See one: [yearwrapped.thonbo.com](https://yearwrapped.thonbo.com)** · **Make yours: [yearwrapped.thonbo.com/make.html](https://yearwrapped.thonbo.com/make.html)**

- **One prompt, no script.** You paste a prompt into your own coding agent. It counts your local history with its own short code, shows you what it runs, then compares you with someone else's wrapped.json itself. There is nothing to download or install.
- **Any agent, any model.** The prompt covers Claude Code and Codex and tells the agent to count any other AI tool it can find history for.
- **Open format.** The result is a plain `wrapped.json` with counts only ([schema](site/schema/v1), [example](site/wrapped.json)). No prompt text, commit messages, file contents or paths.
- **Nothing uploaded.** You watch it by dropping the file on the site. It's read inside your browser.

## Make yours

Copy the prompt from [yearwrapped.thonbo.com/make.html](https://yearwrapped.thonbo.com/make.html) (it's plain text: [`site/prompt.txt`](site/prompt.txt)) and paste it into Claude Code, Codex or any agent that can read files on your computer. It will:

1. ask for the year, your first name, and whether to count your GitHub commits;
2. read your local history and write `wrapped.json`;
3. show your top projects, repos and agents by name and ask which to hide (clients usually), before you share anything.

It then fetches the author's `wrapped.json` (data only), scores the two of you row by row in the chat, and saves `head-to-head.md`. To compare with a friend instead, swap the `COMPARE WITH` line for their link. Prefer a page? Drop your `wrapped.json` on [yearwrapped.thonbo.com](https://yearwrapped.thonbo.com) for the story, or on [`/vs.html`](https://yearwrapped.thonbo.com/vs.html) for the scoreboard.

In Claude Code you can also install the same instructions as a skill and type `/wrapped`:

```text
/plugin marketplace add Thonbo/year-wrapped
/plugin install wrapped@year-wrapped
```

## Sharing and head to head

Publish your `wrapped.json` anywhere: your site, a gist, a repo. Then:

- `https://yearwrapped.thonbo.com/?src=<url>` plays it as a story
- `https://yearwrapped.thonbo.com/vs.html?a=<url>&b=<url>` puts two side by side
- or drop a file on either page; it never leaves your browser

## More than one computer

Agents keep history on each computer, not in your account. Run the prompt on each one, then give the files to one agent and ask it to merge them. The prompt says how (add the numbers, recompute streaks).

## What gets counted

| Source | What |
|---|---|
| Claude Code: `~/.claude/projects`, `~/.claude/history.jsonl` | prompts, words, sessions, days and hours, projects, models, tools, file types edited, tokens, subagent runs |
| Codex: `~/.codex/sessions`, `~/.codex/generated_images` | prompts you typed, background jobs other tools handed it (`codex exec`), images generated |
| Agents you built: `.claude/agents/*.md` | the crew |
| Git, if you say yes | your commits and AI-authored commits, AI share, streak |
| Anything else | the agent counts what it can find |

## Layout

```text
site/                 the static site: story (index), head to head (vs), make, prompt.txt, llms.txt, schema
src/                  the parts llms.txt and the skill are built from
make-llms.sh          builds site/llms.txt and plugin/skills/wrapped/SKILL.md from site/prompt.txt
plugin/               the /wrapped skill for Claude Code
reference/collect.py  a reference counter that follows the same rules, to read and check; the flow above never asks anyone to run it
netlify.toml          publishes site/
```

## Credits

Inspired by [lpcode808/Wrapped-Claude-Code](https://github.com/lpcode808/Wrapped-Claude-Code) and [Philip Lau's Claude Wrapped 2026](https://lauphilip.github.io/claude-wrapped-2026/). MIT licensed.
