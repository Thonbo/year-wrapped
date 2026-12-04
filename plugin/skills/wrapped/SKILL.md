---
name: wrapped
description: Make the user's Claude Code Wrapped, a year-in-review story of their Claude Code use, and head-to-head links against friends. Use when the user types /wrapped, asks for their Claude Code Wrapped or year in review, or pastes a yearwrapped.thonbo.com link to compare against.
---

# Claude Code Wrapped

Turn the user's local Claude Code history into a shareable Wrapped link. The script reads `~/.claude` on this computer, prints totals, and packs them into a link. Nothing is uploaded: the stats live in the part of the link after `#`.

## Steps

1. Ask for the user's first name if you don't know it. If they pasted a friend's yearwrapped.thonbo.com link, keep it for `--vs`.
2. Run the bundled script with Python 3 (`python3` on macOS and Linux, `python` on Windows):

   ```
   python3 "${CLAUDE_PLUGIN_ROOT}/skills/wrapped/collect.py" --name "<first name>"
   ```

   Add `--vs "<friend's link>"` when they gave you one.
3. The output lists their top projects. Before you give them the link, show those project names and ask whether any should be hidden, since a link can be shared publicly. Client or employer names are the usual ones. Rerun with `--hide "name one,name two"`, or `--hide-all-projects`.
4. Give them the link, and say they can open it, share it, or send it to a friend with "Challenge a friend" on the last card.

## More than one computer

Claude Code keeps history per computer, not per account. If the user works on several machines, have them run this on each other computer:

```
curl -fsSL https://yearwrapped.thonbo.com/collect.py -o collect.py
python3 collect.py --export other-computer.json
```

(On Windows: `curl.exe` and `python`.) Then, on this computer, add `--add <path to other-computer.json>` to the command in step 2. Repeat `--add` for each file.

## Notes

- Token spend is an estimate at Claude API list prices, not what a subscription costs.
- If the script finds no history for this year, say so and stop. Don't invent numbers.
