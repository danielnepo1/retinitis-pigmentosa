# Agents for this repository

These are Claude Code subagents. They review and complement the Scientist in `retina_matrix/scientist`. None of them produces evidence, and none commits, pushes, sends or registers anything.

| Agent | Looks at | Use it | Tools |
|---|---|---|---|
| `custody-auditor` | Bytes and hashes | Before a merge, after a code change | Read, search, shell |
| `claims-checker` | Numbers in prose | After editing a README, report or dashboard text | Read, search, shell |
| `evidence-grade-reviewer` | Wording | Before sharing any description of a result | Read, search |
| `prereg-referee` | A study plan | Before `scientist preregister` | Read, search, web |
| `literature-sentinel` | The world outside | Before citing the library as current, and on a schedule | Read, search, web |
| `access-steward` | Blocked data | To see what is still blocked and to draft a request | Read, search, web |
| `plain-language-guide` | Any file | To have it explained in plain Brazilian Portuguese | Read, search |

All seven preload the skill `retina-ground-rules`: evidence grades, frozen records, privacy limits and verification commands.

## Use

Ask in ordinary words, or name the agent.

```
Use the custody-auditor on this branch against main.
Use the prereg-referee on /tmp/plan.json.
Use the plain-language-guide to explain reports/scientist/glia-cruzada/report.md.
/retina-review
```

`/retina-review` runs the three internal reviewers on the current branch and merges their reports.

## The claims checker

`python3 .claude/tools/retina_claims.py` recomputes the counts registered in `.claude/tools/claims.json` from the tables. It uses the standard library only, writes nothing and exits with status 1 on a mismatch. `--peek <table>` describes a table. `--root <directory>` checks another checkout. Add an entry to the registry whenever a document states a new count.

## Limits

- An agent with a shell can write files. `custody-auditor` and `claims-checker` are instructed not to, and the auditor compares `git status` before and after. That is a check, not a sandbox.
- The three agents that read the web treat page content as data. They have no tool that sends anything.
- `prereg-referee` and `literature-sentinel` list `mcp__claude_ai_PubMed__*`, the name of the claude.ai PubMed connector. If your PubMed server has another name in `/mcp`, change that entry. Without it they use web search.
- A reviewer's `PASS` covers what the reviewer read. Each report ends with what was not checked.
- Merging, registering a study, sending a request and updating a frozen table remain decisions of the owner.
