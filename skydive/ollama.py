"""Non-streaming, local-only Ollama HTTP client. No API key or SDK needed."""
import json
from urllib.error import HTTPError
from urllib.request import Request, ProxyHandler, build_opener
from .desktop import Stop

MODEL = "qwen3:4b"
BASE = "http://127.0.0.1:11434"


class Ollama:
    def _request(self, route, data=None):
        req = Request(BASE + route, headers={"Content-Type": "application/json"},
                      data=json.dumps(data).encode() if data is not None else None)
        try:
            with build_opener(ProxyHandler({})).open(req, timeout=180 if data else 4) as res:
                result = json.load(res)
        except HTTPError as exc:
            raise Stop(f"Ollama HTTP {exc.code}. Check ollama list and the model tag.") from exc
        except (OSError, ValueError) as exc:
            raise Stop("Ollama unavailable or timed out. Start Ollama or use --practice.") from exc
        if not isinstance(result, dict) or result.get("error"):
            raise Stop("Ollama returned an error.")
        return result

    def installed(self):
        return any(model.get("name") == MODEL
                   for model in self._request("/api/tags").get("models", []))

    def chat(self, messages, tools=None):
        payload = {"model": MODEL, "stream": False, "messages": messages,
                   "think": True, "options": {"temperature": 0.2, "seed": 42, "num_ctx": 8192, "num_predict": 2048}}
        if tools:
            payload["tools"] = tools
        msg = self._request("/api/chat", payload).get("message")
        if not isinstance(msg, dict) or msg.get("role") != "assistant":
            raise Stop("Unexpected response from Ollama.")
        return msg
