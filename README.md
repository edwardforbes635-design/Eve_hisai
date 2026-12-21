# HISAI / HASAI-DNA

Unified single-fiber multi-backup `MolecularDNA` organism and Guardian Console.
http://localhost:3000
**Entry point:** three-way BoxEntry (api/__init__.py{core/hisai_box.py}).

| Way | Box | Purpose |
|-----|-----|---------|
| `wake` | wake_box | User prompt → perception, nerve, posture, memory, wake brief |
| `cycle` | cycle_box | Idle dream + light contemplation |
| `direct` | direct_box | Explicit subsystem calls (status, dna, save, vault, memory, hive, transmit) |

Gateway (`api/hisai_gateway.py`) only talks to the box. On Vercel, state uses `/tmp`.

## Quick start (local)

```bash
pip install -r requirements.txt
# or: pip install flask

# From the package root:
export FLASK_APP=api.hisai_gateway:app
flask run
# then open http://127.0.0.1:5000/  (serves public/index.html if configured, or open the HTML directly and point fetch at the API)
```

Guardian secret (default in gateway): `guardian_master_secret`

## Structure

- `core/` — MolecularDNA, HISAICore, Personal Mind, Continuity/Swarm, Organism runner, **BoxEntry**
- `api/hisai_gateway.py` — Flask app that routes wake / cycle / direct through the box
- `public/index.html` — Guardian & Nervous System Console
- `pyproject.toml` — Vercel entrypoint '__init__.py["app"]'

## Notes

- On Vercel the process is ephemeral; in-memory state resets on cold start. State writes go to `/tmp/hisai_local_data`. For durable continuity later move the vault to a persistent store.
- Cadence: “Invent it and it will come.”
