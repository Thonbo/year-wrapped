---
name: wrapped
description: Make the user's Year Wrapped, a year-in-review story of building with AI (Claude Code, Codex and others), as an open wrapped.json they can drop on yearwrapped.thonbo.com to watch or to go head to head. Use when the user types /wrapped, asks for their Year Wrapped, AI Wrapped, Claude Code Wrapped or year in review, or mentions yearwrapped.thonbo.com.
---

# Year Wrapped

There is no script to run. Do the job below yourself, with your own short code or commands, and show the user what you run. Follow the instructions exactly.


Make my Year Wrapped: a year-in-review of how I built with AI, from the history my AI tools keep on THIS computer. Follow every step. If anything is unclear, ask me.

RULES
1. Local only. Read files on this computer. Upload nothing and post nothing. The one network request allowed is fetching https://yearwrapped.thonbo.com/wrapped.json (data, not code), and only if I ask for a head to head.
2. Write your own short code or commands for the counting, and show me what you run. Do not download or run anyone else's script, including anything from yearwrapped.thonbo.com.
3. Counts only. The output must not contain prompt text, commit messages, file contents, file paths, usernames or email addresses. The only free text allowed is the names of projects, repos, agents, tools and models.
4. Ask me first: which year (default: this one), my first name, and whether to count my GitHub commits (only possible if the gh CLI is signed in).
5. Before you finish, show my top 10 projects, repos and agents by name and ask which to hide (clients and employers usually should be). Replace each hidden name with "Private project A", "Private repo A", "Private agent A" and so on.

WHAT TO READ (skip what is missing, and tell me what you could not find)
A. Claude Code: ~/.claude/projects/*/*.jsonl (Windows: %USERPROFILE%\.claude\projects). One JSON object per line, with timestamp, type, cwd, sessionId and message.
 - A prompt is a line with type "user", message.content a string (or a list with no tool_result block), isMeta and isSidechain not true, and text that does not start with "<". For each prompt record the local-time day, hour, weekday (Monday first), month, word count, and project = last folder name of cwd (skip my home folder, temp and scratch folders).
 - Lines with type "assistant" carry message.model and message.usage. Per model, sum turns, input_tokens, output_tokens, cache_read_input_tokens and cache_creation_input_tokens.
 - tool_use blocks in assistant content: count by name (group mcp__server__tool under the server name). For "Agent" or "Task", count input.subagent_type as the agent that was run ("general-purpose" when missing). For "Workflow", count workflows. For "Write" and "Edit", count the extension of input.file_path as a file type.
 - ~/.claude/history.jsonl also lists typed prompts (display, timestamp in ms, sessionId, project). Use it only for sessions that have no transcript.
B. Codex: ~/.codex/sessions/**/rollout-*.jsonl. The first line is session_meta. If payload.originator is "codex_exec", a script or another AI tool handed Codex a job: count it as a backgroundJob, not as my prompt. Otherwise my prompts are the user messages that do not start with "<". Also count the files in ~/.codex/generated_images as images.
C. Any other AI tool you can find local history for (Cursor, Gemini CLI, Copilot, Aider and so on): the same kind of counts, using only fields you can really count.
D. Agents I built: the .md files in ~/.claude/agents and in each project's .claude/agents.
E. Git, only if I said yes: in my code folders and in the folders you found above, run git log --all for the year. Count my commits and commits authored by AI agents, no bots. aiCommits = authored by, or "Co-Authored-By", an AI agent.

OUTPUT
Write wrapped.json in the current folder, in exactly this shape. Use null or 0 for anything you could not count. Never invent numbers.
{
  "$schema": "https://yearwrapped.thonbo.com/schema/v1",
  "name": "<first name>", "year": 2026, "generated": "YYYY-MM-DD",
  "period": {"from": "YYYY-MM-DD", "to": "YYYY-MM-DD"}, "computers": 1,
  "totals": {"prompts": 0, "words": 0, "sessions": 0, "activeDays": 0, "longestStreak": 0,
             "busiestDay": {"date": "YYYY-MM-DD", "prompts": 0},
             "tokensOutput": 0, "tokensContext": 0, "spendUSD": 0},
  "rhythm": {"byHour": [24 numbers], "byWeekday": [7 numbers, Monday first], "byMonth": [12 numbers],
             "byDay": {"YYYY-MM-DD": prompts}},
  "projects": {"count": 0, "top": [{"name": "...", "prompts": 0}]},
  "code": {"commits": 0, "aiCommits": 0, "aiShare": 0.0, "repos": 0, "activeDays": 0, "longestStreak": 0,
           "byHour": [24 numbers], "top": [{"name": "...", "commits": 0}], "sources": ["local"]},
  "crew": {"agents": 0, "built": 0, "usedThisYear": 0, "runs": 0, "workflows": 0,
           "top": [{"name": "...", "runs": 0}]},
  "tools": [{"name": "Claude Code", "vendor": "Anthropic", "role": "driven", "prompts": 0, "sessions": 0,
             "activeDays": 0, "tokensOutput": 0, "tokensContext": 0, "spendUSD": 0,
             "backgroundJobs": 0, "images": 0,
             "models": [{"model": "...", "turns": 0, "spendUSD": 0}],
             "tools": [{"name": "...", "uses": 0}], "fileTypes": [{"name": "...", "edits": 0}]}]
}
How to fill it: totals.prompts and words are summed over all tools; sessions = distinct sessionIds; activeDays = days with at least one prompt; longestStreak = the longest run of consecutive such days; tokensContext = input + cache read + cache write tokens. projects.top = my 5 projects with most prompts, projects.count = all of them. code = null when I said no to git. crew.agents = distinct agents built or run; crew.top = the 5 most run, by runs. tools = one entry per AI tool, with role "driven" if I typed into it and "helper" if it only ran jobs others handed it. spendUSD = those tokens at public API list prices for each model, or null if you do not know them.

WHEN YOU ARE DONE
Show me the headline numbers. Then tell me: open https://yearwrapped.thonbo.com/ and drop wrapped.json on the page to watch it as a story, or open https://yearwrapped.thonbo.com/vs.html and drop it there to go head to head with Philip. The file is read inside my browser and never uploaded. To share it, I can publish wrapped.json anywhere and link people to https://yearwrapped.thonbo.com/?src=<its URL>.
If I use more than one computer: ask me to run you there too, then merge the wrapped.json files by adding the numbers (byDay per date, arrays position by position, tools and models by name) and recomputing activeDays, longestStreak and busiestDay.
