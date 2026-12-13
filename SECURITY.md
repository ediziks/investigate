# Security

## Reporting a vulnerability

Please report security problems privately through GitHub: open the repository's **Security** tab and choose **Report a vulnerability**. Only the maintainer sees the report. Please don't open a public issue for a security problem.

Worth reporting, for example:
- a script or instruction that runs a command, sends data or contacts a service that the README's "What the plugin runs, sends and fetches" does not list;
- page content that can make the skill run commands, change settings or leave its work folder (prompt injection);
- anything that could expose a credential, a token or the user's personal data;
- a way past the rules the plugin promises to keep, such as reading through a login wall or a paywall.

This is a one-person side project, so there are no guaranteed response times. Every report is read and answered as soon as I can; a confirmed problem gets fixed first, released as a new version with a changelog entry, and made public once the fix is out, in agreement with you. You are credited unless you ask not to be.

Only the newest release is supported. Other problems go to the [issue form](https://github.com/ediziks/investigate/issues/new/choose).

## Code scanning and tests

GitHub's code scanning (CodeQL, default setup for Python) runs on every push and once a week; its first run on 12 December 2026 found no alerts. About 1,450 tests of the scripts run on Linux, macOS and Windows on every change, in the repository's CI.

## What security scanners report

Skill scanners are a good habit, and you may run one on this plugin. NVIDIA's SkillSpector (v2.13.4, static scan without its model pass, run on the plugin folder of this release) rates it **100 of 100, "DO_NOT_INSTALL"**, from ten HIGH findings in four kinds. They are listed here with the code they point at, so you can judge them yourself:

| Finding | Where | What the code does |
|---|---|---|
| AS1, agent config directory access | `skills/investigate/references/setup.md`, line 31 | Text, not code. If you find the permission prompts tiring, setup mode may offer allow rules for the plugin's own two reading scripts (`read_url.py`, which reads pages and saves copies in its own folder, and `hn.py`, which reads Hacker News), shows them with the path `~/.claude/settings.json`, and adds them only after you say yes. It offers no rule for `curl`, `gh` or other general tools, because a rule allows every command that starts with its text. |
| AST5, `os.execv` (five scripts) | `scripts/read_url.py` line 106, `scripts/read_service.py` line 55, `scripts/first_reply.py` line 94, `scripts/read_browser.py` line 73, `scripts/browser_setup.py` line 59 | The Python version guard. On a Python older than 3.11 the script looks on your PATH for a `python3.N` of 3.11 or newer, checks that it really starts (running it with a one-line version check), and restarts itself with it. |
| AST5, `os.execve` | `scripts/read_browser.py`, line 786 | Once the browser fallback is set up, a browser read hands itself over to the Python inside the browser's own folder, where Playwright is installed. It runs the same script, nothing else. |
| E2, environment copied | `scripts/browser_setup.py` line 97, `scripts/read_browser.py` line 782 | The browser setup and the hand-over above start the plugin's own child processes (pip and Playwright's installer, and the browser folder's Python) with your environment, so your PATH and network settings still apply. Setup removes pip's and Playwright's own settings (`PIP_*`, `PLAYWRIGHT_*`) so that no index, proxy or download host set there is used. Nothing from the environment is logged or sent anywhere. |
| TT1, environment value flows into `subprocess.Popen` | `scripts/read_url.py`, line 371 | Starts the bundled page converter (`convert_worker.py`) as a child process with a time limit. The only environment it passes is `PATH`; nothing else from your environment reaches the child. |

The same scan lists 31 MEDIUM and 2 LOW findings. They point at: the setup text (an allow rule stays in your settings; the browser step installs into one folder only after your yes); the install commands the tool check prints for missing tools (some start with `sudo`; setup runs one only after your yes, and never runs `sudo` for the browser); `subprocess` calls that test a newer Python in the version guard, start the bundled converter, ask `ps` for memory use or the browser's child processes, hand a browser read to the browser folder's Python, and ask `claude --version` for the problem report; the browser setup's size count of its own folder; the stop hook's optional log file, which only its tests set; the tool check's test calls to the Exa search service and the reading service; the reader's handling of saved pages and its time limits; and wording in the skill's rules. The two LOW findings look up a memory limit and the stop signals by name, for the systems that have them. To repeat the scan: `skillspector scan plugins/investigate --no-llm`.

A scanner reads each file on its own and cannot know what the plugin is for, so research tools that fetch pages and run scripts get flagged often. One 2026 study found that scanners flag between 3.8% and 41.9% of skills, and that 0.52% still looked suspicious once each skill was checked against its own repository ([arXiv 2603.16572](https://arxiv.org/abs/2603.16572)). Read the flagged lines above; if anything there or elsewhere looks wrong to you, please report it as described at the top.

## What Anthropic's plugin directory reports

The plugin is not in Anthropic's plugin directory. The directory's own check (run on 12 December 2026, nothing submitted) refuses it for one reason that cannot be fixed without removing the page reader: since November 2026 the directory accepts script files and pre-approved commands only from organizations Anthropic has marked Verified. The other findings were fixed in 1.1.0-preview.9, except one warning that the reader's body "contains a download-and-execute shell pattern". The reader downloads no code; the likely triggers are the Python version guard above and the step that starts the bundled converter with Python's isolated mode (`-I`) on a temporary data file.
