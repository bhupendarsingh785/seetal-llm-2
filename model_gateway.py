#!/usr/bin/env python3
"""model_gateway.py — SEETAL Model Gateway (Phase C: provider-neutral, local-first).

  Provider        : name, capabilities, available(), complete(prompt, **kw) -> {"text", "usage"}
  LocalProvider   : seetal_llm_v3 checkpoint (agar checkpoint + tokenizer hain)
  OpenAIProvider  : OpenAI-compatible chat completions (OpenAI)
  GroqProvider    : OpenAI-compatible (Groq)
  AnthropicProvider / GeminiProvider
  CircuitBreaker  : 3 fail -> 60 s band (phir half-open try)
  ModelGateway    : capability routing, retries, fallback, local-first order

Key env se aati hai (OPENAI_API_KEY, GROQ_API_KEY, ANTHROPIC_API_KEY, GEMINI_API_KEY).
Key na ho to provider available() False — gateway agle provider par jaata hai.

CLI:
  python3 model_gateway.py list
  python3 model_gateway.py ask "sawal"
"""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))


class ProviderError(RuntimeError):
    pass


class Provider:
    name = "base"
    capabilities = ("chat",)

    def available(self) -> bool:
        return True

    def complete(self, prompt: str, **kw) -> dict:
        raise NotImplementedError


def _post_json(url: str, payload: dict, headers: dict, timeout: int = 30) -> dict:
    data = json.dumps(payload).encode("utf-8")
    h = {"Content-Type": "application/json"}
    h.update(headers)
    req = urllib.request.Request(url, data=data, headers=h, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read()[:200] if hasattr(e, "read") else b""
        raise ProviderError(f"HTTP {e.code}: {body!r}") from e
    except Exception as e:  # network, timeout, bad json
        raise ProviderError(str(e)) from e


class OpenAICompatProvider(Provider):
    """OpenAI-compatible /chat/completions (OpenAI, Groq)."""

    def __init__(self, name: str, url: str, key_env: str, model: str,
                 capabilities=("chat",)):
        self.name = name
        self.url = url
        self.key_env = key_env
        self.model = model
        self.capabilities = tuple(capabilities)

    def available(self) -> bool:
        return bool(os.environ.get(self.key_env))

    def complete(self, prompt: str, *, max_tokens: int = 256,
                 temperature: float = 0.0, **kw) -> dict:
        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": max_tokens,
            "temperature": temperature,
        }
        data = _post_json(self.url, payload,
                          {"Authorization": f"Bearer {os.environ[self.key_env]}"})
        try:
            text = data["choices"][0]["message"]["content"]
        except (KeyError, IndexError, TypeError) as e:
            raise ProviderError(f"bad response: {str(data)[:200]}") from e
        return {"text": text, "usage": data.get("usage", {})}


class AnthropicProvider(Provider):
    name = "anthropic"
    url = "https://api.anthropic.com/v1/messages"

    def __init__(self, key_env: str = "ANTHROPIC_API_KEY",
                 model: str | None = None):
        self.key_env = key_env
        self.model = model or os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-4-5")

    def available(self) -> bool:
        return bool(os.environ.get(self.key_env))

    def complete(self, prompt: str, *, max_tokens: int = 256,
                 temperature: float = 0.0, **kw) -> dict:
        payload = {"model": self.model, "max_tokens": max_tokens,
                   "messages": [{"role": "user", "content": prompt}]}
        data = _post_json(self.url, payload,
                          {"x-api-key": os.environ[self.key_env],
                           "anthropic-version": "2023-06-01"})
        parts = data.get("content") or []
        text = "".join(p.get("text", "") for p in parts if p.get("type") == "text")
        if not text:
            raise ProviderError(f"bad response: {str(data)[:200]}")
        return {"text": text, "usage": data.get("usage", {})}


class GeminiProvider(Provider):
    name = "gemini"

    def __init__(self, key_env: str = "GEMINI_API_KEY", model: str | None = None):
        self.key_env = key_env
        self.model = model or os.environ.get("GEMINI_MODEL", "gemini-2.5-flash")

    def available(self) -> bool:
        return bool(os.environ.get(self.key_env))

    def complete(self, prompt: str, *, max_tokens: int = 256,
                 temperature: float = 0.0, **kw) -> dict:
        url = (f"https://generativelanguage.googleapis.com/v1beta/models/"
               f"{self.model}:generateContent?key={os.environ[self.key_env]}")
        payload = {"contents": [{"parts": [{"text": prompt}]}]}
        data = _post_json(url, payload, {})
        try:
            text = data["candidates"][0]["content"]["parts"][0]["text"]
        except (KeyError, IndexError, TypeError) as e:
            raise ProviderError(f"bad response: {str(data)[:200]}") from e
        return {"text": text, "usage": data.get("usageMetadata", {})}


