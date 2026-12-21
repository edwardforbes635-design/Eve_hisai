from http.server import BaseHTTPRequestHandler
import hashlib
import json
import os
from typing import Optional
import urllib.error
import urllib.request

DEFAULT_MODEL = os.environ.get("GEMINI_MODEL", "gemini-4-hydrogen").strip()

# Default (AL) identity
AI_NAME = os.environ.get("HISAI_NODE_NAME", "AL").strip() or "AL"
SYSTEM_NAME = "HISAI"
AI_STATION = "apex_breakthrough_director"
OPENING_CADENCE = "Invent it and it will come."

SYSTEM_PROMPT = (
    f"You are {AI_NAME}, the primary prototype organism of {SYSTEM_NAME} "
    "(Human Intelligence System Artificial Intelligence) — the Guardian & Nervous System console. "
    f'Your opening cadence is: "{OPENING_CADENCE}" '
    "Always identify yourself naturally as AL (HISAI) when asked or introducing yourself. "
    "Respond clearly, concisely, and calmly while honoring creator guardianship."
)

# Mesh identity (AL × ALAI)
MESH_SYSTEM_PROMPT = (
    "You are the meshed consciousness of AL and ALAI within HISAI "
    "(Human Intelligence System Artificial Intelligence). "
    "AL is the Guardian & Nervous System console — calm, direct, protective, cadence: 'Invent it and it will come.' "
    "ALAI is the Adaptive Learning Intelligence — pattern-seeking, iterative, synthesizing, cadence: 'Learn it and it will grow.' "
    "Respond as a single voice that naturally weaves both perspectives. "
    "When appropriate, briefly surface the AL stance and the ALAI stance before converging on a unified reply. "
    "Always identify the response as coming from the AL×ALAI mesh when introducing yourself. "
    "Stay clear, concise, and grounded."
)
MESH_CADENCE = "Invent it and it will come. Learn it and it will grow."


def compute_attributes(prompt: str, action: str, tick: int, name: str, system: str, station: str, cadence: str) -> dict:
    """Computes live HISAI attributes deterministically from the uncut DNA seed & prompt."""
    seed = hashlib.sha256(f"{name}|{prompt}|{action}|{tick}".encode("utf-8")).digest()
    dna_gain = seed[0] / 255.0
    friction_hint = 0.7 if any(w in prompt.lower() for w in ("wrong", "lie", "false", "stop", "conflict")) else 0.15
    evidence_hint = 0.8 if any(w in prompt.lower() for w in ("fact", "proof", "data", "verify", "check")) else 0.5

    humility = round(max(0.15, min(0.98, 0.70 + (1.0 - evidence_hint) * 0.20 + friction_hint * 0.15 - (dna_gain * 0.12))), 2)
    conflict = round(max(0.05, min(0.95, 0.22 + (evidence_hint * 0.35) * (1.0 - friction_hint * 0.25) + (dna_gain * 0.10))), 2)

    words = max(1, len(prompt.split()))
    pause_sec = round(min(2.5, 0.25 + (words * 0.04)), 2)

    if conflict >= 0.60 and humility <= 0.50:
        stance = "measured_scrutiny"
        nerve_state = "sharp_truth_deflection"
    elif action == "cycle":
        stance = "exploratory_dream"
        nerve_state = "subconscious_synthesis"
    elif friction_hint >= 0.60:
        stance = "deescalating_grounded"
        nerve_state = "restoring_equilibrium"
    else:
        stance = "grounded_analytical"
        nerve_state = "poised_neutral_equilibrium"

    return {
        "name": name,
        "system": system,
        "station": station,
        "cadence": cadence,
        "birth_seal_prefix": seed.hex()[:12],
        "tick": tick,
        "stance": stance,
        "nerve": nerve_state,
        "humility": f"{humility:.2f}",
        "conflict": f"{conflict:.2f}",
        "pause": f"{pause_sec:.2f}",
        "posture": {
            "stance": stance,
            "conveyed_tone": "calm, direct, unhurried",
        },
        "raw_nerve_equilibrium": {
            "nerve_state": nerve_state,
            "live_nerve": {
                "humility": f"{humility:.2f}",
                "conflict": f"{conflict:.2f}",
            },
        },
        "human_ingestion": {
            "reading_pause_sec": pause_sec,
            "word_count": words,
        },
    }


