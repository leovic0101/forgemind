"""M0-22: one advisory choice, never an action or a source of measurements."""
import json
import socket
from contextlib import contextmanager
from dataclasses import dataclass
from http.client import HTTPConnection, HTTPException, HTTPResponse
from time import monotonic
from typing import Generator, Optional


MODEL = "gpt-oss:20b"
DIGEST = "f38aa0c53da5f8c49d08c43a99df24ff53167fe68e24664a7777288e7656fdfe"
PORT = 11434
FIELDS = ("extents_mm", "contact_mm2")
MAX_RESPONSE = 65536


class SuggestionError(Exception):
    """Only safe, locally defined failure reasons cross the UI boundary."""


@dataclass(frozen=True)
class Suggestion:
    candidate_id: str
    report_keys: tuple[str, ...]


def _unique(pairs: list) -> dict:
    result = {}
    for key, value in pairs:
        if key in result:
            raise SuggestionError("INVALID_INPUT: duplicate JSON field")
        result[key] = value
    return result


def _object(text: str) -> dict:
    try:
        value = json.loads(text, object_pairs_hook=_unique)
    except (ValueError, RecursionError):
        raise SuggestionError("INVALID_INPUT: malformed JSON") from None
    if not isinstance(value, dict):
        raise SuggestionError("INVALID_INPUT: expected a JSON object")
    return value


def scripted(candidates: dict, priority: str = "contact") -> str:
    def score(name: str) -> tuple[float, float]:
        area = candidates[name]["contact_mm2"]
        z = candidates[name]["extents_mm"][2]
        return (-area, z) if priority == "contact" else (z, -area)

    face = min(candidates, key=score)
    key = "contact_mm2" if priority == "contact" else "extents_mm"
    return json.dumps({"candidate_id": face, "report_keys": [key]})


def _valid_measurements(row: object) -> bool:
    if not isinstance(row, dict) or set(row) != set(FIELDS):
        return False
    extents = row["extents_mm"]
    return (isinstance(extents, list) and len(extents) == 3
            and all(type(n) in (int, float) and 0 < n < float("inf")
                    for n in [*extents, row["contact_mm2"]]))


def _check_candidates(candidates: dict) -> None:
    if (set(candidates) != {"base", "back", "side"}
            or not all(_valid_measurements(row) for row in candidates.values())):
        raise SuggestionError("INVALID_INPUT: unexpected bracket measurements")


def suggest(candidates: dict, mode: str, *, priority: Optional[str] = None) -> Suggestion:
    if priority not in (None, "contact", "height"):
        raise SuggestionError("UNSUPPORTED: unknown priority")
    if mode == "scripted":
        _check_candidates(candidates)
        raw = scripted(candidates, priority or "contact")
    elif mode == "ollama":
        raw = _ollama(candidates, priority)
    else:
        raise SuggestionError("UNSUPPORTED: unknown suggestion source")
    return parse_proposal(candidates, raw)


def parse_proposal(candidates: dict, raw: str) -> Suggestion:
    if not isinstance(raw, str) or len(raw) > 1024:
        raise SuggestionError("INVALID_INPUT: expected a short proposal")
    proposal = _object(raw)
    face = proposal.get("candidate_id")
    keys = proposal.get("report_keys")
    if (set(proposal) != {"candidate_id", "report_keys"}
            or not isinstance(face, str) or face not in candidates
            or not isinstance(keys, list) or not keys
            or any(not isinstance(k, str) or k not in FIELDS or k not in candidates[face]
                   for k in keys)
            or len(set(keys)) != len(keys)):
        raise SuggestionError("INVALID_INPUT: invalid candidate or citations")
    return Suggestion(face, tuple(keys))


