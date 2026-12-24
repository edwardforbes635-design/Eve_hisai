#!/usr/bin/env python3
"""
termux_ai_runner.py — Zero-dependency AI code runner & auto-fixer for Termux.

Runs local scripts or commands through the Termux terminal, captures syntax
and runtime errors, sends them to an AI integration (Gemini REST API, any
OpenAI-compatible API, or a custom HTTP gateway), previews a unified diff,
saves a .bak backup, applies the fix, and re-runs until it passes.

Uses Python 3 standard library only (no pip installs required).

Quick setup in Termux:
    pkg install python -y
    export GEMINI_API_KEY="your-api-key"
    python3 termux_ai_runner.py broken_script.py

Optional custom gateway integration:
    export AI_PROVIDER="gateway"
    export AI_GATEWAY_URL="https://your-gateway.example.com/api/hisai_gateway"
    export AI_GATEWAY_SECRET="your-secret"   # sent as X-Guardian-Secret
"""

from __future__ import annotations

import argparse
import difflib
import json
import os
import py_compile
import re
import shutil
import subprocess
import sys
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# Environment & Termux helpers
# ---------------------------------------------------------------------------

def is_termux() -> bool:
    """Return True when running inside the Android Termux environment."""
    prefix = os.environ.get("PREFIX", "")
    return "com.termux" in prefix or bool(os.environ.get("TERMUX_VERSION"))


def detect_shell() -> str:
    """Pick the best available shell binary for Termux or standard POSIX."""
    prefix = os.environ.get("PREFIX", "")
    if prefix:
        for candidate in (f"{prefix}/bin/bash", f"{prefix}/bin/sh"):
            if os.path.isfile(candidate) and os.access(candidate, os.X_OK):
                return candidate
    for candidate in ("/bin/bash", "/bin/sh"):
        if os.path.isfile(candidate) and os.access(candidate, os.X_OK):
            return candidate
    return shutil.which("bash") or shutil.which("sh") or "/bin/sh"


def default_runner_for_file(file_path: Path) -> List[str]:
    """Choose the terminal command to execute a source file by extension."""
    ext = file_path.suffix.lower()
    if ext == ".py":
        return [sys.executable, str(file_path)]
    if ext in (".js", ".mjs", ".cjs"):
        node = shutil.which("node")
        if not node:
            raise FileNotFoundError("node not found. Install in Termux with: pkg install nodejs")
        return [node, str(file_path)]
    if ext == ".sh":
        return [detect_shell(), str(file_path)]
    if ext == ".php":
        php = shutil.which("php")
        if not php:
            raise FileNotFoundError("php not found. Install in Termux with: pkg install php")
        return [php, str(file_path)]
    raise ValueError(
        f"Unsupported extension '{ext}'. Pass an explicit command with --cmd."
    )


def dangerous_command_reason(command: str) -> Optional[str]:
    """Flag obviously destructive shell patterns before execution."""
    patterns = [
        (r"\brm\s+-[a-zA-Z]*r[a-zA-Z]*f?\b", "recursive delete (rm -r)"),
        (r"\bmkfs\b|\bdd\s+if=", "raw disk write"),
        (r"\bshutdown\b|\breboot\b", "system power command"),
        (r":\(\)\s*\{\s*:\|\:&\s*\};:", "fork bomb pattern"),
        (r"\bcurl\b[^|]*\|\s*(ba)?sh\b", "piped remote script execution"),
    ]
    for pattern, label in patterns:
        if re.search(pattern, command):
            return label
    return None


# ---------------------------------------------------------------------------
# Code execution & syntax pre-check
# ---------------------------------------------------------------------------

