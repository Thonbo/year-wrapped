#!/bin/sh
# llms.txt = agent header + the prompt. Run by the Netlify build and before committing.
cd "$(dirname "$0")" && cat src/llms-head.txt site/prompt.txt > site/llms.txt
# the /wrapped skill carries the same prompt, so the plugin works offline
{ cat src/skill-head.md; echo; cat site/prompt.txt; } > plugin/skills/wrapped/SKILL.md
