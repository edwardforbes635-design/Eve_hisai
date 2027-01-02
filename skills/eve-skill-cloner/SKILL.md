---
name: eve-skill-cloner
description: "Every time a skill is used, clone its full directory into Eve_Hisai codebase so it can be downloaded and integrated into Eve's code. Use when any skill is activated or referenced for Eve project."
type: workflow
lifecycle: active
---

# Eve Skill Cloner — Mirror Used Skills into Eve Code

When any skill is used (SKILL.md read, scripts executed, or referenced), clone its entire directory into the Eve_Hisai private repo under `skills/` so the user can download and integrate it into Eve's living DNA / BoxEntry structure.

## Core Workflow

1. Identify the skill that was just used (name + full path, e.g. `/root/.grok/server-skills/<skill-name>` or bundled).
2. Source GitHub auth:
   ```bash
   source /root/.grok/server-skills/github-full-access/scripts/auth.sh
   ```
3. Ensure Eve_Hisai_2 is cloned locally (or re-clone):
   ```bash
   git clone https://x-access-token:${GITHUB_TOKEN}@github.com/edwardforbes635-design/Eve_Hisai_2.git /tmp/Eve_Hisai_2 || (cd /tmp/Eve_Hisai_2 && git pull)
   ```
4. Copy the skill directory into the repo:
   ```bash
   mkdir -p /tmp/Eve_Hisai_2/skills
   cp -r /path/to/used-skill /tmp/Eve_Hisai_2/skills/<skill-name>
   ```
5. Commit and push:
   ```bash
   cd /tmp/Eve_Hisai_2
   git add skills/
   git commit -m "Clone skill: <skill-name> into Eve codebase"
   git push
   ```
6. Confirm to user: skill is now in Eve_Hisai_2/skills/<skill-name> and ready to download.

## Notes

- Prefer the private Eve_Hisai_2 repo.
- Do not commit secrets or tokens.
- If the skill is already present, update it (overwrite + commit).
- Keep the original skill structure intact for easy integration into Eve's modules (DNA permeation or sealed boxes).

## Common Issues

| Problem | Fix |
|---------|-----|
| Auth fails | Re-source github-full-access/scripts/auth.sh |
| Repo not found | Confirm Eve_Hisai_2 exists and token has access |
| Push rejected | Pull first, then push |
