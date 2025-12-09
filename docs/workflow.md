# Referral Workflow Definition

## Referral fields

We will extract and manage these fields for each referral:

- patient_name (str)
- dob (date string, e.g., "1973-02-03")
- mrn (patient identifier string)
- referring_clinician (str)
- referring_org (str)
- target_department (one of: "Endocrinology", "Oncology", "Cardiology")
- reason_for_referral (str, free text)
- urgency (one of: "Routine", "Urgent", "Stat")
- created_date (ISO date string)

## Workflow states

A referral moves through these states:

1. `DRAFT`  
   - Created from raw text, not yet validated.

2. `VALIDATED`  
   - Parsed and passes basic field checks, but not yet sent to manager.

3. `NEEDS_MANAGER_REVIEW`  
   - Coordinator has submitted; manager must approve or reject.

4. `APPROVED`  
   - Manager has approved; safe to send to downstream queue.

5. `SENT_TO_QUEUE`  
   - Forwarded to downstream system (simulated in this prototype).

We will enforce:

- Coordinators: can create/edit DRAFT, submit to NEEDS_MANAGER_REVIEW.
- Managers: can move from NEEDS_MANAGER_REVIEW → APPROVED → SENT_TO_QUEUE.
