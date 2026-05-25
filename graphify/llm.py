from pathlib import Path
import os
from typing import Optional
import requests


class LLMClient:
    """Pluggable LLM client interface with a deterministic fallback.

    The fallback returns first paragraphs or a truncated slice — useful when no
    networked LLM is available.
    """

    def __init__(self, backend: Optional[str] = None):
        self.backend = backend or os.environ.get('GRAPHIFY_LLM_BACKEND')

    def summarize(self, text: str, max_tokens: int = 256) -> str:
        if not text:
            return ""
        paras = [p.strip() for p in text.split('\n\n') if p.strip()]
        if not paras:
            return (text.strip()[: max_tokens * 4]).strip()
        out = '\n\n'.join(paras[:3])
        if len(out) > max_tokens * 4:
            out = out[: max_tokens * 4].rsplit(' ', 1)[0] + '...'
        return out


class HuggingFaceClient(LLMClient):
    """Client that uses the Hugging Face Inference API (free tier available).

    Requires `HUGGINGFACE_API_KEY` env var. If not set or request fails, falls back.
    """

    def __init__(self, api_key: Optional[str] = None, model: str | None = None):
        super().__init__(backend='huggingface')
        self.api_key = api_key or os.environ.get('HUGGINGFACE_API_KEY')
        self.model = model or os.environ.get('GRAPHIFY_HF_MODEL', 'google/flan-t5-small')
        self.url = f"https://api-inference.huggingface.co/models/{self.model}"

    def summarize(self, text: str, max_tokens: int = 256) -> str:
        if not self.api_key:
            return super().summarize(text, max_tokens=max_tokens)
        headers = {"Authorization": f"Bearer {self.api_key}"}
        payload = {"inputs": text, "options": {"wait_for_model": True}}
        try:
            resp = requests.post(self.url, headers=headers, json=payload, timeout=15)
            if resp.status_code == 200:
                data = resp.json()
                if isinstance(data, dict) and 'error' in data:
                    return super().summarize(text, max_tokens=max_tokens)
                # HF may return a list of generations or a string
                if isinstance(data, list) and len(data) > 0 and 'generated_text' in data[0]:
                    return data[0]['generated_text'].strip()
                if isinstance(data, dict) and 'generated_text' in data:
                    return data['generated_text'].strip()
                if isinstance(data, str):
                    return data.strip()
        except Exception:
            pass
        return super().summarize(text, max_tokens=max_tokens)


class LocalHTTPClient(LLMClient):
    """Client to talk to a local LLM HTTP server (text-generation-inference, webui, etc.).

    Set `GRAPHIFY_LOCAL_LLM_URL` to the server endpoint (e.g. http://localhost:8080/generate).
    The client POSTs JSON {"inputs": text} and expects either a string or JSON array.
    """

    def __init__(self, url: Optional[str] = None):
        super().__init__(backend='local')
        self.url = url or os.environ.get('GRAPHIFY_LOCAL_LLM_URL')

    def summarize(self, text: str, max_tokens: int = 256) -> str:
        if not self.url:
            return super().summarize(text, max_tokens=max_tokens)
        payload = {"inputs": text}
        try:
            resp = requests.post(self.url, json=payload, timeout=10)
            if resp.status_code == 200:
                data = resp.json()
                if isinstance(data, dict) and 'generated_text' in data:
                    return data['generated_text'].strip()
                if isinstance(data, list) and len(data) > 0 and 'generated_text' in data[0]:
                    return data[0]['generated_text'].strip()
                if isinstance(data, str):
                    return data.strip()
        except Exception:
            pass
        return super().summarize(text, max_tokens=max_tokens)


class OpenRouterClient(LLMClient):
    """Client for OpenRouter API (https://openrouter.ai).

    Set `OPENROUTER_API_KEY` and optionally `OPENROUTER_MODEL`.
    """

    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None):
        super().__init__(backend='openrouter')
        self.api_key = api_key or os.environ.get('OPENROUTER_API_KEY')
        self.model = model or os.environ.get('OPENROUTER_MODEL', 'openrouter/gpt-4o-mini')
        self.url = os.environ.get('OPENROUTER_URL', 'https://openrouter.ai/v1/chat/completions')

    def summarize(self, text: str, max_tokens: int = 256) -> str:
        if not self.api_key:
            return super().summarize(text, max_tokens=max_tokens)
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": text}],
            "max_tokens": max_tokens,
            "temperature": 0.2,
        }
        try:
            resp = requests.post(self.url, headers=headers, json=payload, timeout=15)
            if resp.status_code == 200:
                data = resp.json()
                # OpenRouter follows OpenAI-style responses
                if 'choices' in data and len(data['choices']) > 0:
                    msg = data['choices'][0].get('message') or data['choices'][0]
                    if isinstance(msg, dict):
                        return msg.get('content', '').strip()
                    if isinstance(msg, str):
                        return msg.strip()
                # fallback: if 'output' or 'generated_text' present
                if isinstance(data, dict) and 'output' in data:
                    return str(data['output']).strip()
        except Exception:
            pass
        return super().summarize(text, max_tokens=max_tokens)


