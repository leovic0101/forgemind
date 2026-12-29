"""M0-21/22: synthetic bracket rehearsal with optional advisory suggestions."""
import sys
from contextlib import closing
from dataclasses import asdict
from pathlib import Path

from forgemind.agent import bracket as agent
from forgemind.core.preparation import (
    ACTOR, JOB, OBJECTIVE, Preparation, begin, compare, encode, measurements,
)
from forgemind.guardian.refusal import Guardian, RecordingPrinter
from forgemind.ledger.jobs import JobStore


def _choose(prompt: str, options: tuple[str, ...]) -> str:
    print(f"{prompt} ({' / '.join(options)}):", flush=True)
    line = sys.stdin.readline(32)
    choice = line.strip().lower()
    if len(line) == 32 or choice not in options:
        raise ValueError(f"{prompt} requires an explicit listed choice")
    return choice


def _table(poses: list[dict]) -> None:
    print("\nFace down | X x Y x Z | ideal bed contact (heuristic)")
    for pose in poses:
        dims = " x ".join(f"{value:.10g}" for value in pose["extents_mm"])
        print(f"{pose['name']:9} | {dims} mm | {pose['contact_mm2']:.10g} mm^2")


def _advise(mode: str, poses: list[dict]) -> dict:
    if mode == "ollama":
        print("Only use a verified loopback-only daemon with cloud disabled and egress blocked.")
        if _choose("Confirm these checks or stay manual", ("local", "manual")) == "manual":
            return {}
    data = measurements(poses)
    source = {"mode": mode, "categories": ["candidate_id", *agent.FIELDS]}
    if mode == "ollama":
        source.update(model=agent.MODEL, digest=agent.DIGEST, destination=f"127.0.0.1:{agent.PORT}")
    try:
        suggestion = agent.suggest(data, mode)
    except agent.SuggestionError as error:
        print(f"{error}. Suggestion withheld; continuing with manual review.")
        return {**source, "status": "withheld"}
    face = suggestion.candidate_id
    print(f"Suggestion: {face} (not selected). Cited Ledger measurements:")
    for key in suggestion.report_keys:
        value = data[face][key]
        display = " x ".join(f"{n:.10g}" for n in value) if key == "extents_mm" else f"{value:.10g}"
        print(f"  {key} = {display}")
    return {**source, "suggestion": asdict(suggestion)}


def rehearse(store: JobStore, printer: RecordingPrinter, mode: str = "manual") -> int:
    print("ForgeMind Console | DEV | Synthetic rehearsal only")
    print(OBJECTIVE)
    print("Choose units to calculate dimensions and compare ideal contact areas.")
    if mode == "scripted":
        print("Scripted stand-in (not AI): one offline suggestion before manual review.")
    elif mode == "ollama":
        print(f"Optional local {agent.MODEL} (UNQUALIFIED): one AI-generated and unverified suggestion.")
        print(f"Only face IDs, dimensions and contact areas may be sent to 127.0.0.1:{agent.PORT}.")
    elif mode != "manual":
        print("BLOCKED: unknown rehearsal mode.")
        return 2
    print("Review a pose, then see a simulated print refusal. No files or devices.")
    print("Decisions last only for this session. Fit: UNKNOWN (no machine record).")
    try:
        units = _choose("Units", ("mm", "in"))
        report, recorded = compare(store, begin(store, OBJECTIVE), units)
        choices = {p["name"]: p for p in recorded}
        _table(recorded)
        print("Base has the most contact; side is shortest; back is tallest.")
        advice = _advise(mode, recorded) if mode != "manual" else {}
        print("Edit switches to an unreviewed face. Each face can be reviewed once.")
        while True:
            name = _choose("Face down", tuple(choices))
            pose = choices.pop(name)
            evidence = {"report": report.digest, "pose": pose}
            if advice:
                evidence["advice"] = advice
            draft = store.draft(report, encode(evidence))
            actions = ("accept", "reject", "defer") + (("edit",) if choices else ())
            outcome = _choose(f"Review {name}", actions)
            store.review(draft, ACTOR, outcome)
            if outcome != "edit":
                break
            print("Nothing adopted. Choose another face for review.")
    except ValueError as error:
        print(f"\nBLOCKED: {error}. No orientation adopted.")
        return 2

    event = store.audit(JOB)[-1]
    print(f"\nDEV revision {event['revision']} | {name}: {event['outcome']} | {event['time']}")
    print(f"Reviewed draft SHA-256: {event['evidence']}")
    refusal = Guardian(printer).propose("print")
    print(f"Print: {refusal.error} - {', '.join(refusal.reasons)}")
    print(f"Printer requests: {len(printer.requests)}")
    if printer.requests or refusal.error != "BLOCKED":
        raise RuntimeError("DEV printer refusal invariant failed")
    return 0


def prepare(session: Preparation) -> int:
    print("ForgeMind Console | DEV | Synthetic only | Fit: UNKNOWN")
    print(OBJECTIVE)
    print("Compare ideal contact or shortest Z, then review explicitly. No files or devices.")
    try:
        while True:
            units = _choose("Units", ("mm", "in"))
            priority = _choose("Priority", ("contact", "height"))
            mode = _choose("Source", ("manual", "scripted", "ollama"))
            if mode == "ollama":
                print("UNQUALIFIED gpt-oss:20b: one call with face IDs, dimensions and contact areas.")
                print("Verify SUP-01, trusted loopback-only daemon, cloud off and egress blocked.")
                if _choose("Confirm or use manual", ("local", "manual")) == "manual":
                    mode = "manual"
            data = session.prepare(session.version, units, priority, mode, mode == "ollama")
            _table(data["poses"])
            advice = data["advice"]
            print(advice["source"], advice["explanation"], sep="\n")
            if advice["face"]:
                print(f"Suggestion: {advice['face']} (not selected)")
            face = _choose("Face down", ("base", "back", "side"))
            outcome = _choose(f"Review {face}", ("accept", "reject", "defer"))
            result = session.review(data["version"], face, outcome)
            print("DEV decision history:")
            for row in result["history"]:
                print(f"{row['time']} | rev {row['revision']} | {row['units']} {row['priority']} | "
                      f"{row['source']} suggested {row['suggested'] or 'none'} | "
                      f"{row['face']}: {row['outcome']} | {row['evidence']}")
            print(f"Print: BLOCKED - {result['blocked']}\nPrinter requests: {result['requests']}")
            if _choose("Next", ("again", "done")) == "done":
                return 0
    except ValueError as error:
        print(f"BLOCKED: {error}")
        return 2


def main() -> int:
    args = sys.argv[1:]
    if args == ["--prepare"]:
        with closing(Preparation()) as session:
            return prepare(session)
    if args not in ([], ["--scripted"], ["--ollama"]):
        print("BLOCKED: use no arguments, --prepare, --scripted or --ollama. No files.")
        return 2
    with closing(JobStore(Path(":memory:"))) as store:
        return rehearse(store, RecordingPrinter(), args[0][2:] if args else "manual")


if __name__ == "__main__":
    sys.exit(main())
