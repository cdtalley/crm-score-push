"""Local Salesforce-style CRM stand-in. Records every upsert and task write."""

from __future__ import annotations

import json
import threading
import uuid
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any


def _now() -> str:
    return datetime.now(UTC).isoformat().replace("+00:00", "Z")


@dataclass
class ContactRecord:
    Id: str
    External_Student_ID__c: str
    Churn_Risk_Score__c: float
    Risk_Band__c: str
    Outreach_Priority__c: int
    Model_Version__c: str
    Scored_At__c: str
    Top_Driver__c: str
    Batch_ID__c: str
    LastModifiedDate: str


@dataclass
class TaskRecord:
    Id: str
    Subject: str
    Status: str
    Priority: str
    ActivityDate: str
    WhoId: str
    Description: str
    CreatedDate: str
    Batch_ID__c: str


@dataclass
class WriteEvent:
    event_id: str
    op: str
    object: str
    record_id: str
    external_key: str | None
    at: str
    payload: dict[str, Any]


@dataclass
class SyntheticCRM:
    """In-memory CRM with optional JSON persistence. Thread-safe for tests."""

    path: Path | None = None
    contacts: dict[str, ContactRecord] = field(default_factory=dict)
    tasks: dict[str, TaskRecord] = field(default_factory=dict)
    events: list[WriteEvent] = field(default_factory=list)
    _by_external: dict[str, str] = field(default_factory=dict)
    _lock: threading.RLock = field(default_factory=threading.RLock, repr=False)

    def upsert_contact(self, payload: dict[str, Any]) -> dict[str, Any]:
        external = payload["External_Student_ID__c"]
        with self._lock:
            existing_id = self._by_external.get(external)
            created = existing_id is None
            record_id = existing_id or f"003{uuid.uuid4().hex[:15]}"
            record = ContactRecord(
                Id=record_id,
                External_Student_ID__c=external,
                Churn_Risk_Score__c=float(payload["Churn_Risk_Score__c"]),
                Risk_Band__c=payload["Risk_Band__c"],
                Outreach_Priority__c=int(payload["Outreach_Priority__c"]),
                Model_Version__c=payload["Model_Version__c"],
                Scored_At__c=payload["Scored_At__c"],
                Top_Driver__c=payload["Top_Driver__c"],
                Batch_ID__c=payload["Batch_ID__c"],
                LastModifiedDate=_now(),
            )
            self.contacts[record_id] = record
            self._by_external[external] = record_id
            self.events.append(
                WriteEvent(
                    event_id=str(uuid.uuid4()),
                    op="create" if created else "update",
                    object="Contact",
                    record_id=record_id,
                    external_key=external,
                    at=_now(),
                    payload=asdict(record),
                )
            )
            self._persist()
            return {"id": record_id, "created": created, "success": True}

    def create_task(self, payload: dict[str, Any]) -> dict[str, Any]:
        with self._lock:
            record_id = f"00T{uuid.uuid4().hex[:15]}"
            record = TaskRecord(
                Id=record_id,
                Subject=payload["Subject"],
                Status=payload.get("Status", "Not Started"),
                Priority=payload["Priority"],
                ActivityDate=payload["ActivityDate"],
                WhoId=payload["WhoId"],
                Description=payload.get("Description", ""),
                CreatedDate=_now(),
                Batch_ID__c=payload.get("Batch_ID__c", ""),
            )
            self.tasks[record_id] = record
            self.events.append(
                WriteEvent(
                    event_id=str(uuid.uuid4()),
                    op="create",
                    object="Task",
                    record_id=record_id,
                    external_key=None,
                    at=_now(),
                    payload=asdict(record),
                )
            )
            self._persist()
            return {"id": record_id, "created": True, "success": True}

    def get_contact_by_external(self, external_id: str) -> ContactRecord | None:
        with self._lock:
            rid = self._by_external.get(external_id)
            return self.contacts.get(rid) if rid else None

    def list_contacts(self) -> list[dict[str, Any]]:
        with self._lock:
            return [asdict(c) for c in sorted(self.contacts.values(), key=lambda c: c.Outreach_Priority__c)]

    def list_tasks(self) -> list[dict[str, Any]]:
        with self._lock:
            return [asdict(t) for t in self.tasks.values()]

    def list_events(self) -> list[dict[str, Any]]:
        with self._lock:
            return [asdict(e) for e in self.events]

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            return {
                "contacts": [asdict(c) for c in self.contacts.values()],
                "tasks": [asdict(t) for t in self.tasks.values()],
                "events": [asdict(e) for e in self.events],
                "n_contacts": len(self.contacts),
                "n_tasks": len(self.tasks),
                "n_events": len(self.events),
            }

    def _persist(self) -> None:
        if self.path is None:
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps(self.snapshot(), indent=2) + "\n", encoding="utf-8")

    @classmethod
    def load(cls, path: Path) -> SyntheticCRM:
        crm = cls(path=path)
        if not path.exists():
            return crm
        data = json.loads(path.read_text(encoding="utf-8"))
        for c in data.get("contacts", []):
            rec = ContactRecord(**c)
            crm.contacts[rec.Id] = rec
            crm._by_external[rec.External_Student_ID__c] = rec.Id
        for t in data.get("tasks", []):
            rec = TaskRecord(**t)
            crm.tasks[rec.Id] = rec
        for e in data.get("events", []):
            crm.events.append(WriteEvent(**e))
        return crm
