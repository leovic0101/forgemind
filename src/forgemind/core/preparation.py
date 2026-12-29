"""Shared synthetic preparation; no file, machine or dispatch input."""
import json
from dataclasses import asdict
from pathlib import Path
from typing import Optional

from forgemind.agent import bracket as agent
from forgemind.core.jobs import Artifact, Revision, Stale
from forgemind.guardian.refusal import Guardian, RecordingPrinter
from forgemind.ledger.jobs import JobStore
from forgemind.print.bracket import BRACKET, orientations


JOB = "synthetic-bracket"
ACTOR = "dev-operator"
OBJECTIVE = "Compare three orientations of a built-in synthetic L bracket."


def encode(record: dict) -> bytes:
    return json.dumps(record, sort_keys=True, allow_nan=False).encode()


def begin(store: JobStore, objective: str) -> Revision:
    source = encode({"shape": "synthetic-L-v1", "dimensions": asdict(BRACKET)})
    return store.begin(JOB, objective, source, ACTOR)


def compare(store: JobStore, previous: Revision, units: str) -> tuple[Artifact, list[dict]]:
    poses = orientations(units)
    revision = store.set_units(previous, units, ACTOR)
    report = store.report(revision, encode({"fit": "UNKNOWN", "poses": [asdict(p) for p in poses]}))
    return report, json.loads(store.current_bytes(report))["poses"]


def measurements(poses: list[dict]) -> dict:
    return {p["name"]: {key: p[key] for key in agent.FIELDS} for p in poses}


def _advice(poses: list[dict], priority: str, mode: str) -> dict:
    area = max(poses, key=lambda p: (p["contact_mm2"], -p["extents_mm"][2]))
    short = min(poses, key=lambda p: (p["extents_mm"][2], -p["contact_mm2"]))
    facts = (f"{area['name'].capitalize()} has the most ideal contact "
             f"({area['contact_mm2']:.10g} mm², Z {area['extents_mm'][2]:.10g} mm). "
             f"{short['name'].capitalize()} is shortest "
             f"(Z {short['extents_mm'][2]:.10g} mm, {short['contact_mm2']:.10g} mm² contact). "
             "These measurements do not establish adhesion or fit.")
    advice = {"face": None, "source": "Manual", "explanation": facts}
    if mode == "manual":
        return advice
    if mode == "ollama":
        advice.update(source=f"{agent.MODEL} · UNQUALIFIED · AI-generated and unverified",
                      digest=agent.DIGEST, destination=f"127.0.0.1:{agent.PORT}",
                      categories=["candidate_id", *agent.FIELDS],
                      think="low", temperature=1.0, num_ctx=4096, num_predict=512)
    else:
        advice.update(source="Scripted stand-in (not AI)")
    winner, key = (area, "contact_mm2") if priority == "contact" else (short, "extents_mm")
    try:
        suggestion = agent.suggest(measurements(poses), mode, priority=priority)
        if suggestion.candidate_id != winner["name"] or key not in suggestion.report_keys:
            raise agent.SuggestionError("Choice or citation conflicts with the priority")
    except agent.SuggestionError as exc:
        advice.update(explanation=f"Suggestion withheld: {exc}. Review manually. {facts}")
    else:
        advice.update(face=winner["name"], citations=list(suggestion.report_keys))
    return advice


class Preparation:
    """One operator, one serialized session, no durable state."""

    def __init__(self) -> None:
        self.store = JobStore(Path(":memory:"))
        self.printer = RecordingPrinter()
        self.guardian = Guardian(self.printer)
        self.version = 0
        self.report: Optional[Artifact] = None
        self.poses: list[dict] = []
        self.advice: dict = {}
        self.priority = self.mode = ""
        self.pending = False
        self.history: list[dict] = []

    def close(self) -> None:
        self.store.close()

    def _check(self, version: int) -> None:
        if type(version) is not int or version != self.version:
            raise Stale("Refresh the comparison before continuing.")

    def prepare(self, version: int, units: str, priority: str, mode: str, local: bool) -> dict:
        self._check(version)
        if (units not in ("mm", "in") or priority not in ("contact", "height")
                or mode not in ("manual", "scripted", "ollama") or local is not (mode == "ollama")):
            raise ValueError("Explicit units, priority, source and matching local checks required.")
        previous = self.report.revision if self.report else begin(self.store, OBJECTIVE)
        self.report, self.poses = compare(self.store, previous, units)
        self.priority, self.mode = priority, mode
        self.advice = _advice(self.poses, priority, mode)
        self.pending = True
        self.version += 1
        return self.state()

    def review(self, version: int, face: str, outcome: str) -> dict:
        self._check(version)
        if not self.pending or self.report is None:
            raise Stale("A new comparison is required.")
        pose = next((p for p in self.poses if p["name"] == face), None)
        if pose is None or outcome not in ("accept", "reject", "defer"):
            raise ValueError("Choose a face and an explicit review outcome.")
        draft = self.store.draft(self.report, encode({
            "report": self.report.digest, "pose": pose, "priority": self.priority,
            "advice": self.advice,
        }))
        self.store.review(draft, ACTOR, outcome)
        event = self.store.audit(JOB)[-1]
        self.history.append(dict(event, face=face, units=self.report.revision.units,
                                 priority=self.priority, source=self.advice["source"],
                                 suggested=self.advice["face"], advice=self.advice))
        self.pending = False
        self.version += 1
        return self.state()

    def state(self) -> dict:
        refusal = self.guardian.propose("print")
        if refusal.error != "BLOCKED" or self.printer.requests:
            raise RuntimeError("DEV printer refusal invariant failed")
        return dict(version=self.version, priority=self.priority, mode=self.mode,
                    units=self.report.revision.units if self.report else "",
                    poses=self.poses, pending=self.pending, advice=self.advice,
                    fit="UNKNOWN", blocked=", ".join(refusal.reasons),
                    requests=len(self.printer.requests), history=self.history.copy())
