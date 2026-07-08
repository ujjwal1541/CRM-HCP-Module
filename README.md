# HCP CRM AI Assistant

An AI-powered Healthcare Professional (HCP) CRM module that helps medical representatives record doctor interactions using natural language. Instead of manually filling CRM forms, users can describe an interaction in plain English, and the AI extracts the required information and updates the form automatically.

---

## Features

- AI-assisted CRM data entry
- Automatic extraction of HCP interaction details
- Edit individual fields using natural language
- Suggest follow-up actions
- Save structured interaction records
- FastAPI backend with LangGraph workflow
- React + Vite frontend

---

## Tech Stack

### Frontend
- React
- Vite
- Redux Toolkit

### Backend
- FastAPI
- LangGraph
- LangChain
- Groq LLM
- SQLAlchemy
- Pydantic

---

## Project Structure

```
hcp-crm/
│
├── backend/
│   ├── agent.py
│   ├── tools.py
│   ├── db.py
│   ├── schemas.py
│   ├── main.py
│   ├── requirements.txt
│   └── .env.example
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── store/
│   │   ├── styles/
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── package.json
│   └── vite.config.js
│
└── README.md
```

---

## LangGraph Tools

The application uses five LangGraph tools:

1. **Extract Interaction**
   - Extracts structured information from natural language.

2. **Edit Field**
   - Updates specific CRM fields such as sentiment or follow-up date.

3. **Suggest Follow-up**
   - Generates an appropriate follow-up recommendation.

4. **Save Interaction**
   - Stores the completed interaction in the database.

5. **Retrieve/Update Interaction**
   - Retrieves previous interactions or updates existing records.

---

## Prerequisites

- Python 3.10+
- Node.js 18+
- npm
- Git

---

# Backend Setup

### 1. Navigate to the backend

```bash
cd backend
```

### 2. Create a virtual environment

Windows

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

PowerShell

```powershell
.\.venv\Scripts\Activate.ps1
```

Command Prompt

```cmd
.venv\Scripts\activate.bat
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Create a `.env` file

Copy the example file:

```bash
cp .env.example .env
```

Add your API key:

```
GROQ_API_KEY=your_api_key_here
```

### 6. Run the backend

```bash
uvicorn main:app --reload
```

Backend runs on:

```
http://localhost:8000
```

---

# Frontend Setup

Open another terminal.

### 1. Navigate to frontend

```bash
cd frontend
```

### 2. Install dependencies

```bash
npm install
```

### 3. Start the development server

```bash
npm run dev
```

Frontend runs on:

```
http://localhost:5173
```

---

# How to Use

1. Open the frontend.
2. Describe an HCP interaction in plain English.
3. The AI extracts the information.
4. Review the generated fields.
5. Ask the AI to:
   - Edit a field
   - Suggest a follow-up
   - Save the interaction
   - Retrieve or update previous interactions

---

## Example Prompt

```
I met Dr. John today. We discussed a new diabetes medicine. He liked the product, so the discussion was positive. I shared the clinical brochure. Follow up next week.
```

---

## API

The FastAPI backend exposes endpoints that communicate with the LangGraph agent to process user requests and update CRM data.

---

## Future Improvements

- User authentication
- Persistent database support
- Interaction history
- Dashboard and analytics
- Multi-user support
- File attachment support

---

## Author

**Ujjwal Sharma**

Built as an AI-powered HCP CRM assistant using **React**, **FastAPI**, **LangGraph**, and **Groq LLM**.
