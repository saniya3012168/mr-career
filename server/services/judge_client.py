"""Optional Judge0 wrapper for server-side Java / C++ execution (Coding Arena)."""
import time
import requests

from config import Config

LANG_IDS = {"java": 62, "cpp": 54, "python": 71, "javascript": 63}


def run_code(language: str, source: str, stdin: str = "", time_limit: int = 5, memory_limit_kb: int = 131072) -> dict:
    if not Config.JUDGE0_ENABLED:
        return {"error": "Judge0 is not configured. Python and JavaScript run directly in your browser."}
    lang_id = LANG_IDS.get(language.lower())
    if not lang_id:
        return {"error": f"Unsupported language for Judge0: {language}"}
    headers = {"X-RapidAPI-Key": Config.JUDGE0_KEY, "Content-Type": "application/json"}
    try:
        res = requests.post(
            f"{Config.JUDGE0_URL}/submissions?base64_encoded=false&wait=false",
            headers=headers,
            json={
                "language_id": lang_id,
                "source_code": source,
                "stdin": stdin,
                "cpu_time_limit": time_limit,
                "memory_limit": memory_limit_kb,
            },
            timeout=10,
        )
        token = res.json().get("token")
        for _ in range(15):
            time.sleep(0.6)
            poll = requests.get(f"{Config.JUDGE0_URL}/submissions/{token}?base64_encoded=false", headers=headers, timeout=10).json()
            status_id = (poll.get("status") or {}).get("id", 0)
            if status_id >= 3:
                return {
                    "stdout": poll.get("stdout") or "",
                    "stderr": poll.get("stderr") or "",
                    "compile_output": poll.get("compile_output") or "",
                    "status": (poll.get("status") or {}).get("description", "Done"),
                    "time": poll.get("time"),
                    "memory": poll.get("memory"),
                }
        return {"error": "Execution timed out waiting for Judge0."}
    except Exception as e:
        return {"error": f"Judge0 request failed: {e}"}
