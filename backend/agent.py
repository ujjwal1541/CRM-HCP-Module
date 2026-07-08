"""LangGraph ReAct agent bound to Groq's gemma2-9b-it with our 5 tools."""
import os
import re
from datetime import date, datetime, timedelta

from langgraph.prebuilt import create_react_agent
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage

try:
    from langchain_nvidia_ai_endpoints import ChatNVIDIA
except Exception:  # pragma: no cover
    ChatNVIDIA = None

try:
    from langchain_groq import ChatGroq
except Exception:  # pragma: no cover
    ChatGroq = None

from db import SessionLocal, Interaction
from tools import ALL_TOOLS, TURN

SYSTEM_PROMPT = """You are the AI assistant inside a life-sciences CRM.
You help a field representative log interactions with Healthcare Professionals (HCPs).

You cannot type into the form directly — you MUST call tools to change the form:
 - `log_interaction`  : parse a natural-language description into form fields (new entry)
 - `edit_interaction` : change ONE specific field without touching others
 - `search_hcp`       : look up an HCP by partial name / specialty
 - `suggest_followup` : propose a follow-up action + date
 - `save_interaction` : persist the current form (only when user says save/submit/log it)

Rules:
- Always prefer calling a tool over answering in prose when the user's intent is to change or save the form.
- Infer sentiment as Positive / Neutral / Negative.
- Use ISO dates (YYYY-MM-DD). "Today" = the current date the user mentions or infer today's date.
- Keep chat replies short and friendly (1–2 sentences) — the form update is the primary output.
"""


def build_agent():
    nvidia_key = os.getenv("NVIDIA_API_KEY")
    if nvidia_key and ChatNVIDIA is not None:
        try:
            model = ChatNVIDIA(
                model=os.getenv("NVIDIA_MODEL", "nvidia/llama-3.1-nemotron-70b-instruct"),
                api_key=nvidia_key,
                temperature=0.2,
            )
            return create_react_agent(model, ALL_TOOLS)
        except Exception:
            pass

    groq_key = os.getenv("GROQ_API_KEY")
    if groq_key and ChatGroq is not None:
        try:
            model = ChatGroq(
                model=os.getenv("GROQ_MODEL", "gemma2-9b-it"),
                api_key=groq_key,
                temperature=0.2,
            )
            return create_react_agent(model, ALL_TOOLS)
        except Exception:
            pass

    return None


_agent = None
def get_agent():
    global _agent
    if _agent is None:
        _agent = build_agent()
    return _agent


