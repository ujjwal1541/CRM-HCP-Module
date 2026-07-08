from typing import Any, Optional
from pydantic import BaseModel, Field


class FormState(BaseModel):
    hcp_name: Optional[str] = ""
    interaction_date: Optional[str] = ""
    interaction_type: Optional[str] = ""
    sentiment: Optional[str] = ""
    materials_shared: Optional[str] = ""
    discussion_topic: Optional[str] = ""
    notes: Optional[str] = ""
    followup_action: Optional[str] = ""
    followup_date: Optional[str] = ""


class ChatRequest(BaseModel):
    message: str
    form: FormState = Field(default_factory=FormState)
    history: list[dict[str, Any]] = []


class ChatResponse(BaseModel):
    reply: str
    form_patch: dict[str, Any] = {}
    tool_calls: list[str] = []
    saved_id: Optional[int] = None
