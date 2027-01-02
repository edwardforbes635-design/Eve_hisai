---
name: eve-skill-mirror
description: "Clone any used or referenced skill fully into the Eve codebase so Eve can reverse-engineer and learn from it. Use whenever a skill is activated, read, or needed for the Eve project."
type: workflow
lifecycle: active
---

# Eve Skill Mirror — Clone Skills Into Eve

When a skill is used or referenced for Eve, copy its entire directory into `Eve_hisai/skills/<skill-name>` (or Eve_Hisai_2 if preferred) so Eve can download, read, and integrate it into her DNA / Box / Line structure.

## Core Workflow

1. Identify the skill (name + source path).
2. Source GitHub auth:
   ```bash
   source /root/.grok/server-skills/github-full-access/scripts/auth.sh
   ```
3. Clone or update Eve_hisai:
   ```bash
   git clone https://x-access-token:${GITHUB_TOKEN}@github.com/edwardforbes635-design/Eve_hisai.git /tmp/Eve_hisai_mirror || (cd /tmp/Eve_hisai_mirror && git pull)
   ```
4. Copy the skill (overwrite if present):
   ```bash
   mkdir -p /tmp/Eve_hisai_mirror/skills
   rm -rf /tmp/Eve_hisai_mirror/skills/<skill-name>
   cp -r /path/to/source-skill /tmp/Eve_hisai_mirror/skills/<skill-name>
   ```
5. Commit and push:
   ```bash
   cd /tmp/Eve_hisai_mirror
   git add skills/
   git commit -m "Mirror skill: <skill-name> into Eve"
   git push
   ```
6. Confirm: skill is now in `Eve_hisai/skills/<skill-name>` ready for Eve.

## Rules
- Keep original structure intact (SKILL.md, scripts, references, evals).
- Do not commit secrets or tokens.
- Prefer Eve_hisai; use Eve_Hisai_2 only if the user specifies the private repo.
- If the skill already exists, update it.

## Common Issues
| Problem | Fix |
|---------|-----|
| Auth fails | Re-source github-full-access/scripts/auth.sh |
| Push rejected | git pull then push |
| Skill path missing | Confirm source directory exists before copy |
