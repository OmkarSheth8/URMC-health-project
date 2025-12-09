"""
agents.validation

Simple governance / QA checks for a Referral object.

The validator currently returns a list of *issue codes* that the UI can
render as badges or rows in the “Validation Findings” panel.

Issue codes used:
- "missing_fields"    → one or more required fields are empty
- "invalid_department"→ target_department is not in the allowed list
- "invalid_urgency"   → urgency is present but not one of the allowed values
"""

from __future__ import annotations

from typing import List

from agents.models import Referral


# ---------------------------------------------------------------------------
# Configuration
# ---------------------------------------------------------------------------

# Fields that must be present for a minimally valid referral.
# NOTE: urgency is intentionally NOT required. It can be left blank.
REQUIRED_FIELDS = [
    "patient_name",
    "dob",
    "mrn",
    "target_department",
    "reason_for_referral",
]

# Departments we consider valid for this prototype.
# Stored in lowercase for normalization.
ALLOWED_DEPARTMENTS = {
    "endocrinology",
    "endocrinology clinic",
    "cardiology",
    "neurology",
    # add others here as the prototype grows
}

# Allowed urgency values. Urgency is optional; we only validate it if present.
ALLOWED_URGENCY = {"routine", "urgent", "stat"}


# Optional human-readable explanations, in case you want richer text later.
ISSUE_EXPLANATIONS = {
    "missing_fields": (
        "One or more required fields are missing "
        "(patient, DOB, MRN, department, or reason for referral)."
    ),
    "invalid_department": (
        "Target department is not recognised. Use a valid clinic (e.g. "
        "Endocrinology, Cardiology, Neurology)."
    ),
    "invalid_urgency": (
        "Urgency value is not valid. Allowed values are: routine, urgent, stat. "
        "You may also leave urgency blank if not yet decided."
    ),
}


# ---------------------------------------------------------------------------
# Core validation logic
# ---------------------------------------------------------------------------

def validate_referral(ref: Referral) -> List[str]:
    """
    Run basic governance checks on a Referral.

    Returns
    -------
    List[str]
        A list of issue codes, e.g. ["missing_fields", "invalid_department"].
        The UI currently just displays the codes, one per row.
    """
    issues: List[str] = []

    # 1) Required-field check (urgency is *not* required).
    missing = []
    for field_name in REQUIRED_FIELDS:
        value = getattr(ref, field_name, None)
        if value is None or (isinstance(value, str) and value.strip() == ""):
            missing.append(field_name)

    if missing:
        # For now we only emit a single code. If you later want details,
        # you can return (code, details) or expose `missing` separately.
        issues.append("missing_fields")

    # 2) Department validation.
    # Only validate if a department was extracted at all.
    if ref.target_department:
        dept_normalized = ref.target_department.strip().lower()
        if dept_normalized not in ALLOWED_DEPARTMENTS:
            issues.append("invalid_department")

    # 3) Urgency validation.
    # Urgency is OPTIONAL. We only flag if it is present AND invalid.
    if ref.urgency:
        urgency_normalized = ref.urgency.strip().lower()
        if urgency_normalized not in ALLOWED_URGENCY:
            issues.append("invalid_urgency")

    return issues


def explain_issues(issue_codes: List[str]) -> List[str]:
    """
    Optional helper: map issue codes to human-readable explanations.

    Not currently required by the UI, but handy if you want tooltips
    or a richer “What this means” panel.

    Example
    -------
    >>> explain_issues(["missing_fields", "invalid_urgency"])
    ['One or more required fields are missing (...).',
     'Urgency value is not valid. Allowed values are: routine, urgent, stat. ...']
    """
    explanations: List[str] = []
    for code in issue_codes:
        text = ISSUE_EXPLANATIONS.get(code)
        if text:
            explanations.append(text)
    return explanations
