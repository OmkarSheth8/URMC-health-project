from typing import Optional, Literal
from pydantic import BaseModel, Field


ReferralState = Literal[
    "DRAFT",
    "VALIDATED",
    "NEEDS_MANAGER_REVIEW",
    "APPROVED",
    "SENT_TO_QUEUE",
]


class Referral(BaseModel):
    patient_name: Optional[str] = None
    dob: Optional[str] = None          # keep strings for now
    mrn: Optional[str] = None
    referring_clinician: Optional[str] = None
    referring_org: Optional[str] = None
    target_department: Optional[str] = None
    reason_for_referral: Optional[str] = None
    urgency: Optional[str] = None
    created_date: Optional[str] = None

    state: ReferralState = Field(default="DRAFT")
    raw_text: str
