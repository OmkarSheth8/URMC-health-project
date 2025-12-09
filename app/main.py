# app/main.py

import os
import sys
import json
from datetime import datetime

import streamlit as st

# -------------------------------------------------------------------
# Ensure project root is on sys.path so "agents" can be imported
# -------------------------------------------------------------------
ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from agents.extractor import extract_referral_fields
from agents.models import Referral
from agents.validation import validate_referral


# -------------------------------------------------------------------
# Demo users (simple in-memory auth for prototype)
# -------------------------------------------------------------------
DEMO_USERS = {
    "coordinator": {
        "password": "urmc-demo",
        "role": "Referral Coordinator",
    },
    "provider": {
        "password": "urmc-demo",
        "role": "Ordering Provider",
    },
    "reviewer": {
        "password": "urmc-demo",
        "role": "Specialty Reviewer",
    },
    "medical_director": {
        "password": "urmc-demo",
        "role": "Medical Director",
    },
}


# -------------------------------------------------------------------
# Small helpers
# -------------------------------------------------------------------
def format_date(date_str: str) -> str:
    """Best-effort human formatting for dates like 02/03/1973."""
    if not date_str:
        return ""
    for fmt in ("%m/%d/%Y", "%m-%d-%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(date_str, fmt).strftime("%b %d, %Y")
        except ValueError:
            continue
    return date_str  # fallback


def safe_get(d: dict, key: str, default: str = "") -> str:
    if not isinstance(d, dict):
        return default
    value = d.get(key, default)
    return "" if value is None else str(value)


def ensure_session_defaults():
    if "auth" not in st.session_state:
        st.session_state.auth = {
            "is_authenticated": False,
            "username": None,
            "role": None,
        }


# -------------------------------------------------------------------
# Authentication UI
# -------------------------------------------------------------------
def show_login():
    """Render login screen. Returns True if authenticated, else False."""
    ensure_session_defaults()

    if st.session_state.auth["is_authenticated"]:
        return True

    st.title("URMC Referral & Governance Prototype")

    st.markdown(
        """
#### Demo login

Use one of the following demo accounts:

- **Referral Coordinator** – `coordinator / urmc-demo`  
- **Ordering Provider** – `provider / urmc-demo`  
- **Specialty Reviewer** – `reviewer / urmc-demo`  
- **Medical Director** – `medical_director / urmc-demo`
        """
    )

    col_left, col_right, col_spacer = st.columns([1, 1, 2])

    with col_left:
        st.subheader("Sign in")

        username = st.text_input("Username", key="login_username")
        password = st.text_input("Password", type="password", key="login_password")
        login_btn = st.button("Log in", type="primary")

        if login_btn:
            user = DEMO_USERS.get(username)
            if user and password == user["password"]:
                st.session_state.auth = {
                    "is_authenticated": True,
                    "username": username,
                    "role": user["role"],
                }
                st.success(f"Logged in as {user['role']}")
                # st.experimental_rerun() # experimental_rerun does not exist
            else:
                st.rerun()


    with col_right:
        st.subheader("What this prototype shows")
        st.markdown(
            """
- Intake of a **free-text referral note**
- Conversion into a **structured referral object**
- Automated **governance / validation checks**
- Views tailored for different roles (coordinator, provider, reviewer, director)
            """
        )

    return False


# -------------------------------------------------------------------
# Role-specific framing
# -------------------------------------------------------------------
def role_intro(role: str):
    if role == "Referral Coordinator":
        st.markdown(
            """
**You are logged in as Referral Coordinator.**

Focus for this view:

- Make sure required fields are present before routing  
- Confirm target department and urgency look correct  
- Use validation findings as a checklist before you move the referral forward
            """
        )
    elif role == "Ordering Provider":
        st.markdown(
            """
**You are logged in as Ordering Provider.**

Focus for this view:

- Check that your note has been summarized correctly  
- Confirm the clinical question and target service are accurate  
- Use validation messages as gentle prompts to complete missing details
            """
        )
    elif role == "Specialty Reviewer":
        st.markdown(
            """
**You are logged in as Specialty Reviewer.**

Focus for this view:

- Quickly see the **reason for referral**, past treatment attempts, and urgency  
- Spot missing data that would delay scheduling or triage  
- Use the structured object to plug into existing triage pathways
            """
        )
    elif role == "Medical Director":
        st.markdown(
            """
**You are logged in as Medical Director.**

Focus for this view:

- How governance rules catch incomplete or misrouted referrals  
- Where automation can reduce back-and-forth between services  
- How this object could feed downstream analytics and process monitoring
            """
        )
    else:
        st.markdown(f"Logged in as **{role}**.")


# -------------------------------------------------------------------
# UI components
# -------------------------------------------------------------------
def show_header(role: str):
    st.title("URMC Referral & Governance Prototype")

    st.markdown(
        """
This prototype shows how an **unstructured referral note** can be turned into a
**structured referral object** with automated governance checks.
        """
    )

    role_intro(role)


def show_sidebar(role: str):
    st.sidebar.title("Session")

    st.sidebar.write(f"**User role:** {role}")
    if st.sidebar.button("Log out"):
        st.session_state.auth = {
            "is_authenticated": False,
            "username": None,
            "role": None,
        }
        st.rerun()


    st.sidebar.markdown("---")
    st.sidebar.markdown(
        """
**How to demo this:**

1. Paste a real referral note or use the sample.  
2. Click **Create draft referral**.  
3. Walk through the **Referral Summary** and **Validation Findings**.
        """
    )


def render_referral_card(ref: dict):
    """Pretty referral summary card."""
    st.subheader("Referral Summary")

    if not ref:
        st.info("No structured data extracted yet.")
        return

    patient_name = safe_get(ref, "patient_name")
    dob = format_date(safe_get(ref, "dob"))
    mrn = safe_get(ref, "mrn")
    clinician = safe_get(ref, "referring_clinician")
    org = safe_get(ref, "referring_org") or safe_get(ref, "referring_unit")
    target_dept = safe_get(ref, "target_department")
    reason = safe_get(ref, "reason_for_referral")
    urgency = safe_get(ref, "urgency")
    created = safe_get(ref, "created_date")

    with st.container():
        st.markdown(
            f"""
**Patient:** {patient_name or "—"}  
**DOB:** {dob or "—"}  
**MRN:** {mrn or "—"}

**Referring Clinician:** {clinician or "—"}  
**Referring Org / Unit:** {org or "—"}  

**Target Department:** {target_dept or "—"}  
**Reason for Referral:** {reason or "—"}  
**Urgency:** {urgency or "—"}  

**Referral Status:** {safe_get(ref, "state", "DRAFT")}  
**Created:** {created or "Generated in prototype"}  
            """
        )


def render_validation_findings(issues):
    """Human-readable validation section."""
    st.subheader("Validation Findings")

    if not issues:
        st.success("No validation issues found. This referral is ready for routing.")
        return

    for issue in issues:
        if isinstance(issue, str):
            st.error(issue)
            continue

        if isinstance(issue, dict):
            if "missing_fields" in issue:
                missing = issue["missing_fields"]
                if isinstance(missing, (list, tuple)):
                    missing = ", ".join(missing)
                st.error(f"Missing required fields: {missing}")

            if "invalid_department" in issue:
                dept = issue["invalid_department"]
                st.error(f"Target department not recognized or not routable: {dept}")

            if "invalid_urgency" in issue:
                st.error("Urgency value is invalid or not allowed for this workflow.")

            if "warning" in issue:
                st.warning(str(issue["warning"]))

            if "info" in issue:
                st.info(str(issue["info"]))


def render_debug_sections(ref_dict, raw_json_str, extractor_error):
    """Optional expanders for Omkar / technical viewers."""
    with st.expander("Technical view – raw referral JSON", expanded=False):
        if raw_json_str:
            st.code(raw_json_str, language="json")
        else:
            st.write("{}")

    if extractor_error:
        with st.expander("Technical view – LLM / extraction error details", expanded=False):
            st.error(extractor_error)


# -------------------------------------------------------------------
# Main app
# -------------------------------------------------------------------
def main():
    st.set_page_config(page_title="URMC Referral Prototype", layout="wide")

    # Step 1: login
    if not show_login():
        return

    role = st.session_state.auth["role"]

    # Step 2: main UI
    show_header(role)
    show_sidebar(role)

    default_note = """Dear Endocrinology team,

I am referring Ms. Jane Doe, DOB 02/03/1973, MRN 123456, for poorly controlled Type 2 diabetes.
Despite metformin and lifestyle modification, A1c remains above target.
Please evaluate for therapy escalation.

Sincerely,
Dr. Smith
Strong Internal Medicine"""

    col_left, col_right = st.columns([1, 1])

    with col_left:
        st.subheader("Referral Intake")
        referral_text = st.text_area(
            "Original referral note",
            height=300,
            value=default_note,
        )

        run_extraction = st.button("Create draft referral", type="primary")

    with col_right:
        summary_placeholder = st.empty()
        validation_placeholder = st.empty()
        debug_placeholder = st.empty()

    if not run_extraction:
        return

    # Step 3: extraction + validation
    with st.spinner("Extracting referral fields and applying governance rules..."):
        json_str, llm_error = extract_referral_fields(referral_text)

        ref_obj = {}
        if json_str:
            try:
                ref_obj = json.loads(json_str)
            except Exception:
                ref_obj = {}

        referral_model = None
        try:
            referral_model = Referral(**ref_obj)
        except Exception:
            referral_model = None

        try:
            issues = validate_referral(referral_model or ref_obj)
        except Exception as e:
            issues = [f"Validation logic failed: {e}"]

    # Step 4: right-hand pane
    with col_right:
        with summary_placeholder.container():
            render_referral_card(ref_obj)

        with validation_placeholder.container():
            render_validation_findings(issues)

        # Debug expanders always collapsed; only you will open them during a tech deep-dive.
        with debug_placeholder.container():
            render_debug_sections(ref_obj, json_str, llm_error)


if __name__ == "__main__":
    main()
