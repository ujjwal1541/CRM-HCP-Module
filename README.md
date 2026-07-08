# AI-First CRM – HCP Log Interaction Module

Split-screen "Log Interaction" screen for a Healthcare Professional (HCP) CRM.
The left panel shows a structured interaction form; the right panel is an AI
assistant chat that is the **only** way to fill / edit the form (manual typing
is disabled by design, per the task spec).

## Tech stack

- **Frontend:** React 18 + Vite + Redux Toolkit, Google Inter font.
- **Backend:** Python 3.10+ / FastAPI.
- **AI agent:** LangGraph (ReAct-style tool-calling agent).
- **LLM:** Groq `gemma2-9b-it` (fallback: `llama-3.3-70b-versatile`).
- **Database:** SQLite by default (swap `DATABASE_URL` for MySQL / Postgres —
  SQLAlchemy handles both).

## LangGraph tools (5)

1. `log_interaction` – parses a natural-language prompt and fills every form
   field (HCP name, date, sentiment, materials shared, notes, …).
2. `edit_interaction` – updates one or more specific fields without touching
   the rest of the form.
3. `save_interaction` – persists the current form to the database.
4. `search_hcp` – fuzzy-searches the HCP directory to auto-complete the name.
5. `suggest_followup` – suggests a follow-up action + date based on
   sentiment / discussion topic.

## Run it

### 1. Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env      # then paste your GROQ_API_KEY
uvicorn main:app --reload --port 8000
```

Get a free Groq key at https://console.groq.com/keys.

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173.

## How it works

1. User types in the chat (right panel).
2. Frontend POSTs the message + current form state to `/api/chat`.
3. FastAPI runs a LangGraph agent with the 5 tools bound to Groq's
   `gemma2-9b-it`.
4. Agent decides which tool(s) to call; tool outputs return a `form_patch`
   plus assistant reply.
5. Redux merges `form_patch` into the form → left panel updates live.

## Project layout

```
backend/
  main.py                  FastAPI app + /api/chat, /api/interactions
  agent.py                 LangGraph graph + Groq LLM binding
  tools.py                 The 5 @tool implementations
  db.py                    SQLAlchemy models (Interaction, HCP)
  schemas.py               Pydantic request/response
frontend/
  src/
    App.jsx
    components/
      InteractionForm.jsx  Left panel (read-only inputs, AI-driven)
      ChatPanel.jsx        Right panel (chat UI)
    store/
      index.js             Redux store
      formSlice.js         form state + form_patch reducer
      chatSlice.js         chat messages + async thunk
```