def run_command(
    cmd: List[str] | str,
    cwd: Path,
    timeout: int = 30,
    use_shell: bool = False,
) -> Dict[str, Any]:
    """Run a command in the terminal and capture returncode, stdout, stderr."""
    started = datetime.now(timezone.utc).isoformat()
    try:
        proc = subprocess.run(
            cmd,
            cwd=str(cwd),
            shell=use_shell,
            executable=detect_shell() if use_shell else None,
            capture_output=True,
            text=True,
            timeout=timeout,
            env=os.environ.copy(),
        )
        return {
            "started_at": started,
            "command": cmd if isinstance(cmd, str) else " ".join(cmd),
            "returncode": proc.returncode,
            "stdout": proc.stdout,
            "stderr": proc.stderr,
            "timed_out": False,
        }
    except subprocess.TimeoutExpired as exc:
        return {
            "started_at": started,
            "command": cmd if isinstance(cmd, str) else " ".join(cmd),
            "returncode": 124,
            "stdout": (exc.stdout or "") if isinstance(exc.stdout, str) else "",
            "stderr": f"Command timed out after {timeout}s.",
            "timed_out": True,
        }
    except OSError as exc:
        return {
            "started_at": started,
            "command": cmd if isinstance(cmd, str) else " ".join(cmd),
            "returncode": 127,
            "stdout": "",
            "stderr": f"Failed to execute command: {exc}",
            "timed_out": False,
        }


def python_syntax_check(file_path: Path) -> Optional[str]:
    """Run py_compile on a Python file; return error string or None if valid."""
    try:
        py_compile.compile(str(file_path), doraise=True)
        return None
    except py_compile.PyCompileError as exc:
        return str(exc)


# ---------------------------------------------------------------------------
# AI integration layer (zero external dependencies)
# ---------------------------------------------------------------------------

SYSTEM_PROMPT = (
    "You are an expert software debugger running inside a Termux Android terminal. "
    "Given a source file and the exact terminal error output, identify the root cause "
    "and return ONLY valid JSON with these exact keys:\n"
    '  "diagnosis": "short clear explanation of the bug",\n'
    '  "notes": "bullet-style summary of what you changed",\n'
    '  "fixed_code": "the complete corrected file contents (no markdown fences)"\n'
    "Preserve existing functionality, style, and comments where unrelated to the fix. "
    "Do not add unnecessary third-party dependencies."
)


def _http_post_json(
    url: str,
    payload: Dict[str, Any],
    headers: Optional[Dict[str, str]] = None,
    timeout: int = 60,
) -> Dict[str, Any]:
    body = json.dumps(payload).encode("utf-8")
    req_headers = {"Content-Type": "application/json"}
    if headers:
        req_headers.update(headers)
    req = urllib.request.Request(url, data=body, headers=req_headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
            return json.loads(raw)
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"AI HTTP {exc.code}: {err_body[:600]}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"AI network error: {exc.reason}") from exc


def _extract_json_object(text: str) -> Dict[str, Any]:
    """Parse JSON from an AI response, stripping optional markdown code fences."""
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)
    try:
        data = json.loads(cleaned)
        if isinstance(data, dict):
            return data
    except json.JSONDecodeError:
        pass
    match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
    if match:
        data = json.loads(match.group(0))
        if isinstance(data, dict):
            return data
    raise ValueError(f"Could not parse JSON from AI response:\n{text[:500]}")


def call_gemini(user_prompt: str, model: str, api_key: str, timeout: int = 60) -> Dict[str, Any]:
    """Call Google Gemini REST API directly via urllib."""
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{model}:generateContent?key={api_key}"
    )
    payload = {
        "system_instruction": {"parts": [{"text": SYSTEM_PROMPT}]},
        "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
        "generationConfig": {
            "temperature": 0.1,
            "responseMimeType": "application/json",
        },
    }
    data = _http_post_json(url, payload, timeout=timeout)
    candidates = data.get("candidates") or []
    if not candidates:
        raise RuntimeError(f"Gemini returned no candidates: {json.dumps(data)[:400]}")
    parts = (candidates[0].get("content") or {}).get("parts") or []
    text = "".join(p.get("text", "") for p in parts)
    return _extract_json_object(text)


