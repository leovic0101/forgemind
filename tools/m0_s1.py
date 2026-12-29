"""M0-S1: disposable owner benchmark, partial AT-07/08 (PLT-03, PLT-05, OPS-01)."""
import json
import subprocess
import sys
from math import ceil
from time import monotonic
from typing import Optional

from forgemind.agent import bracket as agent


# XYZ (mm), base/back/side contact (mm²), independent expected choice.
FIXTURES = (
    (40, 20, 28, 800, 560, 256, "base"),
    (28, 20, 40, 560, 800, 256, "back"),
    (40, 5, 24, 200, 120, 240, "side"),
    (32, 10, 20, 320, 200, 192, "base"),
    (18, 12, 30, 216, 360, 176, "back"),
    (30, 5, 24, 150, 120, 153, "side"),
    (40, 6, 24, 240, 144, 240, "side"),
    (24, 6, 40, 144, 240, 240, "side"),
    (36, 8, 18, 288, 144, 288, "side"),
    (20, 6, 32, 120, 192, 192, "side"),
)
CELLS = [(level, temp) for level in ("low", "medium", "high") for temp in (0.1, 1.0)]
NUM_CTX = 4096
NUM_PREDICT = 512
MAX_STREAM = 1024 * 1024
COUNTERS = {"total_duration", "load_duration", "prompt_eval_count", "prompt_eval_cached_count",
            "prompt_eval_duration", "eval_count", "eval_duration"}
FRAME_FIELDS = COUNTERS | {"model", "created_at", "message", "done", "done_reason"}


def _frame(line: bytes) -> tuple[str, bool, Optional[str]]:
    """Keep only answer text, presence of reasoning and terminal status."""
    try:
        frame = agent._object(line.decode("utf-8"))
    except UnicodeDecodeError:
        raise agent.SuggestionError("INVALID_INPUT: invalid stream encoding") from None
    message = frame.get("message")
    done = frame.get("done")
    reason = frame.get("done_reason")
    if "error" in frame:
        raise agent.SuggestionError("OFFLINE: Ollama reported a stream error")
    if frame.keys() - FRAME_FIELDS:
        raise agent.SuggestionError("INVALID_INPUT: unknown top-level field in stream")
    if frame.get("model") != agent.MODEL:
        raise agent.SuggestionError("INVALID_INPUT: stream model mismatch")
    if not isinstance(frame.get("created_at", ""), str):
        raise agent.SuggestionError("INVALID_INPUT: invalid created_at")
    for key in COUNTERS & frame.keys():
        if type(frame[key]) is not int or frame[key] < 0:
            raise agent.SuggestionError(f"INVALID_INPUT: invalid stream counter {key}")
    if type(done) is not bool:
        raise agent.SuggestionError("INVALID_INPUT: invalid stream done flag")
    if (done and reason not in ("stop", "length")) or (not done and "done_reason" in frame):
        raise agent.SuggestionError("INVALID_INPUT: invalid stream done_reason")
    if not isinstance(message, dict):
        raise agent.SuggestionError("INVALID_INPUT: missing or invalid stream message")
    if message.keys() - {"role", "content", "thinking"}:
        raise agent.SuggestionError("INVALID_INPUT: unknown message field in stream")
    if message.get("role") != "assistant":
        raise agent.SuggestionError("INVALID_INPUT: unexpected message.role")
    if not isinstance(message.get("content"), str):
        raise agent.SuggestionError("INVALID_INPUT: missing or invalid message.content")
    if not isinstance(message.get("thinking", ""), str):
        raise agent.SuggestionError("INVALID_INPUT: invalid message.thinking")
    return message["content"], bool(message.get("thinking")), reason


def read_stream(
    response, start: float, deadline: float
) -> tuple[Optional[str], Optional[float], Optional[float]]:
    """Read through EOF so a second result cannot follow a valid stop."""
    size = getattr(response, "length", None)
    if size is not None and not 0 <= size <= MAX_STREAM:
        raise agent.SuggestionError("LIMIT: unexpected stream size")
    total = 0
    chunks = []
    generated = content = reason = None
    while True:
        line = response.readline(agent.MAX_RESPONSE + 1)
        if not line:
            break
        total += len(line)
        if len(line) > agent.MAX_RESPONSE or total > MAX_STREAM:
            raise agent.SuggestionError("LIMIT: stream size exceeded")
        if line in (b"\n", b"\r\n"):
            continue
        now = monotonic()
        if now >= deadline:
            raise agent.SuggestionError("LIMIT: stream deadline expired")
        if reason is not None:
            raise agent.SuggestionError("INVALID_INPUT: data after completion")
        text, thinking, reason = _frame(line)
        if generated is None and (thinking or text):
            generated = now - start
        if text:
            if content is None:
                content = now - start
            chunks.append(text)
    if reason is None or (size is not None and total != size):
        raise agent.SuggestionError("OFFLINE: incomplete stream")
    return ("".join(chunks) if reason == "stop" else None), generated, content


def p95(seconds) -> Optional[float]:
    observed = sorted(s for s in seconds if s is not None)
    return observed[ceil(0.95 * len(observed)) - 1] if observed else None


