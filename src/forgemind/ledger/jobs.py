"""M0-05: trusted local storage for synthetic jobs and DEV decisions."""
import hashlib
import json
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from forgemind.core.jobs import Artifact, Revision, Stale


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _encode(event: dict) -> str:
    return json.dumps(event, sort_keys=True, separators=(",", ":"), allow_nan=False)


def _digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class JobStore:
    """Use one connection per service worker. Never expose this API to a model."""

    def __init__(self, path: Path):
        self._db = sqlite3.connect(path)
        self._db.executescript("""
            PRAGMA foreign_keys = ON;
            CREATE TABLE IF NOT EXISTS blobs (
                digest TEXT PRIMARY KEY, content BLOB NOT NULL
            );
            CREATE TABLE IF NOT EXISTS revisions (
                job TEXT NOT NULL, number INTEGER NOT NULL, objective TEXT NOT NULL,
                digest TEXT NOT NULL REFERENCES blobs, units TEXT NOT NULL,
                actor TEXT NOT NULL, time TEXT NOT NULL, PRIMARY KEY(job, number)
            );
            CREATE TABLE IF NOT EXISTS artifacts (
                job TEXT NOT NULL, number INTEGER NOT NULL, kind TEXT NOT NULL,
                digest TEXT NOT NULL REFERENCES blobs, parent TEXT NOT NULL REFERENCES blobs,
                PRIMARY KEY(job, number, kind, digest, parent),
                FOREIGN KEY(job, number) REFERENCES revisions
            );
            CREATE TABLE IF NOT EXISTS decisions (
                seq INTEGER PRIMARY KEY, job TEXT NOT NULL, number INTEGER NOT NULL,
                event TEXT NOT NULL, digest TEXT NOT NULL,
                FOREIGN KEY(job, number) REFERENCES revisions
            );
            CREATE INDEX IF NOT EXISTS history ON decisions(job, seq);
            CREATE TRIGGER IF NOT EXISTS no_decision_update BEFORE UPDATE ON decisions
                BEGIN SELECT RAISE(ABORT, 'append-only decisions'); END;
            CREATE TRIGGER IF NOT EXISTS no_decision_delete BEFORE DELETE ON decisions
                BEGIN SELECT RAISE(ABORT, 'append-only decisions'); END;
        """)

    def close(self) -> None:
        self._db.close()

    def _read(self, digest: str) -> bytes:
        row = self._db.execute("SELECT content FROM blobs WHERE digest=?", (digest,)).fetchone()
        if row is None or _digest(row[0]) != digest:
            raise ValueError("missing or corrupt evidence")
        return row[0]

    def _save(self, data: bytes) -> str:
        if not isinstance(data, bytes) or not data:
            raise ValueError("nonempty evidence bytes required")
        digest = _digest(data)
        self._db.execute("INSERT INTO blobs VALUES (?,?) ON CONFLICT(digest) DO NOTHING",
                         (digest, data))
        self._read(digest)
        return digest

    def _insert(self, revision: Revision) -> Revision:
        self._db.execute("""INSERT INTO revisions VALUES
                         (:job,:number,:objective,:digest,:units,:actor,:time)""",
                         vars(revision))
        return revision

    def begin(self, job: str, objective: str, data: bytes, actor: str) -> Revision:
        if not job or not objective or not actor:
            raise ValueError("job, objective and actor required")
        with self._db:
            return self._insert(Revision(job, 1, objective, self._save(data),
                                         "UNKNOWN", actor, _now()))

    def current(self, job: str) -> Revision:
        row = self._db.execute("""SELECT * FROM revisions WHERE job=?
                                ORDER BY number DESC LIMIT 1""", (job,)).fetchone()
        if row is None:
            raise LookupError("unknown job")
        return Revision(*row)

    def _check(self, revision: Revision) -> None:
        if self.current(revision.job) != revision:
            raise Stale("revision is not current")

    def original(self, revision: Revision) -> bytes:
        row = self._db.execute("SELECT * FROM revisions WHERE job=? AND number=?",
                               (revision.job, revision.number)).fetchone()
        if row is None or Revision(*row) != revision:
            raise LookupError("unknown revision")
        return self._read(revision.digest)

    def set_units(self, revision: Revision, units: str, actor: str) -> Revision:
        if units not in ("mm", "in"):
            raise ValueError("explicit mm or in required")
        with self._db:
            # Acquire the writer lock before checking the reviewed revision.
            self._db.execute("BEGIN IMMEDIATE")
            self._check(revision)
            self.original(revision)
            self._record(revision, actor, "units", revision.digest, units, None)
            return self._insert(Revision(revision.job, revision.number + 1,
                                         revision.objective, revision.digest, units, actor, _now()))

    def _link(self, revision: Revision, kind: str, data: bytes, parent: str) -> Artifact:
        digest = self._save(data)
        self._db.execute("""INSERT INTO artifacts VALUES (?,?,?,?,?)
                          ON CONFLICT DO NOTHING""",
                         (revision.job, revision.number, kind, digest, parent))
        return Artifact(revision, kind, digest, parent)

    def report(self, revision: Revision, data: bytes) -> Artifact:
        with self._db:
            self._db.execute("BEGIN IMMEDIATE")
            self._check(revision)
            if revision.units == "UNKNOWN":
                raise ValueError("units required")
            self.original(revision)
            return self._link(revision, "report", data, revision.digest)

    def draft(self, report: Artifact, data: bytes) -> Artifact:
        if report.kind != "report":
            raise ValueError("report required")
        with self._db:
            self._db.execute("BEGIN IMMEDIATE")
            self.current_bytes(report)
            return self._link(report.revision, "draft", data, report.digest)

    def history_bytes(self, artifact: Artifact) -> bytes:
        rev = artifact.revision
        row = self._db.execute("""SELECT 1 FROM artifacts WHERE job=? AND number=?
                                AND kind=? AND digest=? AND parent=?""",
                               (rev.job, rev.number, artifact.kind, artifact.digest,
                                artifact.parent)).fetchone()
        if row is None:
            raise LookupError("unknown artifact link")
        if artifact.kind == "draft":
            self.history_bytes(Artifact(rev, "report", artifact.parent, rev.digest))
        elif artifact.kind == "report" and artifact.parent == rev.digest:
            self.original(rev)
        else:
            raise LookupError("invalid artifact dependency")
        return self._read(artifact.digest)

    def current_bytes(self, artifact: Artifact) -> bytes:
        self._check(artifact.revision)
        return self.history_bytes(artifact)

    def review(self, draft: Artifact, actor: str, outcome: str,
               rationale: Optional[str] = None) -> None:
        if draft.kind != "draft" or outcome not in ("accept", "edit", "reject", "defer"):
            raise ValueError("draft and DEV review outcome required")
        with self._db:
            self._db.execute("BEGIN IMMEDIATE")
            self.current_bytes(draft)
            self._record(draft.revision, actor, "orientation", draft.digest, outcome, rationale)

    def _head(self, job: str) -> Optional[str]:
        row = self._db.execute("""SELECT digest FROM decisions WHERE job=?
                                ORDER BY seq DESC LIMIT 1""", (job,)).fetchone()
        return row[0] if row else None

    def _record(self, revision: Revision, actor: str, action: str, evidence: str,
                outcome: str, rationale: Optional[str]) -> None:
        if not actor:
            raise ValueError("actor required")
        event = _encode(dict(label="DEV", job=revision.job, revision=revision.number,
                             time=_now(), actor=actor, action=action, evidence=evidence,
                             outcome=outcome, rationale=rationale, previous=self._head(revision.job)))
        self._db.execute("INSERT INTO decisions(job,number,event,digest) VALUES (?,?,?,?)",
                         (revision.job, revision.number, event, _digest(event.encode())))

    def audit(self, job: str) -> list[dict]:
        rows = self._db.execute("SELECT event FROM decisions WHERE job=? ORDER BY seq", (job,))
        return [json.loads(row[0]) for row in rows]

    def verify_copy(self, job: str, events: list[dict]) -> bool:
        self.current(job)
        previous = None
        for event in events:
            if not isinstance(event, dict) or event.get("previous") != previous:
                return False
            previous = _digest(_encode(event).encode())
        return previous == self._head(job)
