# governance/models.py
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, JSON
from db.base import Base


class ReferralRecord(Base):
    __tablename__ = "referrals"

    id = Column(Integer, primary_key=True, index=True)
    patient_name = Column(String, nullable=True)
    dob = Column(String, nullable=True)
    mrn = Column(String, nullable=True)
    referring_clinician = Column(String, nullable=True)
    referring_org = Column(String, nullable=True)
    target_department = Column(String, nullable=True)
    reason_for_referral = Column(Text, nullable=True)
    urgency = Column(String, nullable=True)
    created_date = Column(String, nullable=True)
    state = Column(String, nullable=False, default="DRAFT")

    raw_text = Column(Text, nullable=False)


class GovernanceEvent(Base):
    __tablename__ = "governance_events"

    id = Column(Integer, primary_key=True, index=True)
    referral_id = Column(Integer, index=True)
    actor_role = Column(String, nullable=False)     # e.g. Coordinator / Manager
    action = Column(String, nullable=False)         # e.g. CREATE_DRAFT
    details = Column(JSON, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)
