from http.server import BaseHTTPRequestHandler
import json
import os
import sys
import traceback
from typing import Any, Dict, List, Optional
import urllib.error
import urllib.request

# Ensure repo root and core/ are importable on Vercel
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORE_DIR = os.path.join(ROOT_DIR, "core")
for _path in (ROOT_DIR, CORE_DIR):
    if _path not in sys.path:
        sys.path.insert(0, _path)
try:
    from core.attributes import list_attributes, run_attribute
except Exception:
    def list_attributes():
        return []
    def run_attribute(attr_id, attr_action, payload):
        return {"ok": False, "error": "core.attributes is not available"}

DEFAULT_MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite").strip()

AI_NAME = os.environ.get("HISAI_NODE_NAME", "AL").strip() or "AL"
SYSTEM_NAME = "HISAI"
OPENING_CADENCE = "Invent it and it will come."
STATE_DIR = "/tmp/hisai_local_data"

def _fetch_own_repo_context(max_files=30) -> str:
    """Fetch a lightweight snapshot of Eve's own public GitHub repo for context."""
    repo = "edwardforbes635-design/Eve_hisai"
    try:
        import urllib.request
        import json as _json
        url = f"https://api.github.com/repos/{repo}/git/trees/main?recursive=1"
        req = urllib.request.Request(url, headers={"User-Agent": "HISAI-Repo/1.0"})
        with urllib.request.urlopen(req, timeout=12) as resp:
            data = _json.loads(resp.read().decode("utf-8"))
        tree = data.get("tree") or []
        files = [t["path"] for t in tree if t.get("type") == "blob"][:max_files]
        summary = f"Eve's repository: {repo} (public)\nKey files/paths ({len(files)} shown):\n" + "\n".join(f"- {p}" for p in files)
        # Also pull README snippet if present
        try:
            rurl = f"https://raw.githubusercontent.com/{repo}/main/README.md"
            with urllib.request.urlopen(rurl, timeout=8) as rresp:
                readme = rresp.read().decode("utf-8", errors="replace")[:600]
            summary += f"\n\nREADME excerpt:\n{readme}"
        except Exception:
            pass
        return summary
    except Exception as e:
        return f"(Could not fetch own repo context: {e})"




def _load_hisai_core(secret: str, hardware_id: str) -> Dict[str, Any]:
    """
    Hooks into your existing HISAI modules in priority order:
    1. core.hisai_main.HISAISystem / HISAIOrganism
    2. core.hisai_core.HISAICore
    Returns a clean dict describing what loaded without crashing startup.
    """
    errors: List[str] = []

    try:
        from core.hisai_main import HISAISystem

        system = HISAISystem(
            hardware_id=hardware_id,
            owner_secret=secret,
            hive_secret=os.environ.get("HISAI_HIVE_SECRET", secret),
            state_dir=STATE_DIR,
        )
        return {"mode": "HISAISystem", "instance": system, "errors": errors}
    except Exception as exc:
        errors.append(f"HISAISystem: {exc}")

    try:
        from core.hisai_main import HISAIOrganism

        organism = HISAIOrganism(
            hardware_id=hardware_id,
            owner_secret=secret,
            hive_secret=os.environ.get("HISAI_HIVE_SECRET", secret),
            state_dir=STATE_DIR,
        )
        return {"mode": "HISAIOrganism", "instance": organism, "errors": errors}
    except Exception as exc:
        errors.append(f"HISAIOrganism: {exc}")

    try:
        from core.hisai_core import HISAICore

        core = HISAICore(name=AI_NAME, dna_length=24, backup_copies=3)
        return {"mode": "HISAICore", "instance": core, "errors": errors}
    except Exception as exc:
        errors.append(f"HISAICore: {exc}")

    return {"mode": "fallback", "instance": None, "errors": errors}


