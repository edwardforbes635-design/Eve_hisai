list_attributes()
run_attribute()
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
    return [
        {
            "id": "upload",
            "name": "Universal Upload",
            "connected": True,
            "env_required": None,
            "actions": ["upload_file"],
        },
        {
            "id": "github",
            "name": "GitHub Connector",
            "connected": bool(os.environ.get("GITHUB_TOKEN")),
            "env_required": "GITHUB_TOKEN",
            "actions": ["list_repos", "get_file", "put_file"],
        },
        {
            "id": "vercel",
            "name": "Vercel Connector",
            "connected": bool(os.environ.get("VERCEL_TOKEN")),
            "env_required": "VERCEL_TOKEN",
            "actions": ["list_deployments"],
        },
        {
            "id": "gmail",
            "name": "Gmail Connector",
            "connected": bool(os.environ.get("GMAIL_USER") and os.environ.get("GMAIL_APP_PASSWORD")),
            "env_required": "GMAIL_USER + GMAIL_APP_PASSWORD",
            "actions": ["send_email", "status"],
        },
    ]


def run_attribute(attr_id, action, payload):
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

    return {"ok": False, "error": f"Unknown attribute: {attr_id}"}
    
