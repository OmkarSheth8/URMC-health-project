# governance/logging.py
from typing import Dict, Any
from sqlalchemy.orm import Session

from agents.models import Referral
from .models import ReferralRecord, GovernanceEvent


def persist_referral(session: Session, referral: Referral) -> int:
    """Save Referral into DB and return its ID."""
    data = referral.model_dump()

    record = ReferralRecord(
        patient_name=data.get("patient_name"),
        dob=data.get("dob"),
        mrn=data.get("mrn"),
        referring_clinician=data.get("referring_clinician"),
        referring_org=data.get("referring_org"),
        target_department=data.get("target_department"),
        reason_for_referral=data.get("reason_for_referral"),
        urgency=data.get("urgency"),
        created_date=data.get("created_date"),
        state=data.get("state") or "DRAFT",
        raw_text=data.get("raw_text") or "",
    )

    session.add(record)
    session.commit()
    session.refresh(record)

    return record.id


def log_event(
    session: Session,
    referral_id: int,
    actor_role: str,
    action: str,
    details: Dict[str, Any] | None = None,
) -> None:
    event = GovernanceEvent(
        referral_id=referral_id,
        actor_role=actor_role,
        action=action,
        details=details or {},
    )
    session.add(event)
    session.commit()