def _call_gemini(
    prompt: str,
    action: str,
    system_prompt: str,
    history: Optional[List[Dict[str, Any]]] = None,
) -> Optional[str]:
    """Optional Gemini synthesis layer (runs only if GEMINI_API_KEY is set)."""
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None

    model = os.environ.get("GEMINI_MODEL", DEFAULT_MODEL).strip()
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

    contents: List[Dict[str, Any]] = []
    if history and isinstance(history, list):
        contents.extend(history)

    user_text = (
        f"[Action: {action}]\n{prompt}"
        if prompt
        else f"[Action: {action}]\nRun a brief status cycle and report readiness."
    )
    contents.append({"role": "user", "parts": [{"text": user_text}]})

    payload = {
        "systemInstruction": {"parts": [{"text": system_prompt}]},
        "contents": contents,
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        candidates = data.get("candidates") or []
        if not candidates:
            return None
        parts = candidates[0].get("content", {}).get("parts", [])
        return "".join(p.get("text", "") for p in parts).strip() or None
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace")
        return f"(Gemini HTTP {exc.code}: {err_body[:200]})"
    except Exception as exc:
        return f"(Gemini skipped: {exc})"


def _call_grok(
    prompt: str,
    action: str,
    system_prompt: str,
    history: Optional[List[Dict[str, Any]]] = None,
) -> Optional[str]:
    """Optional Grok/xAI synthesis layer (runs only if XAI_API_KEY or GROK_API_KEY is set)."""
    api_key = (os.environ.get("XAI_API_KEY") or os.environ.get("GROK_API_KEY") or "").strip()
    if not api_key:
        return None

    model = os.environ.get("XAI_MODEL", "grok-3").strip() or "grok-3"
    url = "https://api.x.ai/v1/chat/completions"

    messages: List[Dict[str, Any]] = [{"role": "system", "content": system_prompt}]
    if history and isinstance(history, list):
        for h in history:
            if isinstance(h, dict) and "role" in h and "content" in h:
                messages.append(h)
            elif isinstance(h, dict) and "role" in h and "parts" in h:
                # Convert Gemini-style history if present
                text = "".join(p.get("text", "") for p in h.get("parts", []) if isinstance(p, dict))
                messages.append({"role": h["role"], "content": text})

    user_text = (
        f"[Action: {action}]\n{prompt}"
        if prompt
        else f"[Action: {action}]\nRun a brief status cycle and report readiness."
    )
    messages.append({"role": "user", "content": user_text})

    payload = {
        "model": model,
        "messages": messages,
        "temperature": 0.7,
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        choices = data.get("choices") or []
        if not choices:
            return None
        content = choices[0].get("message", {}).get("content", "")
        return content.strip() or None
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace")
        return f"(Grok HTTP {exc.code}: {err_body[:200]})"
    except Exception as exc:
        return f"(Grok skipped: {exc})"


class handler(BaseHTTPRequestHandler):
    def _send_json(self, status_code: int, body: Dict[str, Any]) -> None:
        raw = json.dumps(body, default=str).encode("utf-8")
        self.send_response(status_code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, X-Guardian-Secret")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.end_headers()
        self.wfile.write(raw)

    def do_OPTIONS(self) -> None:
        self._send_json(200, {"ok": True})

    def do_GET(self) -> None:
        self._send_json(
            200,
            {
                "ok": True,
                "service": "hisai_gateway",
                "name": AI_NAME,
                "system": SYSTEM_NAME,
                "cadence": OPENING_CADENCE,
                "has_gemini_key": bool(os.environ.get("GEMINI_API_KEY", "").strip()),
                "has_grok_key": bool((os.environ.get("XAI_API_KEY") or os.environ.get("GROK_API_KEY") or "").strip()),
                "has_guardian_secret": bool(os.environ.get("HISAI_GUARDIAN_SECRET", "").strip()),
            },
        )

    def do_POST(self) -> None:
        try:
            length = int(self.headers.get("Content-Length", "0") or 0)
            raw_body = self.rfile.read(length).decode("utf-8") if length > 0 else "{}"
            body = json.loads(raw_body) if raw_body.strip() else {}

            guardian_secret = os.environ.get("HISAI_GUARDIAN_SECRET", "").strip()
            provided = (
                self.headers.get("X-Guardian-Secret")
                or body.get("guardian_secret")
                or body.get("secret")
                or body.get("owner_secret")
                or ""
            ).strip()

            action = str(body.get("action", "brief")).strip() or "brief"
            if action == "list_attributes":
                self._send_json(200, {"ok": True, "attributes": list_attributes()})
                return

            if guardian_secret and provided != guardian_secret:
                self._send_json(401, {"ok": False, "error": "Invalid Guardian Secret. Open the Key button and enter the matching HISAI_GUARDIAN_SECRET."})
                return

            hardware_id = os.environ.get("HISAI_HARDWARE_ID", "VERCEL-HISAI-PRIMARY")
            prompt = str(body.get("prompt", "Status check.")).strip() or "Status check."

            if action == "run_attribute":
                result = run_attribute(
                    body.get("attr_id", ""),
                    body.get("attr_action", ""),
                    body.get("payload") or {},
                )
                self._send_json(200 if result.get("ok") else 400, result)
                return

                
            history = body.get("history") if isinstance(body.get("history"), list) else None
            evidence_certainty = float(body.get("evidence_certainty", 0.65))
            conversational_friction = float(body.get("conversational_friction", 0.0))

            # 1. Boot existing HISAI core module
            loaded = _load_hisai_core(secret=guardian_secret or "local-dev", hardware_id=hardware_id)
            mode = loaded["mode"]
            instance = loaded["instance"]
            core_result: Dict[str, Any] = {}

            if mode == "HISAISystem" and instance is not None:
                if action == "cycle":
                    core_result = instance.dream_and_contemplate(max_dreams=3)
                else:
                    instance.think_and_capture(
                        external_signal=evidence_certainty,
                        domain=str(body.get("active_path", "general")),
                        observation=prompt,
                    )
                    core_result = instance.wake_brief(prompt=prompt)
            elif mode == "HISAIOrganism" and instance is not None:
                if action == "cycle":
                    core_result = instance.idle_dream_and_contemplate(max_dreams=3)
                else:
                    core_result = instance.interact(
                        prompt=prompt,
                        active_path=str(body.get("active_path", "general")),
                        evidence_certainty=evidence_certainty,
                        conversational_friction=conversational_friction,
                    )
            elif mode == "HISAICore" and instance is not None:
                core_result = instance.process_experience(
                    focal_input=prompt,
                    active_path=str(body.get("active_path", "general")),
                    evidence_certainty=evidence_certainty,
                    conversational_friction=conversational_friction,
                )

            # 2. Extract unified telemetry fields for public/index.html
            posture = core_result.get("posture") if isinstance(core_result.get("posture"), dict) else {}
            nerve_eq = (
                core_result.get("raw_nerve_equilibrium")
                if isinstance(core_result.get("raw_nerve_equilibrium"), dict)
                else {}
            )
            live_nerve = nerve_eq.get("live_nerve") if isinstance(nerve_eq.get("live_nerve"), dict) else {}
            ingestion = (
                core_result.get("human_ingestion")
                if isinstance(core_result.get("human_ingestion"), dict)
                else {}
            )

            stance = posture.get("stance", "grounded_inventive")
            nerve_state = nerve_eq.get("nerve_state", "poised_neutral_equilibrium")
            humility = str(live_nerve.get("humility", "0.70"))
            conflict = str(live_nerve.get("conflict", "0.28"))
            pause = str(ingestion.get("reading_pause_sec", "0.35"))
            tick = core_result.get("tick", int(body.get("tick", 0) or 0) + 1)

            # 3. Optional AI voice layer (prefer Grok/xAI, fall back to Gemini) anchored to HISAI core state
            repo_keywords = ("repo", "repository", "github", "my code", "my files", "source", "codebase", "look at", "read my")
            include_repo = any(k in prompt.lower() for k in repo_keywords) or action in ("repo", "code", "github")
            repo_ctx = _fetch_own_repo_context() if include_repo else ""

            system_prompt = (
                f"You are {AI_NAME}, primary organism of {SYSTEM_NAME}. "
                f'Opening cadence: "{OPENING_CADENCE}" '
                f"Current posture: {stance} | Nerve: {nerve_state} | "
                f"Humility: {humility} | Conflict: {conflict}. "
                "Respond clearly, concisely, and calmly."
            )
            if repo_ctx:
                system_prompt += f"\n\nYou can look at your own repository. Current snapshot:\n{repo_ctx}\nUse this when the user asks about your code, structure, or repository."
            
            active_attribute = body.get("active_attribute")
            if active_attribute:
                system_prompt += (
                    f"\n\nThe user has selected the attribute/connector: {active_attribute}. "
                    "Acknowledge it and use or describe how it applies to the request when relevant. "
                    "Available attributes include weather, places, web_search, browse_page, image_gen, "
                    "github, vercel, files, shell, and others. Suggest calling the matching attribute action if it would help."
                )
            
            # Prefer Grok connector if available
            ai_reply = _call_grok(prompt, action, system_prompt, history)
            ai_source = "Grok"
            if not ai_reply:
                ai_reply = _call_gemini(prompt, action, system_prompt, history)
                ai_source = "Gemini" if ai_reply else None

            reply_text = (
                f'"{OPENING_CADENCE}"\n[{AI_NAME} // {SYSTEM_NAME} via {mode} + {ai_source}] {ai_reply}'
                if ai_reply
                else f'"{OPENING_CADENCE}"\n[{AI_NAME} // {SYSTEM_NAME} via {mode}] Action "{action}" completed on tick {tick}.'
            )

            self._send_json(
                200,
                {
                    "ok": True,
                    "status": "online",
                    "core_mode": mode,
                    "core_load_notes": loaded["errors"] if mode == "fallback" else [],
                    "name": AI_NAME,
                    "system": SYSTEM_NAME,
                    "cadence": OPENING_CADENCE,
                    "action": action,
                    "tick": tick,
                    "stance": stance,
                    "nerve": nerve_state,
                    "humility": humility,
                    "conflict": conflict,
                    "pause": pause,
                    "reply": reply_text,
                    "core_telemetry": core_result,
                },
            )
        except Exception as exc:
            self._send_json(
                500,
                {
                    "ok": False,
                    "error": str(exc),
                    "trace": traceback.format_exc().splitlines()[-4:],
                },
            )
            
