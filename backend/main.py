import os
from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from db import init_db, SessionLocal, Interaction
from schemas import ChatRequest, ChatResponse
from agent import run_turn

app = FastAPI(title="HCP CRM – AI Log Interaction")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def _startup():
    init_db()


@app.get("/api/health")
def health():
    model_name = os.getenv("NVIDIA_MODEL", os.getenv("GROQ_MODEL", "gemma2-9b-it"))
    return {"ok": True, "model": model_name}


@app.post("/api/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    try:
        reply, patch, tool_calls, saved_id = run_turn(
            req.message, req.form.model_dump(), req.history
        )
    except Exception as e:
        raise HTTPException(500, f"Agent error: {e}")
    return ChatResponse(reply=reply, form_patch=patch,
                        tool_calls=tool_calls, saved_id=saved_id)


@app.get("/api/interactions")
def list_interactions():
    db = SessionLocal()
    try:
        rows = db.query(Interaction).order_by(Interaction.id.desc()).limit(50).all()
        return [{
            "id": r.id, "hcp_name": r.hcp_name, "interaction_date": r.interaction_date,
            "sentiment": r.sentiment, "notes": r.notes,
        } for r in rows]
    finally:
        db.close()
