# Security

## Reporting a vulnerability

Please report security problems privately through GitHub: open the repository's **Security** tab and choose **Report a vulnerability**. Only the maintainer sees the report. Please don't open a public issue for a security problem.

Worth reporting, for example:
- a script or instruction that runs a command, sends data or contacts a service that the README's "What the plugin runs, sends and fetches" does not list;
- page content that can make the skill run commands, change settings or leave its work folder (prompt injection);
- anything that could expose a credential, a token or the user's personal data;
- a way past the rules the plugin promises to keep, such as reading through a login wall or a paywall.

What happens next: you get a reply within 7 days. A confirmed problem is fixed, or gets a plan with a date, within 30 days, and the fix is released as a new version with a changelog entry. Details are made public after a fix ships, or after 90 days at the latest, in agreement with you; you are credited unless you ask not to be.

Only the newest release is supported. Other problems go to the [issue form](https://github.com/ediziks/investigate/issues/new/choose).

## What security scanners report

Skill scanners are a good habit, and you may run one on this plugin. NVIDIA's SkillSpector (v2.13.4, static scan without its model pass, run on the plugin folder of this release) rates it **100 of 100, "DO_NOT_INSTALL"**, from five HIGH findings. They are listed here with the code they point at, so you can judge them yourself:

| Finding | Where | What the code does |
|---|---|---|
| AS1, agent config directory access | `skills/investigate/references/setup.md`, line 29 | Text, not code. If you find the permission prompts tiring, setup mode may offer allow rules for the plugin's own two scripts (`read_url.py`, which reads pages and saves copies in its own folder, and `hn.py`, which reads Hacker News), shows them with the path `~/.claude/settings.json`, and adds them only after you say yes. It offers no rule for `curl`, `gh` or other general tools, because a rule allows every command that starts with its text. |
| AST5, `os.execv` | `scripts/read_url.py` line 81, `scripts/first_reply.py` line 70 | The Python version guard. On a Python older than 3.11 the script restarts itself, once, with a newer `python3.x` found on your PATH, passing the same arguments. An environment marker stops it from looping. No other command is run. |
| TT1, environment value flows into `subprocess.Popen` | `scripts/read_url.py`, line 260 | Starts the bundled page converter (`convert_worker.py`) as a child process with a time limit. The only environment it passes is `PATH`; nothing else from your environment reaches the child. |
| E2, environment variable harvesting | `scripts/read_url.py`, line 927 | Copies the environment to read one variable, `INVESTIGATE_PAGES_MIRROR` (an optional folder for saved pages). Nothing from the environment is printed or sent anywhere. |

The same scan lists 18 MEDIUM and 2 LOW findings. They point at: the same setup text as AS1 (an allow rule stays in your settings); the install commands the tool check prints for missing tools (some start with `sudo`; setup runs one only after your yes); `subprocess` calls that start the bundled converter, ask `ps` for its memory use and ask `claude --version` for the problem report; the tool check's test calls to the Exa search service; the reader's handling of saved pages and its time and memory limits; and wording in the skill's rules. The two LOW findings are in the converter: it limits its own memory, and it can load a converter function from a named file, which only the tests use. To repeat the scan: `skillspector scan plugins/investigate --no-llm`.

A scanner reads each file on its own and cannot know what the plugin is for, so research tools that fetch pages and run scripts get flagged often. One 2026 study found that scanners flag between 3.8% and 41.9% of skills, and that 0.52% still looked suspicious once each skill was checked against its own repository ([arXiv 2603.16572](https://arxiv.org/abs/2603.16572)). Read the flagged lines above; if anything there or elsewhere looks wrong to you, please report it as described at the top.
