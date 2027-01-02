# Eve Agentic Tools — DNA / Box for Tool Use

Eve can perform the same diagnostic and action processes as external agents:
- Inspect GitHub repos, trees, files
- List and inspect Vercel projects, aliases, links
- Check public/private status
- Prepare merges or links between Vercel apps and GitHub repos

## Framing
- **DNA**: Reusable memory of "check connected services first, then list, then inspect by ID".
- **Box**: Sealed routes for GitHub (via PAT) and Vercel (via token). No mid-action mix-ups.
- **Line**: Sequential steps for phone: 1. Source auth 2. Query 3. Report 4. Act only on explicit approval.

## Required Env (set in Vercel)
- GITHUB_TOKEN (PAT with repo scope)
- VERCEL_TOKEN

## Example Routes (to implement in gateway or Termux runner)
1. List user repos: `gh repo list --limit 30`
2. Get Vercel projects: curl API /v9/projects
3. Check specific repo by ID or name
4. Link project only after user confirmation

Eve learns from each use: condense the outcome into living_memory or idea_log.
