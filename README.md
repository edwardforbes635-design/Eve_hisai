# HISAI / HASAI-DNA

Unified single-fiber multi-backup `MolecularDNA` organism and 3-way `BoxEntry` (`core/hisai_box.py`).

| Way | Box | Purpose |
| :--- | :--- | :--- |
| `wake` | `wake_box` | User prompt → perception, nerve, response |
| `cycle` | `cycle_box` | Idle dream + light contemplation |
| `direct` | `direct_box` | Explicit subsystem calls (status, DNA, etc.) |

The gateway (`api/hisai_gateway.py`) only talks to the box.

## Configuration (Vercel Environment Variables)

Set these in your Vercel project settings (do not hardcode them in the repo):

- `HISAI_GUARDIAN_SECRET` — secret checked against the `X-Guardian-Secret` request header
- `HISAI_STATE_DIR` — `/tmp/hisai_local_data` (required for writable storage on Vercel)
- `XAI_API_KEY` or `GROK_API_KEY` — preferred, for Grok/xAI calls (`grok-3` by default)
- `GEMINI_API_KEY` — optional fallback, for Gemini calls (`gemini-2.5-flash`)

## Structure

- `core/` — `MolecularDNA`, `HISAICore`, Personal Mind, Continuity
- `api/hisai_gateway.py` — Standard-library `BaseHTTPRequestHandler` serverless gateway that routes `wake` / `cycle` / `direct`
- `public/index.html` — Guardian & Nervous System web console
- 