def call_openai_compatible(
    user_prompt: str,
    base_url: str,
    model: str,
    api_key: str,
    timeout: int = 60,
) -> Dict[str, Any]:
    """Call any OpenAI-compatible /chat/completions endpoint."""
    url = base_url.rstrip("/") + "/chat/completions"
    payload = {
        "model": model,
        "temperature": 0.1,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
    }
    headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}
    data = _http_post_json(url, payload, headers=headers, timeout=timeout)
    choices = data.get("choices") or []
    if not choices:
        raise RuntimeError(f"API returned no choices: {json.dumps(data)[:400]}")
    text = (choices[0].get("message") or {}).get("content", "")
    return _extract_json_object(text)


def call_custom_gateway(
    user_prompt: str,
    gateway_url: str,
    secret: str = "",
    timeout: int = 60,
) -> Dict[str, Any]:
    """Call a custom HTTP AI gateway (e.g. a Vercel Python gateway)."""
    headers: Dict[str, str] = {}
    if secret:
        headers["X-Guardian-Secret"] = secret
    payload = {
        "message": f"{SYSTEM_PROMPT}\n\n{user_prompt}",
        "prompt": user_prompt,
        "system": SYSTEM_PROMPT,
    }
    data = _http_post_json(gateway_url, payload, headers=headers, timeout=timeout)
    # Accept either structured fields directly or a nested reply string
    if "fixed_code" in data:
        return data
    for key in ("reply", "response", "text", "output", "result"):
        val = data.get(key)
        if isinstance(val, str) and val.strip():
            return _extract_json_object(val)
    raise RuntimeError(f"Unrecognized gateway response: {json.dumps(data)[:500]}")


def request_ai_fix(
    provider: str,
    file_path: Path,
    source_code: str,
    run_result: Dict[str, Any],
    attempt: int,
    args: argparse.Namespace,
) -> Dict[str, Any]:
    """Build the diagnostic prompt and dispatch to the configured AI provider."""
    env_label = "Termux (Android)" if is_termux() else sys.platform
    user_prompt = (
        f"Environment: {env_label}\n"
        f"Python: {sys.version.split()[0]}\n"
        f"File: {file_path.name}\n"
        f"Attempt: {attempt}\n"
        f"Command: {run_result['command']}\n"
        f"Exit code: {run_result['returncode']}\n\n"
        f"--- STDOUT ---\n{run_result['stdout'][:4000]}\n\n"
        f"--- STDERR ---\n{run_result['stderr'][:4000]}\n\n"
        f"--- SOURCE CODE ({file_path.name}) ---\n{source_code}\n"
    )

    if provider == "gemini":
        api_key = args.api_key or os.environ.get("GEMINI_API_KEY", "")
        if not api_key:
            raise RuntimeError("GEMINI_API_KEY is not set. Export it or pass --api-key.")
        model = args.model or os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")
        return call_gemini(user_prompt, model=model, api_key=api_key, timeout=args.ai_timeout)

    if provider == "openai":
        api_key = args.api_key or os.environ.get("OPENAI_API_KEY", "") or os.environ.get("AI_API_KEY", "")
        base_url = args.base_url or os.environ.get("AI_BASE_URL", "https://api.openai.com/v1")
        model = args.model or os.environ.get("AI_MODEL", "gpt-4o-mini")
        return call_openai_compatible(
            user_prompt, base_url=base_url, model=model, api_key=api_key, timeout=args.ai_timeout
        )

    if provider == "gateway":
        gateway_url = args.gateway_url or os.environ.get("AI_GATEWAY_URL", "")
        if not gateway_url:
            raise RuntimeError("AI_GATEWAY_URL is not set. Export it or pass --gateway-url.")
        secret = (
            args.gateway_secret
            or os.environ.get("AI_GATEWAY_SECRET", "")
            or os.environ.get("HISAI_GUARDIAN_SECRET", "")
        )
        return call_custom_gateway(
            user_prompt, gateway_url=gateway_url, secret=secret, timeout=args.ai_timeout
        )

    raise ValueError(f"Unknown AI provider: {provider}")


# ---------------------------------------------------------------------------
# Diff, backup, and patching
# ---------------------------------------------------------------------------

