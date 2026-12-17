"""Small Supabase connectivity helpers."""
import urllib.request
from urllib.error import HTTPError, URLError


def supabase_health(config) -> dict:
    url = (config.get("SUPABASE_URL") or "").rstrip("/")
    key = config.get("SUPABASE_ANON_KEY") or ""
    if not url or not key:
        return {"configured": False, "connected": False, "error": "not_configured"}

    request = urllib.request.Request(
        f"{url}/auth/v1/health",
        headers={
            "apikey": key,
            "Authorization": f"Bearer {key}",
        },
        method="GET",
    )
    try:
        with urllib.request.urlopen(request, timeout=5) as response:
            payload = response.read().decode("utf-8")
            return {
                "configured": True,
                "connected": 200 <= response.status < 300,
                "error": None if payload else "empty_response",
            }
    except HTTPError as exc:
        return {"configured": True, "connected": False, "error": f"http_{exc.code}"}
    except (URLError, TimeoutError):
        return {"configured": True, "connected": False, "error": "unreachable"}
