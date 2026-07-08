"""The 5 LangGraph tools. Each tool mutates a shared `state["form_patch"]`
dict that the API layer returns to the frontend so Redux can merge it.
"""
from __future__ import annotations
import json
from datetime import datetime, timedelta
from typing import Optional
from langchain_core.tools import tool

from db import SessionLocal, HCP, Interaction

# Module-level scratchpad the graph writes into during a single turn.
# Reset at the start of every /api/chat call.
TURN: dict = {"form_patch": {}, "saved_id": None, "tool_calls": []}


def _record(name: str):
    TURN["tool_calls"].append(name)


# ---------------------------------------------------------------- Tool 1
@tool
def log_interaction(
    hcp_name: Optional[str] = None,
    interaction_date: Optional[str] = None,
    interaction_type: Optional[str] = None,
    sentiment: Optional[str] = None,
    materials_shared: Optional[str] = None,
    discussion_topic: Optional[str] = None,
    notes: Optional[str] = None,
) -> str:
    """Extract details from a natural-language description of an HCP
    interaction and fill the Log-Interaction form. Use this when the user is
    describing a NEW interaction. Pass any fields you can infer;
    leave others as null. `sentiment` should be one of Positive/Neutral/Negative.
    `interaction_date` should be ISO YYYY-MM-DD."""
    patch = {k: v for k, v in {
        "hcp_name": hcp_name,
        "interaction_date": interaction_date,
        "interaction_type": interaction_type,
        "sentiment": sentiment,
        "materials_shared": materials_shared,
        "discussion_topic": discussion_topic,
        "notes": notes,
    }.items() if v}
    TURN["form_patch"].update(patch)
    _record("log_interaction")
    return f"Form populated with: {json.dumps(patch)}"


# ---------------------------------------------------------------- Tool 2
@tool
def edit_interaction(field: str, value: str) -> str:
    """Update a single field on the form without touching the others.
    `field` must be one of: hcp_name, interaction_date, interaction_type,
    sentiment, materials_shared, discussion_topic, notes, followup_action,
    followup_date."""
    allowed = {"hcp_name", "interaction_date", "interaction_type", "sentiment",
               "materials_shared", "discussion_topic", "notes",
               "followup_action", "followup_date"}
    if field not in allowed:
        return f"Field '{field}' is not editable. Allowed: {sorted(allowed)}"
    TURN["form_patch"][field] = value
    _record("edit_interaction")
    return f"Updated {field} -> {value}"


# ---------------------------------------------------------------- Tool 3
@tool
def save_interaction(
    hcp_name: str,
    interaction_date: str = "",
    interaction_type: str = "",
    sentiment: str = "",
    materials_shared: str = "",
    discussion_topic: str = "",
    notes: str = "",
    followup_action: str = "",
    followup_date: str = "",
) -> str:
    """Persist the current interaction to the database. Call this only when
    the user explicitly asks to save/submit/log the interaction."""
    db = SessionLocal()
    try:
        row = Interaction(
            hcp_name=hcp_name,
            interaction_date=interaction_date,
            interaction_type=interaction_type,
            sentiment=sentiment,
            materials_shared=materials_shared,
            discussion_topic=discussion_topic,
            notes=notes,
            followup_action=followup_action,
            followup_date=followup_date,
        )
        db.add(row)
        db.commit()
        db.refresh(row)
        TURN["saved_id"] = row.id
        _record("save_interaction")
        return f"Interaction saved with id={row.id}"
    finally:
        db.close()


# ---------------------------------------------------------------- Tool 4
@tool
def search_hcp(query: str) -> str:
    """Fuzzy-search the HCP directory by (partial) name or specialty.
    Returns up to 5 matches. Use before `log_interaction` when the user gives
    a first name only or a specialty."""
    db = SessionLocal()
    try:
        q = f"%{query.lower()}%"
        rows = (db.query(HCP)
                  .filter((HCP.name.ilike(q)) | (HCP.specialty.ilike(q)))
                  .limit(5).all())
        _record("search_hcp")
        if not rows:
            return "No HCPs found."
        return json.dumps([
            {"name": r.name, "specialty": r.specialty, "institution": r.institution}
            for r in rows
        ])
    finally:
        db.close()


# ---------------------------------------------------------------- Tool 5
@tool
def suggest_followup(sentiment: str, discussion_topic: str = "") -> str:
    """Suggest a follow-up action and follow-up date based on sentiment and
    the discussion topic. Auto-populates followup_action + followup_date on
    the form."""
    sentiment = (sentiment or "").lower()
    if "neg" in sentiment:
        action, days = "Schedule a courtesy call to address concerns", 3
    elif "pos" in sentiment:
        action, days = "Send clinical study materials and schedule follow-up meeting", 14
    else:
        action, days = "Send follow-up email with additional resources", 7
    if discussion_topic:
        action += f" regarding {discussion_topic}"
    date = (datetime.utcnow() + timedelta(days=days)).strftime("%Y-%m-%d")
    TURN["form_patch"]["followup_action"] = action
    TURN["form_patch"]["followup_date"] = date
    _record("suggest_followup")
    return f"Suggested follow-up: {action} on {date}"


ALL_TOOLS = [log_interaction, edit_interaction, save_interaction,
             search_hcp, suggest_followup]