def make_diff(original: str, updated: str, filename: str) -> str:
    """Return a readable unified diff between original and updated source."""
    return "".join(
        difflib.unified_diff(
            original.splitlines(keepends=True),
            updated.splitlines(keepends=True),
            fromfile=f"{filename} (before)",
            tofile=f"{filename} (after)",
            n=3,
        )
    )


def backup_file(file_path: Path) -> Path:
    """Create a .bak copy of the original file before modifying it."""
    bak_path = file_path.with_suffix(file_path.suffix + ".bak")
    shutil.copy2(file_path, bak_path)
    return bak_path


def prompt_yes_no(question: str, default: bool = True) -> bool:
    """Ask a y/n confirmation question in the terminal."""
    suffix = "[Y/n]" if default else "[y/N]"
    try:
        answer = input(f"{question} {suffix} ").strip().lower()
    except (EOFError, KeyboardInterrupt):
        return False
    if not answer:
        return default
    return answer in ("y", "yes")


# ---------------------------------------------------------------------------
# Main run -> check -> fix loop
# ---------------------------------------------------------------------------

def run_and_fix_loop(file_path: Path, args: argparse.Namespace) -> Tuple[bool, List[Dict[str, Any]]]:
    """Execute the file, diagnose failures with AI, patch, and retry."""
    history: List[Dict[str, Any]] = []
    cwd = Path(args.cwd).resolve() if args.cwd else file_path.parent.resolve()
    backup_created = False

    if args.cmd:
        reason = dangerous_command_reason(args.cmd)
        if reason and not args.yes:
            print(f"[!] Warning: command matched safety check ({reason}): {args.cmd}")
            if not prompt_yes_no("Run this command anyway?", default=False):
                print("[x] Cancelled.")
                return False, history

    for attempt in range(1, args.max_retries + 2):
        print(f"\n=== Attempt {attempt}: running {file_path.name} ===")

        # Fast syntax pre-check for Python files
        if file_path.suffix.lower() == ".py":
            syntax_err = python_syntax_check(file_path)
            if syntax_err:
                result: Dict[str, Any] = {
                    "started_at": datetime.now(timezone.utc).isoformat(),
                    "command": f"{sys.executable} -m py_compile {file_path}",
                    "returncode": 1,
                    "stdout": "",
                    "stderr": syntax_err,
                    "timed_out": False,
                }
            else:
                if args.cmd:
                    result = run_command(args.cmd, cwd=cwd, timeout=args.timeout, use_shell=True)
                else:
                    result = run_command(
                        default_runner_for_file(file_path), cwd=cwd, timeout=args.timeout
                    )
        else:
            if args.cmd:
                result = run_command(args.cmd, cwd=cwd, timeout=args.timeout, use_shell=True)
            else:
                result = run_command(
                    default_runner_for_file(file_path), cwd=cwd, timeout=args.timeout
                )

        if result["stdout"]:
            print("--- STDOUT ---")
            print(result["stdout"].rstrip())
        if result["stderr"]:
            print("--- STDERR ---")
            print(result["stderr"].rstrip())

        entry: Dict[str, Any] = {"attempt": attempt, "run": result}

        if result["returncode"] == 0:
            print(f"\n[OK] {file_path.name} passed on attempt {attempt}.")
            history.append(entry)
            return True, history

        if attempt > args.max_retries:
            print(f"\n[!] Reached max retries ({args.max_retries}). Stopping.")
            history.append(entry)
            return False, history

        if args.dry_run:
            print("\n[dry-run] Skipping AI fix call.")
            history.append(entry)
            return False, history

        print(f"\n[...] Asking AI ({args.provider}) to diagnose and fix {file_path.name}...")
        source_code = file_path.read_text(encoding="utf-8")
        try:
            fix = request_ai_fix(args.provider, file_path, source_code, result, attempt, args)
        except Exception as exc:
            print(f"[x] AI integration error: {exc}")
            entry["ai_error"] = str(exc)
            history.append(entry)
            return False, history

        diagnosis = str(fix.get("diagnosis", "")).strip()
        notes = str(fix.get("notes", "")).strip()
        fixed_code = fix.get("fixed_code")

        if not isinstance(fixed_code, str) or not fixed_code.strip():
            print("[x] AI response did not include valid 'fixed_code'.")
            entry["ai_raw"] = fix
            history.append(entry)
            return False, history

        # Ensure trailing newline matches common convention
        if not fixed_code.endswith("\n"):
            fixed_code += "\n"

        diff_text = make_diff(source_code, fixed_code, file_path.name)
        print("\n--- DIAGNOSIS ---")
        print(diagnosis or "(no diagnosis text)")
        if notes:
            print("\n--- CHANGES ---")
            print(notes)
        print("\n--- DIFF ---")
        print(diff_text if diff_text else "(no textual changes)")

        entry["diagnosis"] = diagnosis
        entry["notes"] = notes
        entry["changed"] = fixed_code != source_code

        if fixed_code == source_code:
            print("\n[!] AI returned identical code. Stopping to avoid an infinite loop.")
            history.append(entry)
            return False, history

        apply_it = args.auto_apply or prompt_yes_no("Apply this fix and re-run?", default=True)
        entry["applied"] = apply_it
        history.append(entry)

        if not apply_it:
            print("[x] Fix not applied. Stopping.")
            return False, history

        if not backup_created:
            bak_path = backup_file(file_path)
            backup_created = True
            print(f"[i] Backup saved to: {bak_path}")

        file_path.write_text(fixed_code, encoding="utf-8")
        print(f"[i] Updated {file_path.name}. Re-running...")

    return False, history


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Run code in Termux and use an AI integration to check & fix errors."
    )
    parser.add_argument("file", nargs="?", help="Path to the script file to run and check.")
    parser.add_argument(
        "--cmd",
        help="Optional shell command to run instead of the default runner for the file.",
    )
        parser.add_argument(
        "--cwd",
        help="Working directory for running the code (defaults to the file's directory).",
    )
    parser.add_argument(
        "--provider",
        choices=("gemini", "openai", "gateway"),
        default=os.environ.get("AI_PROVIDER", "gemini"),
        help="AI integration backend (default: gemini or $AI_PROVIDER).",
    )
    parser.add_argument("--model", help="Override AI model name.")
    parser.add_argument("--api-key", help="API key (prefer GEMINI_API_KEY / OPENAI_API_KEY env).")
    parser.add_argument("--base-url", help="Base URL for OpenAI-compatible provider.")
    parser.add_argument("--gateway-url", help="URL for custom HTTP gateway provider.")
    parser.add_argument("--gateway-secret", help="Secret header for custom gateway provider.")
    parser.add_argument(
        "--timeout", type=int, default=30, help="Terminal command timeout in seconds (default: 30)."
    )
    parser.add_argument(
        "--ai-timeout", type=int, default=60, help="AI HTTP request timeout in seconds (default: 60)."
    )
    parser.add_argument(
        "--max-retries", type=int, default=3, help="Maximum AI fix attempts (default: 3)."
    )
    parser.add_argument(
        "--auto-apply",
        action="store_true",
        help="Apply AI-suggested fixes without prompting (still saves a .bak backup).",
    )
    parser.add_argument(
        "--yes",
        action="store_true",
        help="Skip safety prompt on flagged --cmd patterns.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Only run and check the code; do not call the AI integration.",
    )
    parser.add_argument(
        "--log",
        help="Optional path to write a JSON log of attempts and diagnoses.",
    )
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if not args.file:
        parser.print_help()
        return 2

    file_path = Path(args.file).expanduser().resolve()
    if not file_path.is_file():
        print(f"[x] File not found: {file_path}")
        return 2

    env_tag = "Termux" if is_termux() else sys.platform
    print(f"[i] Environment: {env_tag} | Provider: {args.provider} | Shell: {detect_shell()}")

    ok, history = run_and_fix_loop(file_path, args)

    if args.log:
        log_path = Path(args.log).expanduser().resolve()
        log_path.write_text(json.dumps(history, indent=2), encoding="utf-8")
        print(f"[i] Run log written to: {log_path}")

    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())