class GenericAPIClient(LLMClient):
    """Generic HTTP API client. Configure via `GRAPHIFY_API_URL` and `GRAPHIFY_API_KEY`.

    Useful for providers like Google AI Studio / Groq when a custom endpoint is desired.
    The client sends POST {"inputs": text} and expects a JSON/string response.
    """

    def __init__(self, url: Optional[str] = None, api_key: Optional[str] = None):
        super().__init__(backend='generic')
        self.url = url or os.environ.get('GRAPHIFY_API_URL')
        self.api_key = api_key or os.environ.get('GRAPHIFY_API_KEY')

    def summarize(self, text: str, max_tokens: int = 256) -> str:
        if not self.url:
            return super().summarize(text, max_tokens=max_tokens)
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        payload = {"inputs": text, "max_tokens": max_tokens}
        try:
            resp = requests.post(self.url, headers=headers, json=payload, timeout=15)
            if resp.status_code == 200:
                data = resp.json()
                if isinstance(data, dict) and 'generated_text' in data:
                    return data['generated_text'].strip()
                if isinstance(data, dict) and 'output' in data:
                    return str(data['output']).strip()
                if isinstance(data, list) and len(data) > 0 and isinstance(data[0], dict) and 'generated_text' in data[0]:
                    return data[0]['generated_text'].strip()
                if isinstance(data, str):
                    return data.strip()
        except Exception:
            pass
        return super().summarize(text, max_tokens=max_tokens)


class OpencodeZenClient(LLMClient):
    """Adapter for Opencode Zen API (hypothetical/OPENCODE Zen service).

    Configure via `OPENCODE_ZEN_API_KEY` or `OPENCODE_ZEN_URL`.
    """

    def __init__(self, api_key: Optional[str] = None, url: Optional[str] = None):
        super().__init__(backend='opencode_zen')
        self.api_key = api_key or os.environ.get('OPENCODE_ZEN_API_KEY')
        self.url = url or os.environ.get('OPENCODE_ZEN_URL', 'https://api.opencode.ai/zen/generate')

    def summarize(self, text: str, max_tokens: int = 256) -> str:
        if not (self.api_key or self.url):
            return super().summarize(text, max_tokens=max_tokens)
        headers = {"Content-Type": "application/json"}
        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"
        payload = {"prompt": text, "max_tokens": max_tokens}
        try:
            resp = requests.post(self.url, headers=headers, json=payload, timeout=15)
            if resp.status_code == 200:
                data = resp.json()
                # try common fields
                if isinstance(data, dict):
                    if 'choices' in data and len(data['choices']) > 0:
                        c = data['choices'][0]
                        if isinstance(c, dict) and 'text' in c:
                            return c['text'].strip()
                        if isinstance(c, dict) and 'message' in c and isinstance(c['message'], dict):
                            return c['message'].get('content', '').strip()
                    if 'generated_text' in data:
                        return data['generated_text'].strip()
                    if 'output' in data:
                        return str(data['output']).strip()
                if isinstance(data, list) and len(data) > 0 and isinstance(data[0], dict) and 'generated_text' in data[0]:
                    return data[0]['generated_text'].strip()
                if isinstance(data, str):
                    return data.strip()
        except Exception:
            pass
        return super().summarize(text, max_tokens=max_tokens)


def get_client() -> LLMClient:
    """Return the best available LLM client: local -> Opencode Zen -> OpenRouter -> Hugging Face -> Generic -> fallback."""
    # 1) Local HTTP LLM server
    local_url = os.environ.get('GRAPHIFY_LOCAL_LLM_URL')
    if local_url:
        return LocalHTTPClient(url=local_url)

    # 2) Opencode Zen
    oc_key = os.environ.get('OPENCODE_ZEN_API_KEY')
    oc_url = os.environ.get('OPENCODE_ZEN_URL')
    if oc_key or oc_url:
        return OpencodeZenClient(api_key=oc_key, url=oc_url)

    # 3) OpenRouter
    or_key = os.environ.get('OPENROUTER_API_KEY')
    if or_key:
        return OpenRouterClient(api_key=or_key)

    # 3) Hugging Face Inference API
    hf_key = os.environ.get('HUGGINGFACE_API_KEY')
    if hf_key:
        return HuggingFaceClient(api_key=hf_key)

    # 4) Generic provider (user-supplied URL and API key)
    gen_url = os.environ.get('GRAPHIFY_API_URL')
    if gen_url:
        return GenericAPIClient(url=gen_url, api_key=os.environ.get('GRAPHIFY_API_KEY'))

    # otherwise deterministic fallback
    return LLMClient()


def get_default_client() -> LLMClient:
    return get_client()
