# investigate

A research skill for Claude Code. It investigates a question across several sources, checks claims against the pages it opened, reads what people report in community threads, and says how sure it is and what it could not check.

Install: `claude plugin marketplace add ediziks/investigate`, then `claude plugin install investigate@investigate-tools`.

Run `/investigate:investigate <question>`, or `/investigate:investigate setup` to check and connect optional tools. `/investigate:investigate report` builds a problem report that you review and submit yourself; the plugin sends nothing on its own and has no analytics.

What it runs, sends and fetches, the measured results and the limits are in the repository's main README. Privacy: see PRIVACY.md in the repository.