class LocalProvider(Provider):
    """Apna seetal_llm_v3 model — local-first."""

    name = "local"
    capabilities = ("chat", "local")

    def __init__(self, ckpt: str | None = None, tok: str | None = None):
        # trained model pehle (Kaggle se), phir night checkpoint
        cands = [os.environ.get("SEETAL_CKPT", ""),
                 os.path.join(ROOT, "reports", "kaggle-mid-model.pt"),
                 os.path.join(ROOT, "checkpoints-v3-night", "model.pt"),
                 os.path.join(ROOT, "checkpoints-v3", "model.pt")]
        self.ckpt = ckpt or next((c for c in cands if c and os.path.exists(c)), cands[1])
        self.tok = tok or os.path.join(ROOT, "checkpoints", "tokenizer.json")
        self._model = None
        self._tok = None

    def available(self) -> bool:
        return os.path.exists(self.ckpt) and os.path.exists(self.tok)

    def _device(self):
        import torch
        if os.environ.get("SEETAL_FORCE_CPU") == "1":
            return torch.device("cpu")
        return torch.device("cuda" if torch.cuda.is_available() else "cpu")

    def complete(self, prompt: str, *, max_tokens: int = 64,
                 temperature: float = 0.0, **kw) -> dict:
        if self._model is None:
            import torch
            from seetal_llm_2.tokenizer import BPE
            from seetal_llm_v3 import SeetalConfig, SeetalLLM
            dev = self._device()
            ck = torch.load(self.ckpt, map_location=dev, weights_only=False)
            m = SeetalLLM(SeetalConfig(**ck["model_config"]))
            m.load_state_dict(ck["model_state"])
            m.to(dev)
            m.eval()
            self._model = m
            self._tok = BPE.load(self.tok)
            self._dev = dev
        import torch
        ids = torch.tensor([self._tok.encode(prompt)], dtype=torch.long,
                           device=getattr(self, "_dev", None))
        out = self._model.generate(ids, max_new_tokens=max_tokens,
                                   temperature=max(temperature, 0.01), top_k=50)
        seq = out[0] if isinstance(out, tuple) else out
        text = self._tok.decode(seq[0].tolist())
        return {"text": text, "usage": {}}


class CircuitBreaker:
    """Provider fail hone par thodi der band (half-open try ke saath)."""

    def __init__(self, fail_threshold: int = 3, reset_after: float = 60.0,
                 clock=time.monotonic):
        self.fail_threshold = fail_threshold
        self.reset_after = reset_after
        self.clock = clock
        self._state = {}      # name -> [fails, last_fail_ts]

    def allow(self, name: str) -> bool:
        st = self._state.get(name)
        if not st or st[0] < self.fail_threshold:
            return True
        if self.clock() - st[1] >= self.reset_after:
            self._state.pop(name, None)      # half-open: ek aur try
            return True
        return False

    def record(self, name: str, ok: bool) -> None:
        if ok:
            self._state.pop(name, None)
        else:
            fails = self._state.get(name, [0, 0.0])[0] + 1
            self._state[name] = [fails, self.clock()]

    def state(self) -> dict:
        return {k: {"fails": v[0]} for k, v in self._state.items()}


def default_providers():
    if os.environ.get("SEETAL_LOCAL_ONLY") == "1":
        return [LocalProvider()]
    return [
        LocalProvider(),
        OpenAICompatProvider("openai", "https://api.openai.com/v1/chat/completions",
                             "OPENAI_API_KEY",
                             os.environ.get("OPENAI_MODEL", "gpt-4o-mini")),
        OpenAICompatProvider("groq", "https://api.groq.com/openai/v1/chat/completions",
                             "GROQ_API_KEY",
                             os.environ.get("GROQ_MODEL", "llama-3.3-70b-versatile")),
        AnthropicProvider(),
        GeminiProvider(),
    ]


class ModelGateway:
    """Capability routing + retries + fallback. Order = local-first."""

    def __init__(self, providers=None, order=None, breaker=None, retries: int = 1):
        self.providers = {p.name: p for p in (providers if providers is not None
                                              else default_providers())}
        self.order = list(order) if order else [p.name for p in
                                                 (providers if providers is not None
                                                  else default_providers())]
        self.breaker = breaker or CircuitBreaker()
        self.retries = int(retries)
        self.calls = []

    def candidates(self, capability: str = "chat"):
        return [self.providers[n] for n in self.order
                if n in self.providers and capability in self.providers[n].capabilities]

    def complete(self, prompt: str, capability: str = "chat", **kw) -> dict:
        errors = []
        for p in self.candidates(capability):
            if not p.available():
                errors.append(f"{p.name}: unavailable")
                continue
            if not self.breaker.allow(p.name):
                errors.append(f"{p.name}: circuit open")
                continue
            for attempt in range(self.retries + 1):
                try:
                    out = p.complete(prompt, **kw)
                    self.breaker.record(p.name, True)
                    rec = {"provider": p.name, "attempts": attempt + 1, "ts": time.time()}
                    self.calls.append(rec)
                    return {"text": out.get("text", ""), "provider": p.name,
                            "attempts": attempt + 1, "usage": out.get("usage", {})}
                except Exception as e:
                    self.breaker.record(p.name, False)
                    errors.append(f"{p.name}: {e}")
        raise ProviderError("sab providers fail — " + " | ".join(errors))


def main(argv=None) -> int:
    import argparse
    ap = argparse.ArgumentParser(description="SEETAL Model Gateway")
    sub = ap.add_subparsers(dest="cmd")
    sub.add_parser("list")
    a2 = sub.add_parser("ask")
    a2.add_argument("prompt")
    a2.add_argument("--max-tokens", type=int, default=128)
    a = ap.parse_args(argv)
    gw = ModelGateway()
    if a.cmd == "ask":
        try:
            out = gw.complete(a.prompt, max_tokens=a.max_tokens)
            print(json.dumps(out, ensure_ascii=False)[:2000])
        except ProviderError as e:
            print("ERROR:", e)
            return 1
        return 0
    for p in gw.providers.values():
        print(f"{p.name:10s} available={p.available()} capabilities={','.join(p.capabilities)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
