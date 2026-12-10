#!/bin/sh
# Installs the investigate plugin for Claude Code from its public repository and turns on updates.
# It runs two `claude` commands and changes nothing else on this machine.
set -eu
command -v claude >/dev/null 2>&1 || { echo "Claude Code is not installed: https://code.claude.com/docs/en/setup" >&2; exit 1; }
claude plugin marketplace add ediziks/investigate
claude plugin install investigate@investigate-tools
echo "Done. Restart Claude Code, then run: /investigate:investigate setup"
