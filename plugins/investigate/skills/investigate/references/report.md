# Report mode (`/investigate:investigate report`)

1. Run `python3 ${CLAUDE_SKILL_DIR}/scripts/report.py`. Add `--with-sites` only when the user asks to include site names.
2. Show its whole output to the user unchanged. Add nothing to it and send nothing.
3. Tell the user that the link opens a public GitHub issue that they submit themselves, and that the report is also saved as `investigate-report.md`.

Never add the question or the answer to the report unless the user asks.
