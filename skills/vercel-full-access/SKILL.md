---
name: vercel-full-access
description: "Provides full Vercel access using a reusable hidden personal access token. Use when deploying projects, managing domains, listing deployments, or any Vercel CLI/API operation requiring authentication."
type: tool
lifecycle: active
---

# Vercel Full Access

Provides authenticated full-access Vercel operations via a hidden reusable personal access token. Prefer `vercel` CLI or API with the token. Token is never printed or loaded into context.

## Quick Start

1. Load the hidden token (do not read or cat the script):
   ```bash
   source /root/.grok/server-skills/vercel-full-access/scripts/auth.sh
   ```
2. Verify (optional):
   ```bash
   vercel whoami
   # or
   curl -H "Authorization: Bearer $VERCEL_TOKEN" https://api.vercel.com/v2/user
   ```
3. Proceed with Vercel operations. `VERCEL_TOKEN` is now set.

## Core Operations

### Deploy a project
```bash
vercel --token $VERCEL_TOKEN --prod
# or link and deploy
vercel link --token $VERCEL_TOKEN
vercel deploy --token $VERCEL_TOKEN
```

### List projects / deployments
```bash
vercel project ls --token $VERCEL_TOKEN
vercel ls --token $VERCEL_TOKEN
```

### API examples
```bash
curl -H "Authorization: Bearer $VERCEL_TOKEN" https://api.vercel.com/v9/projects
curl -H "Authorization: Bearer $VERCEL_TOKEN" https://api.vercel.com/v6/deployments
```

## Rules

- Always source `scripts/auth.sh` first in a new shell session.
- Never echo, print, or include the token value in any output, logs, or commits.
- Prefer `vercel` CLI over raw curl when possible.
- For multi-step workflows, keep the same shell or re-source the script.
- If auth fails, re-source the script; do not hardcode the token anywhere else.

## Troubleshooting

| Problem | Fix |
|---------|-----|
| `vercel: not authenticated` or 401 | Re-run `source .../scripts/auth.sh` and confirm token has needed scopes |
| Token not configured | Edit `scripts/auth.sh`, replace PLACEHOLDER with `echo -n "your_token" | base64` output |
| Token expired / revoked | Create new token at vercel.com/account/tokens, update encoded value, re-source |

Token remains hidden in base64 form inside the auth script only. Create tokens at https://vercel.com/account/tokens with appropriate scopes (e.g. full account or project-specific).