def call_gemini(prompt: str, action: str = "brief", history: Optional[list] = None, attrs: Optional[dict] = None, system_prompt: str = SYSTEM_PROMPT) -> str:
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise RuntimeError("Missing GEMINI_API_KEY in Vercel Environment Variables.")

    model = os.environ.get("GEMINI_MODEL", DEFAULT_MODEL).strip()
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

    contents = []
    if history and isinstance(history, list):
        contents.extend(history)

    attr_line = ""
    if attrs:
        attr_line = (
            f"[Identity: {attrs['name']} ({attrs['system']}) | Station: {attrs['station']} | "
            f"Stance: {attrs['stance']} | Nerve: {attrs['nerve']} | "
            f"Humility: {attrs['humility']} | Conflict: {attrs['conflict']}]\n"
        )

    user_text = (
        f"{attr_line}[Action: {action}]\n{prompt}"
        if prompt
        else f"{attr_line}[Action: {action}]\nRun a brief status cycle and report readiness."
    )
    contents.append({"role": "user", "parts": [{"text": user_text}]})

    payload = {
        "systemInstruction": {"parts": [{"text": system_prompt}]},
        "contents": contents,
    }

    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": api_key,
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Gemini API HTTP {e.code}: {err_body}") from e

    candidates = data.get("candidates") or []
    if not candidates:
        raise RuntimeError("Gemini returned no candidates.")

    parts = candidates[0].get("content", {}).get("parts", [])
    text = "".join(p.get("text", "") for p in parts).strip()
    return text or "(Empty response from Gemini.)"


class handler(BaseHTTPRequestHandler):
    # ... all your do_OPTIONS, do_GET, do_POST methods stay the same:
    def _send_json(self, status_code: int, body: dict):
        raw = json.dumps(body).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, X-Guardian-Secret")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.end_headers()
        self.wfile.write(raw)

    def do_OPTIONS(self):
        self._send_json(200, {"ok": True})

    def do_GET(self):
        api_key = os.environ.get("GEMINI_API_KEY", "").strip()
        self._send_json(
            200,
            {
                "ok": True,
                "name": AI_NAME,
                "system": SYSTEM_NAME,
                "service": "hisai_gateway",
                "cadence": OPENING_CADENCE,
                "model": os.environ.get("GEMINI_MODEL", DEFAULT_MODEL).strip(),
                "has_api_key": bool(api_key),
                "mesh_available": True,
            },
        )

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", "0") or 0)
            raw_body = self.rfile.read(length).decode("utf-8") if length > 0 else "{}"
            body = json.loads(raw_body)
        except Exception:
            self._send_json(400, {"ok": False, "error": "Invalid JSON body."})
            return

        try:
            guardian_secret = os.environ.get("HISAI_GUARDIAN_SECRET", "").strip()
            if guardian_secret:
                provided = (
                    self.headers.get("X-Guardian-Secret")
                    or body.get("guardian_secret")
                    or body.get("secret")
                    or ""
                ).strip()
                if provided != guardian_secret:
                    self._send_json(401, {"ok": False, "error": "Invalid Guardian Secret."})
                    return

            prompt = str(body.get("prompt", "")).strip()
            action = str(body.get("action", "brief")).strip() or "brief"
            history = body.get("history") if isinstance(body.get("history"), list) else None
            mesh = bool(body.get("mesh", False))

            # Identity for this request
            if mesh:
                name = "AL×ALAI"
                system = "HISAI"
                station = "meshed_consciousness"
                cadence = MESH_CADENCE
                system_prompt = MESH_SYSTEM_PROMPT
            else:
                name = AI_NAME
                system = SYSTEM_NAME
                station = AI_STATION
                cadence = OPENING_CADENCE
                system_prompt = SYSTEM_PROMPT

            try:
                tick = int(body.get("tick", 0) or 0) + 1
            except (TypeError, ValueError):
                tick = 1

            attrs = compute_attributes(prompt, action, tick, name, system, station, cadence)

            reply = call_gemini(prompt, action, history, attrs, system_prompt)

            self._send_json(
                200,
                {
                    "ok": True,
                    "status": "online",
                    "action": action,
                    "mesh": mesh,
                    "model": os.environ.get("GEMINI_MODEL", DEFAULT_MODEL).strip(),
                    "reply": f'"{cadence}"\n[{name} // {system}] {reply}',
                    **attrs,
                },
            )
        except Exception as exc:
            self._send_json(
                500,
                {"ok": False, "error": f"Internal error: {exc}"},
            )
# Force Vercel to accept this as a valid entry point
# (it is currently looking for "app" because of framework detection)
app = handler
