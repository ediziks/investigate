# Setup mode (`/investigate:investigate setup`)

Goal: every route in sources.md that can work on this machine works, and the user knows what each missing route would add. Talk in the user's language, in plain words. Be patient and keep helping when a step fails: read the error, find the cause, try the next fix.

## 1. Check

Run `sh ${CLAUDE_SKILL_DIR}/scripts/check.sh` and show the result as a short table: tool or route, status, what it adds, next step. Statuses: ok, missing, needs-account, failed. The plugin's own MCP route (Exa) loads with the plugin; `/mcp` shows whether it is connected, and whether the optional DeepWiki connector is.

Then say in two or three lines what already works without any account (Exa search, Jina reader, Hacker News, Reddit reading via Arctic Shift, context7 docs, official sites) and what the missing pieces would add.

## 2. Install what is missing

Go through the missing tools in this order: `gh`, `pdftotext`, `yt-dlp`. For each one:
1. Say in one line what it adds.
2. Show the exact command from check.sh's fix column.
3. Run it only after the user says yes. A global install, `sudo`, or anything placed on PATH always needs this yes.
4. Verify it with check.sh again.

## 3. Connect accounts (each one optional)

For each route below, say what it adds, what account it needs, and any risk. Then guide the user one step at a time, and verify with a real read before you call it working.

- **GitHub (`gh`)**: GitHub facts, issues and releases with a higher request limit (the plugin itself installs and updates without a login). Steps: the login asks questions, so the user runs it in a normal terminal window, not inside Claude Code: `gh auth login` (choose GitHub.com, HTTPS, and login with a web browser). Verify: `gh api user --jq .login`.
- **DeepWiki** (optional, no account): explanations of public GitHub repositories, for questions about how a project works. It is a free remote service run by Cognition, not bundled with the plugin. Command: `claude mcp add -s user -t http deepwiki https://mcp.deepwiki.com/mcp`. Run it only after the user says yes (it changes the user's Claude Code settings); it loads in the next session. Verify with `/mcp`.
- **Exa API key** (optional): Exa works without a key but has a rate limit. A free key from `https://dashboard.exa.ai` lifts it. The user enters it with `/plugin configure investigate@investigate-tools`; after saving the key, run `/reload-plugins` (or restart Claude Code) so Exa uses it. Offer the key when the user hits the limit or asks, not by default. The key is stored in the system's secure credential store. Never ask the user to paste the key into the chat.

## 4. Fewer permission prompts (optional)

If the user finds the permission prompts tiring, offer allow rules for the plugin's own read-only scripts, and only those: `Bash(python3 <skill folder>/scripts/read_url.py:*)` and `Bash(python3 <skill folder>/scripts/hn.py:*)`, with the real path of the skill folder filled in. Say that a rule allows every command that starts with its text, which is why no rule is offered for `curl`, `gh` or any other general tool (extra flags could upload a file, write one, or change something with the user's login), and that the path changes when the plugin updates, so setup can offer the rules again then. Show the exact rules and the settings file (`~/.claude/settings.json`), and add them only after a yes. Never suggest broad rules such as `Bash(*)`, `Bash(curl *)` or `Bash(gh *)`.

## 5. Finish

Run check.sh again and show the final table. List what works now, what is still missing and why, and the one next step for each missing route. Setup can run again at any time; it only changes what the user approves.

## Rules for setup

- Never get past a bot check, captcha, login wall or paywall, and never ask for passwords. The user logs in themselves, in their own browser or terminal.
- Never edit files inside the plugin's install folder; updates overwrite them.
- Never change shell profiles, system settings or Claude Code settings without the user's OK for that exact change.