def pressure() -> str:
    if sys.platform != "darwin":
        return "unknown"
    result = subprocess.run(
        ["/usr/sbin/sysctl", "-n", "kern.memorystatus_vm_pressure_level"],
        stdin=subprocess.DEVNULL, capture_output=True, timeout=3, check=True,
    )
    return {b"1": "normal", b"2": "warning", b"4": "critical"}.get(
        result.stdout.strip(), "unknown")


def _check_pressure() -> str:
    try:
        level = pressure()
    except (OSError, subprocess.SubprocessError):
        level = "unknown"
    if level not in ("normal", "warning"):
        reason = "critical" if level == "critical" else "unknown"
        raise agent.SuggestionError(f"BLOCKED: {reason} memory pressure")
    return level


def _measure(fixture: int, think: str, temperature: float, forced: Optional[str] = None) -> dict:
    x, y, z, base, back, side, expected = FIXTURES[fixture - 1]
    candidates = {
        "base": {"extents_mm": [x, y, z], "contact_mm2": base},
        "back": {"extents_mm": [y, z, x], "contact_mm2": back},
        "side": {"extents_mm": [z, x, y], "contact_mm2": side},
    }
    payload = agent.chat_payload(candidates)
    payload.update(stream=True, think=think)
    payload["options"].update(temperature=temperature, num_ctx=NUM_CTX, num_predict=NUM_PREDICT)
    if forced is not None:
        payload["format"]["properties"]["candidate_id"]["enum"] = [forced]

    before = _check_pressure()
    deadline = monotonic() + 120
    agent.check_model(deadline)
    start = monotonic()
    with agent.response("/api/chat", deadline, payload) as response:
        raw, generated, content = read_stream(response, start, deadline)
    after = _check_pressure()
    agent.check_context(deadline)
    agent.check_model(deadline)

    # Only proposal validation failures are scored rather than aborting the run.
    choice = None
    if raw is not None:
        try:
            choice = agent.parse_proposal(candidates, raw).candidate_id
        except agent.SuggestionError:
            choice = None
    record = dict(fixture=fixture, think=think, temperature=temperature,
                  pressure_before=before, pressure_after=after, length_limited=raw is None,
                  first_generated_s=generated, first_content_s=content)
    if forced is not None:
        return dict(record, kind="control", forced=forced, compliant=choice == forced)
    return dict(record, kind="trial", schema_valid=choice is not None, correct=choice == expected)


def _summary(think: str, temperature: float, trials: list[dict]) -> dict:
    count = len(trials)
    valid = sum(t["schema_valid"] for t in trials)
    correct = sum(t["correct"] for t in trials)
    result = dict(kind="summary", model=agent.MODEL, digest=agent.DIGEST,
                  num_ctx=NUM_CTX, num_predict=NUM_PREDICT, think=think, temperature=temperature,
                  trials=count, schema_valid=valid, schema_rate=valid / count,
                  correct=correct, quality_rate=correct / count,
                  length_limited=sum(t["length_limited"] for t in trials))
    for name in ("generated", "content"):
        times = [t[f"first_{name}_s"] for t in trials]
        missing = times.count(None)
        result[f"{name}_observed"] = count - missing
        result[f"{name}_missing"] = missing
        result[f"p95_{name}_s"] = p95(times)
    latency = result["p95_generated_s"]
    result["p95_generated_within_15s"] = None if latency is None else latency <= 15
    return result


def _emit(record: dict) -> None:
    print(json.dumps(record, allow_nan=False), flush=True)


def run() -> None:
    """Run the confirmed experiment. Publish summaries only after all trials."""
    for forced in ("back", "side"):
        print(f"Unscored control: {forced}", file=sys.stderr)
        _emit(_measure(1, "low", 0.1, forced))

    cells = {cell: [] for cell in CELLS}
    order = [(cell, i) for cell in CELLS for i in range(1, len(FIXTURES) + 1)]
    for repeat, schedule in enumerate((order, reversed(order)), 1):
        for cell, fixture in schedule:
            print(f"Pass {repeat}: {cell[0]} {cell[1]}, fixture {fixture}", file=sys.stderr)
            trial = _measure(fixture, *cell)
            trial["repeat"] = repeat
            cells[cell].append(trial)
            _emit(trial)
    for cell, trials in cells.items():
        _emit(_summary(*cell, trials))


def main() -> int:
    if len(sys.argv) != 1 or not sys.stdin.isatty():
        print("Aborted: requires an interactive terminal and no arguments.", file=sys.stderr)
        return 2
    print(f"DEV M0-S1 | {agent.MODEL} UNQUALIFIED | owner only, 122 sequential chats.\n"
          "Only synthetic face IDs, extents and contacts go to loopback Ollama.\n"
          "Control compliance does not prove enforcement. The 15 s comparison is descriptive.\n"
          "Confirm SUP-01 separation, loopback only, cloud disabled and egress blocked.\n"
          "Type local to confirm and start, or anything else to abort: ",
          file=sys.stderr, end="", flush=True)
    try:
        if sys.stdin.readline(32) != "local\n":
            print("Aborted: no confirmation.", file=sys.stderr)
            return 2
        run()
    except KeyboardInterrupt:
        print("Aborted by operator.", file=sys.stderr)
        return 130
    except agent.SuggestionError as error:
        print(f"Aborted: {error}. Run incomplete.", file=sys.stderr)
        return 1
    except (OSError, ValueError):
        print("Aborted: I/O or encoding failure. Run incomplete.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