def _fallback_run_turn(user_message: str, current_form: dict):
    text = (user_message or "").strip()
    lower = text.lower()

    def normalize_date(value: str):
        value = (value or "").strip()
        if not value:
            return ""
        if value.lower() in {"today", "tomorrow"}:
            if value.lower() == "today":
                return date.today().strftime("%Y-%m-%d")
            return (date.today() + timedelta(days=1)).strftime("%Y-%m-%d")

        try:
            return datetime.strptime(value, "%Y-%m-%d").strftime("%Y-%m-%d")
        except ValueError:
            pass

        match = re.search(r"(\d{1,2})\s+(jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|jul(?:y)?|aug(?:ust)?|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\s+(\d{4})", value, re.I)
        if match:
            month_map = {
                "jan": 1, "january": 1, "feb": 2, "february": 2, "mar": 3, "march": 3,
                "apr": 4, "april": 4, "may": 5, "jun": 6, "june": 6, "jul": 7, "july": 7,
                "aug": 8, "august": 8, "sep": 9, "sept": 9, "september": 9, "oct": 10, "october": 10,
                "nov": 11, "november": 11, "dec": 12, "december": 12,
            }
            month = month_map.get(match.group(2).lower())
            if month is None:
                return ""
            return f"{int(match.group(3))}-{month:02d}-{int(match.group(1)):02d}"
        return ""

    if any(k in lower for k in ["save", "submit", "log it", "record it"]):
        db = SessionLocal()
        try:
            row = Interaction(
                hcp_name=current_form.get("hcp_name") or "",
                interaction_date=current_form.get("interaction_date") or "",
                interaction_type=current_form.get("interaction_type") or "",
                sentiment=current_form.get("sentiment") or "",
                materials_shared=current_form.get("materials_shared") or "",
                discussion_topic=current_form.get("discussion_topic") or "",
                notes=current_form.get("notes") or "",
                followup_action=current_form.get("followup_action") or "",
                followup_date=current_form.get("followup_date") or "",
            )
            db.add(row)
            db.commit()
            db.refresh(row)
            TURN["saved_id"] = row.id
            TURN["tool_calls"].append("save_interaction")
            return "Interaction saved locally.", {}, ["save_interaction"], row.id
        finally:
            db.close()

    patch = {}

    hcp_match = re.search(r"\b(?:dr\.?|doctor)\s+([a-z]+(?:\s+[a-z]+)?)", text, re.I)
    if hcp_match:
        hcp_name = hcp_match.group(1).strip().title()
        hcp_name = re.sub(r"\b(on|at|for|with|and|the|was|we|she|i)\b$", "", hcp_name, flags=re.I).strip()
        if hcp_name:
            patch["hcp_name"] = f"Dr. {hcp_name}"

    date_matches = re.findall(
        r"\b(\d{4}-\d{2}-\d{2}|\d{1,2}\s+(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|jul(?:y)?|aug(?:ust)?|sep(?:t(?:ember)?)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\s+\d{4})\b",
        text,
        re.I,
    )
    normalized_dates = [normalize_date(d) for d in date_matches]
    normalized_dates = [d for d in normalized_dates if d]
    if normalized_dates:
        patch["interaction_date"] = normalized_dates[0]
        if ("follow up" in lower or "follow-up" in lower or "followup" in lower) and len(normalized_dates) > 1:
            patch["followup_date"] = normalized_dates[-1]
        elif ("follow up" in lower or "follow-up" in lower or "followup" in lower) and len(normalized_dates) == 1:
            patch["followup_date"] = normalized_dates[0]

    if "in-person" in lower or "in person" in lower or "face to face" in lower:
        patch["interaction_type"] = "In-person Visit"
    elif "phone" in lower:
        patch["interaction_type"] = "Phone Call"
    elif "video" in lower:
        patch["interaction_type"] = "Video Call"
    elif "email" in lower:
        patch["interaction_type"] = "Email"

    for word in ["positive", "neutral", "negative"]:
        if word in lower:
            patch["sentiment"] = word.title()
            break

    if "brochure" in lower or "leaflet" in lower or "material" in lower:
        patch["materials_shared"] = "product brochure"

    topic_match = re.search(r"discuss(?:ed|ing)?(?:\s+about)?\s+(.+?)(?:\.|,|$)", text, re.I)
    if topic_match:
        topic = topic_match.group(1).strip().lower()
        if topic:
            patch["discussion_topic"] = topic
    elif "diabetes" in lower:
        patch["discussion_topic"] = "diabetes treatment"

    if "follow up" in lower or "follow-up" in lower or "followup" in lower:
        if not patch.get("followup_date") and normalized_dates:
            patch["followup_date"] = normalized_dates[-1]
        sentiment = (current_form.get("sentiment") or patch.get("sentiment") or "Neutral").strip() or "Neutral"
        if "negative" in sentiment.lower():
            action, days = "Schedule a courtesy call to address concerns", 3
        elif "positive" in sentiment.lower():
            action, days = "Send clinical study materials and schedule follow-up meeting", 14
        else:
            action, days = "Send follow-up email with additional resources", 7
        patch["followup_action"] = action

    if not patch:
        TURN["tool_calls"].append("log_interaction")
        return "I’ve noted the request and prepared the form for updates.", {}, ["log_interaction"], None

    TURN["form_patch"].update(patch)
    TURN["tool_calls"].append("log_interaction")
    return "Captured the interaction details.", dict(TURN["form_patch"]), ["log_interaction"], None


def run_turn(user_message: str, current_form: dict, history: list[dict]):
    """Run one turn. Returns (reply_text, form_patch, tool_calls, saved_id)."""
    TURN["form_patch"] = {}
    TURN["saved_id"] = None
    TURN["tool_calls"] = []

    if not os.getenv("NVIDIA_API_KEY") and not os.getenv("GROQ_API_KEY"):
        return _fallback_run_turn(user_message, current_form)

    msgs = [SystemMessage(content=SYSTEM_PROMPT),
            SystemMessage(content=f"Current form state: {current_form}")]
    for h in history[-6:]:
        if h.get("role") == "user":
            msgs.append(HumanMessage(content=h["content"]))
        elif h.get("role") == "assistant":
            msgs.append(AIMessage(content=h["content"]))
    msgs.append(HumanMessage(content=user_message))

    agent = get_agent()
    if agent is None:
        return _fallback_run_turn(user_message, current_form)

    try:
        result = agent.invoke({"messages": msgs})
        final = result["messages"][-1]
        reply = getattr(final, "content", "") or "Done."
    except Exception:
        return _fallback_run_turn(user_message, current_form)
    return reply, dict(TURN["form_patch"]), list(TURN["tool_calls"]), TURN["saved_id"]
