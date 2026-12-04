---
name: wrapped
description: Make the user's Year Wrapped, a year-in-review story of building with AI agents (Claude Code, Codex and others), and head-to-head scoreboards against other people's wrapped.json. Use when the user types /wrapped, asks for their Year Wrapped, AI Wrapped, Claude Code Wrapped or year in review, or mentions yearwrapped.thonbo.com.
---

# Year Wrapped

Turn the user's local AI agent history into `wrapped.json` (counts only, open format), `wrapped.html` (the story) and, with `--vs`, `head-to-head.html`. Nothing is uploaded. The full agent instructions live at https://yearwrapped.thonbo.com/llms.txt; this skill bundles the same script.

## Steps

1. Ask for the user's first name if you don't know it. Tell them the script reads `~/.claude` and `~/.codex` on this computer and saves counts only.
2. Run the bundled script with Python 3 (`python3` on macOS and Linux, `python` on Windows) in a folder the user picks, or a new one:

   ```
   python3 "${CLAUDE_PLUGIN_ROOT}/skills/wrapped/collect.py" --name "<first name>"
   ```

   For a head-to-head add `--vs <url or path of someone's wrapped.json>`. `--vs https://yearwrapped.thonbo.com` compares with Philip, the author.
3. The output lists their top projects. Before anything is shared, show those names and ask whether any should be hidden (clients and employers usually should). Rerun with `--hide "name one,name two"` or `--hide-all-projects`.
4. Open the result with `--open`, or open `head-to-head.html` / `wrapped.html` yourself.
5. To share: they publish `wrapped.json` anywhere, and others view it at `https://yearwrapped.thonbo.com/?src=<url>`.

## Other AI tools

If the user also builds with tools the script doesn't read (Cursor, Gemini CLI, Copilot and so on) and you can read that tool's local history with their permission, follow "The user uses other AI tools" in https://yearwrapped.thonbo.com/llms.txt: add an `agents` entry with counts only, then `--render wrapped.json`.

## More than one computer

History is kept per computer, not per account. On each other computer: download `https://yearwrapped.thonbo.com/collect.py` and run `python3 collect.py --export other.json`. Then add `--add <path>` to step 2.

## Notes

- Spend is the same tokens at public API list prices, not what a subscription costs.
- If no history is found for this year, say so and stop. Don't invent numbers.
