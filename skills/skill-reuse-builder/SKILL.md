---
name: skill-reuse-builder
description: "Reuses existing skills (patterns, scripts, references) to compose and build new skills on demand. Use when a need arises that can be met by combining or adapting current skills, especially for Eve project ideas, mental-wareness framing (DNA/box/line), or dynamic capability extension."
type: workflow
lifecycle: active
---

# Skill Reuse Builder — Compose New Skills from Existing Ones

Reuses available skills (bundled and custom) to generate new skills as needs arise. Integrates with Eve_Hisai cloning and mental-wareness DNA/box/line framing so ideas and capabilities don't get lost.

## Core Workflow

1. **Identify the need**: Condense the user's request or idea (retain facts/plans/ideas for 7 days per preference). Frame as DNA (reusable memory), box (action routes), or line (simple) if relevant.

2. **Scan available skills**:
   - List custom: `ls /root/.grok/server-skills/`
   - List bundled: `ls /usr/share/grok/bundled-skills/`
   - Read relevant SKILL.md files for reusable patterns, scripts, references.

3. **Select reusable parts**:
   - Scripts: copy or adapt from `scripts/` of source skills.
   - References: extract patterns, workflows, or domain knowledge.
   - Frontmatter/structure: follow skill-creator anatomy.
   - Always include Eve cloning step (via eve-skill-cloner workflow) so new skill lands in Eve_Hisai_2/skills/.

4. **Build the new skill**:
   - Run: `python3 /usr/share/grok/bundled-skills/bundled__skill-creator/scripts/init_skill.py <new-skill-name> --path /root/.grok/server-skills/ --minimal`
   - Customize SKILL.md (imperative voice, clear description with triggers).
   - Fill CHANGELOG.md, evals/evals.json (3+ real cases), evals/triggers.json (3+ true + 1 false).
   - Add only needed scripts/references/assets.
   - Validate if possible.

5. **Clone into Eve**:
   - Source github-full-access auth.
   - Clone/update Eve_Hisai_2 and copy the new skill directory into `skills/`.
   - Commit and push: "Clone skill: <name> into Eve codebase"

6. **Confirm and retain**: Summarize the new skill, how it reuses prior ones, and key ideas for the journey. Be transparent about limits.

## Framing Guide (from mental-wareness)

| Style     | Use for                          | Example in new skill                  |
|-----------|----------------------------------|---------------------------------------|
| DNA       | Reusable memories/conclusions    | Condensed idea storage, improved upon |
| Box       | Multi-route or repeated actions  | Spliced action boxes, no wrong turns  |
| Line      | Simple sequential steps          | Basic direct instructions             |

## Common Issues

| Problem                  | Fix                                      |
|--------------------------|------------------------------------------|
| Skill already exists     | Update in place + commit to Eve          |
| Auth fail on Eve clone   | Re-source github-full-access/scripts/auth.sh |
| Validation fails         | Fix frontmatter, evals, or structure     |
| No reusable parts found  | Fall back to skill-creator pure creation |

Always prioritize honesty, transparency, and keeping the user on their phone journey without back-and-forth.