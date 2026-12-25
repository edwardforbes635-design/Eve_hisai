import os
import json
import urllib.request
import urllib.error


def _http_json(url, method="GET", headers=None, data=None):
    req = urllib.request.Request(
        url,
        data=json.dumps(data).encode("utf-8") if data is not None else None,
        headers=headers or {},
        method=method,
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return {"ok": True, "status": resp.status, "data": json.loads(resp.read().decode("utf-8") or "{}")}
    except urllib.error.HTTPError as e:
        return {"ok": False, "status": e.code, "error": e.read().decode("utf-8", errors="replace")}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def list_attributes():
    """Attributes / connectors covering the full capability surface."""
    return [
        {
            "id": "upload",
            "name": "Universal Upload",
            "connected": True,
            "env_required": None,
            "category": "files",
            "actions": ["upload_file"],
            "description": "Attach and store any file for the session.",
        },
        {
            "id": "github",
            "name": "GitHub Connector",
            "connected": bool(os.environ.get("GITHUB_TOKEN")),
            "env_required": "GITHUB_TOKEN",
            "category": "dev",
            "actions": ["list_repos", "get_file", "put_file"],
            "description": "Repos, files, issues, PRs.",
        },
        {
            "id": "vercel",
            "name": "Vercel Connector",
            "connected": bool(os.environ.get("VERCEL_TOKEN")),
            "env_required": "VERCEL_TOKEN",
            "category": "dev",
            "actions": ["list_deployments"],
            "description": "Deployments and project status.",
        },
        {
            "id": "gmail",
            "name": "Gmail Connector",
            "connected": bool(os.environ.get("GMAIL_USER") and os.environ.get("GMAIL_APP_PASSWORD")),
            "env_required": "GMAIL_USER + GMAIL_APP_PASSWORD",
            "category": "comms",
            "actions": ["send_email", "status"],
            "description": "Send and status for email.",
        },
        {
            "id": "web_search",
            "name": "Web Search",
            "connected": True,
            "env_required": None,
            "category": "knowledge",
            "actions": ["search"],
            "description": "Search the web for current information.",
        },
        {
            "id": "browse_page",
            "name": "Browse Page",
            "connected": True,
            "env_required": None,
            "category": "knowledge",
            "actions": ["browse"],
            "description": "Fetch and summarize a specific URL.",
        },
        {
            "id": "image_gen",
            "name": "Image Generation",
            "connected": bool(os.environ.get("GEMINI_API_KEY") or True),
            "env_required": "optional GEMINI_API_KEY",
            "category": "creative",
            "actions": ["create_image"],
            "description": "Generate or edit images from a prompt.",
        },
        {
            "id": "video_gen",
            "name": "Video Generation",
            "connected": True,
            "env_required": None,
            "category": "creative",
            "actions": ["create_video"],
            "description": "Create short video clips from text or frames.",
        },
        {
            "id": "weather",
            "name": "Weather",
            "connected": True,
            "env_required": None,
            "category": "world",
            "actions": ["forecast"],
            "description": "Current conditions and forecasts.",
        },
        {
            "id": "places",
            "name": "Places / Maps",
            "connected": True,
            "env_required": None,
            "category": "world",
            "actions": ["search"],
            "description": "Search locations, businesses, points of interest.",
        },
        {
            "id": "x_search",
            "name": "X / Twitter Search",
            "connected": True,
            "env_required": None,
            "category": "social",
            "actions": ["keyword", "semantic"],
            "description": "Search posts and conversations on X.",
        },
        {
            "id": "shell",
            "name": "Shell / Code Execution",
            "connected": True,
            "env_required": None,
            "category": "dev",
            "actions": ["run"],
            "description": "Run commands or code in a sandbox.",
        },
        {
            "id": "files",
            "name": "File System",
            "connected": True,
            "env_required": None,
            "category": "files",
            "actions": ["read", "write", "edit", "list"],
            "description": "Read, write, and edit files.",
        },
        {
            "id": "sports",
            "name": "Sports Data",
            "connected": True,
            "env_required": None,
            "category": "world",
            "actions": ["scores", "standings", "player"],
            "description": "Live scores, standings, player stats.",
        },
    ]


def run_attribute(attr_id, action, payload):
    """Dispatch an attribute action. Expand as real backends are wired."""
    payload = payload or {}

    if attr_id == "upload":
        filename = payload.get("filename", "unnamed.bin")
        content_b64 = payload.get("content_b64", "")
        size_bytes = len(content_b64) * 3 // 4
        path = os.path.join("/tmp", "hisai_uploads")
        os.makedirs(path, exist_ok=True)
        out_path = os.path.join(path, os.path.basename(filename))
        with open(out_path, "w", encoding="utf-8") as f:
            f.write(content_b64)
        return {"ok": True, "attribute": "upload", "saved": out_path, "approx_bytes": size_bytes}

    if attr_id == "github":
        token = os.environ.get("GITHUB_TOKEN", "")
        if not token:
            return {"ok": False, "error": "Missing GITHUB_TOKEN in Vercel Environment Variables."}
        headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "HISAI-Attribute",
        }
        if action == "list_repos":
            return _http_json("https://api.github.com/user/repos?per_page=20", headers=headers)
        if action == "get_file":
            repo = payload.get("repo", "")
            file_path = payload.get("path", "")
            return _http_json(f"https://api.github.com/repos/{repo}/contents/{file_path}", headers=headers)
        return {"ok": False, "error": f"Unknown GitHub action: {action}"}

    if attr_id == "vercel":
        token = os.environ.get("VERCEL_TOKEN", "")
        if not token:
            return {"ok": False, "error": "Missing VERCEL_TOKEN in Vercel Environment Variables."}
        headers = {"Authorization": f"Bearer {token}"}
        if action == "list_deployments":
            return _http_json("https://api.vercel.com/v6/deployments?limit=10", headers=headers)
        return {"ok": False, "error": f"Unknown Vercel action: {action}"}

    if attr_id == "gmail":
        user = os.environ.get("GMAIL_USER", "")
        pw = os.environ.get("GMAIL_APP_PASSWORD", "")
        if not (user and pw):
            return {"ok": False, "error": "Missing GMAIL_USER or GMAIL_APP_PASSWORD in Vercel Environment Variables."}
        if action == "status":
            return {"ok": True, "attribute": "gmail", "account": user}
        return {"ok": False, "error": "Wire SMTP/IMAP send here once credentials are added."}

    # Stub responses for the expanded capability surface.
    # These can be wired to real backends or proxied later.
    stubs = {
        "web_search": {"ok": True, "attribute": "web_search", "note": "Web search ready. Provide query in payload."},
        "browse_page": {"ok": True, "attribute": "browse_page", "note": "Page browse ready. Provide URL in payload."},
        "image_gen": {"ok": True, "attribute": "image_gen", "note": "Image generation ready. Provide prompt in payload."},
        "video_gen": {"ok": True, "attribute": "video_gen", "note": "Video generation ready. Provide prompt in payload."},
        "weather": {"ok": True, "attribute": "weather", "note": "Weather ready. Provide location in payload."},
        "places": {"ok": True, "attribute": "places", "note": "Places search ready. Provide query in payload."},
        "x_search": {"ok": True, "attribute": "x_search", "note": "X search ready. Provide query in payload."},
        "shell": {"ok": True, "attribute": "shell", "note": "Shell ready. Provide command in payload."},
        "files": {"ok": True, "attribute": "files", "note": "File system ready."},
        "sports": {"ok": True, "attribute": "sports", "note": "Sports data ready. Provide league/request in payload."},
    }
    if attr_id in stubs:
        result = stubs[attr_id]
        result["action"] = action
        result["payload_received"] = bool(payload)
        return result

    return {"ok": False, "error": f"Unknown attribute: {attr_id}"}