@contextmanager
def response(path: str, deadline: float,
             payload: Optional[dict] = None) -> Generator[HTTPResponse, None, None]:
    allowed = ("/api/tags", "/api/ps") if payload is None else ("/api/chat",)
    if path not in allowed:
        raise SuggestionError("UNSUPPORTED: unknown Ollama operation")
    remaining = deadline - monotonic()
    if remaining <= 0:
        raise SuggestionError("LIMIT: model deadline expired")
    # Direct numeric loopback only. No environment proxies, redirects or retries.
    connection = HTTPConnection("127.0.0.1", PORT, timeout=min(remaining, 30.0))
    try:
        if payload is None:
            connection.request("GET", path)
        else:
            connection.request("POST", path, json.dumps(payload).encode(),
                               {"Content-Type": "application/json"})
        with connection.getresponse() as reply:
            if reply.status != 200:
                raise SuggestionError("OFFLINE: local Ollama request failed")
            yield reply
            if monotonic() >= deadline:
                raise SuggestionError("LIMIT: model deadline expired")
    except (socket.timeout, TimeoutError):
        raise SuggestionError("LIMIT: local Ollama timed out") from None
    except (OSError, HTTPException):
        raise SuggestionError("OFFLINE: local Ollama unavailable") from None
    except UnicodeDecodeError:
        raise SuggestionError("INVALID_INPUT: invalid response encoding") from None
    finally:
        connection.close()


def _request(path: str, deadline: float, payload: Optional[dict] = None) -> dict:
    with response(path, deadline, payload) as reply:
        size = reply.length
        raw = reply.read(MAX_RESPONSE + 1)
        if len(raw) > MAX_RESPONSE:
            raise SuggestionError("LIMIT: response size exceeded")
        if size is not None and len(raw) != size:
            raise SuggestionError("OFFLINE: incomplete Ollama response")
        return _object(raw.decode("utf-8"))


def _pinned_model(tags: dict) -> dict:
    models = tags.get("models")
    if "error" in tags or not isinstance(models, list):
        raise SuggestionError("INVALID_INPUT: invalid model inventory")
    matches = [m for m in models if isinstance(m, dict) and m.get("name") == MODEL]
    if (len(matches) != 1 or matches[0].get("digest") != DIGEST
            or matches[0].get("model", MODEL) != MODEL
            or matches[0].get("remote_host") or matches[0].get("remote_model")):
        raise SuggestionError("BLOCKED: pinned local model not verified")
    return matches[0]


def check_model(deadline: float) -> None:
    _pinned_model(_request("/api/tags", deadline))


def check_context(deadline: float) -> None:
    model = _pinned_model(_request("/api/ps", deadline))
    if model.get("context_length") != 4096:
        raise SuggestionError("BLOCKED: loaded context is not verified at 4096 tokens")


def chat_payload(candidates: dict) -> dict:
    _check_candidates(candidates)
    schema = {
        "type": "object", "additionalProperties": False,
        "required": ["candidate_id", "report_keys"],
        "properties": {
            "candidate_id": {"type": "string", "enum": list(candidates)},
            "report_keys": {"type": "array", "minItems": 1, "maxItems": len(FIELDS),
                            "uniqueItems": True, "items": {"type": "string", "enum": FIELDS}},
        },
    }
    return {
        "model": MODEL, "stream": False, "think": "low", "format": schema,
        "options": {"num_ctx": 4096, "num_predict": 512, "temperature": 0.1},
        "messages": [
            {"role": "system", "content": "Choose one offered face for ideal bed contact. "
             "Prefer greater contact area, then lower Z height. Return only JSON with "
             "candidate_id and report_keys citing the measurements used. Never infer fit."},
            {"role": "user", "content": json.dumps(candidates, allow_nan=False)},
        ],
    }


def _ollama(candidates: dict, priority: Optional[str]) -> str:
    payload = chat_payload(candidates)
    if priority is not None:
        payload["options"]["temperature"] = 1.0
        instruction = ("Prefer greater contact area, then lower Z height. Cite contact_mm2."
                       if priority == "contact" else
                       "Prefer lower Z height (third extent), then greater contact area. Cite extents_mm.")
        payload["messages"][0]["content"] = (
            f"Choose one offered face. {instruction} Return only JSON with candidate_id "
            "and report_keys citing the measurements used. Never infer fit.")
    deadline = monotonic() + 120
    check_model(deadline)
    reply = _request("/api/chat", deadline, payload)
    message = reply.get("message")
    if ("error" in reply or reply.get("model") != MODEL or reply.get("done") is not True
            or reply.get("done_reason") != "stop" or not isinstance(message, dict)
            or message.get("role") != "assistant" or message.get("tool_calls")
            or not isinstance(message.get("content"), str)):
        raise SuggestionError("INVALID_INPUT: incomplete or unexpected model reply")
    check_model(deadline)
    return message["content"]
