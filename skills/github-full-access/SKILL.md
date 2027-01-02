---
name: github-full-access
description: "Provides full GitHub access using a reusable hidden personal access token. Use when cloning private repos, creating PRs/issues, pushing code, searching code, managing Actions, or any GitHub API/CLI operation requiring authentication."
type: tool
lifecycle: active
---

# GitHub Full Access

Provides authenticated full-access GitHub operations via a hidden reusable PAT. Prefer `gh` CLI or git with the token. Token is never printed or loaded into context.

## Quick Start

1. Load the hidden token (do not read or cat the script):
   ```bash
   source /root/.grok/server-skills/github-full-access/scripts/auth.sh
   ```
2. Verify (optional):
   ```bash
   gh auth status
   ```
3. Proceed with GitHub operations. `GH_TOKEN` / `GITHUB_TOKEN` are now set.

## Core Operations

### Clone private repositories
```bash
git clone https://x-access-token:${GITHUB_TOKEN}@github.com/OWNER/REPO.git
# or
gh repo clone OWNER/REPO
```

### Create / push / pull
- Use standard git commands after clone (credential helper not required when using token URL).
- For existing remotes: `git remote set-url origin https://x-access-token:${GITHUB_TOKEN}@github.com/OWNER/REPO.git`

### Issues, PRs, Releases
```bash
gh issue list --repo OWNER/REPO
gh pr create --title "..." --body "..."
gh release create v1.0.0 --notes "..."
```

### Search and API
```bash
gh search code "query" --repo OWNER/REPO
gh api /user
gh api repos/OWNER/REPO/actions/runs
```

### Raw API with curl (if needed)
```bash
curl -H "Authorization: token $GITHUB_TOKEN" https://api.github.com/user
```

## Rules

- Always source `scripts/auth.sh` first in a new shell session.
- Never echo, print, or include the token value in any output, logs, or commits.
- Prefer `gh` CLI over raw curl when possible.
- For multi-step workflows, keep the same shell or re-source the script.
- If auth fails, re-source the script; do not hardcode the token anywhere else.

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `gh: not authenticated` | Re-run `source .../scripts/auth.sh` |
| Permission denied on private repo | Confirm token scopes include the needed access (repo, workflow, etc.) |
| Token expired / revoked | Update the encoded value in `scripts/auth.sh` (base64 of new PAT) and re-source |

Token remains hidden in base64 form inside the auth script only.
