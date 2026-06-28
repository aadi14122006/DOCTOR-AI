# 🩺 DoctorAI: Rural Health Multi-Agent Assistant

DoctorAI is an advanced, AI-powered multi-agent healthcare coordinator designed to bridge the gap in rural and underserved medical access. By combining a Next.js frontend dashboard with a FastAPI multi-agent backend powered by Google Gemini 2.5 Flash, DoctorAI coordinates specialized agents to track medications, manage clinic appointments, log daily wellness habits, triage symptoms, and search medical knowledge—all mediated by a secure, planning-capable Coordinator Agent.

---

## 📸 System Workflow & Multi-Agent Architecture

DoctorAI uses a central Coordinator Agent to orchestrate specialized helper agents. It leverages custom Model Context Protocol (MCP) integrations to interface directly with local SQLite tables (representing medication logs, calendars, medical databases, and health logs).

### Visual Workflow Diagram
Below is the system architecture of the DoctorAI multi-agent coordinator:

![DoctorAI Multi-Agent Workflow](assets/workflow.png)

### Request Coordination Sequence
This flowchart outlines how user queries are sanitized, analyzed, routed, and resolved using tools and LLM reasoning:

```mermaid
graph TD
    User([User Request]) --> Coordinator[Coordinator Agent]
    
    %% Planning & Security
    Coordinator --> Shield{Prompt Injection Shield?}
    Shield -- Threat Detected --> ThreatBlock[🚫 Block & Warn User]
    Shield -- Safe --> LoadMemory[Memory Skill: Load Context]
    
    %% Routing
    LoadMemory --> RouteDec[Planning & Routing Decision]
    RouteDec --> EmergencyCheck{Emergency Keywords?}
    
    %% Emergency Path
    EmergencyCheck -- Yes --> EmergencyAgent[Emergency Response Agent]
    EmergencyAgent --> SafetyWarning[⚠️ Issue First-Aid & Emergency Response]
    
    %% Normal Path
    EmergencyCheck -- No --> AgentDispatch[Specialized Agent Dispatch]
    
    %% Agent Dispatch list
    AgentDispatch --> Triage[Symptom Triage Agent]
    AgentDispatch --> Medication[Medication Reminder Agent]
    AgentDispatch --> Appointment[Appointment Planner Agent]
    AgentDispatch --> Education[Health Education Agent]
    AgentDispatch --> Wellness[Wellness Coach Agent]
    
    %% MCP Integrations
    Medication --> MedMCP[Medication MCP: get_medication_schedule]
    Appointment --> CalMCP[Calendar MCP: list_appointments]
    Education --> MedKnowMCP[Medical Knowledge MCP: search_health_topic]
    Coordinator --> JourMCP[Health Journal MCP: generate_health_summary]
    
    %% LLM synthesis
    Triage --> Gemini[Google Gemini 2.5 Flash]
    Medication --> Gemini
    Appointment --> Gemini
    Education --> Gemini
    Wellness --> Gemini
    
    %% Response
    Gemini --> FinalResponse[Synthesized User Response]
    SafetyWarning --> FinalResponse
    ThreatBlock --> FinalResponse
```

---

## 🤖 The Multi-Agent System

DoctorAI breaks down medical coordination into specialized roles:

1. **Coordinator Agent (Memory, Planning & Reasoning)**
   - Manages session-based conversation context.
   - Decomposes complex prompts and executes routing logic based on user intent.
   - Summarizes long-term health journal logs to give users holistic updates.
2. **Emergency Response Agent**
   - Instantly intercepts emergency triggers (e.g., chest pain, shortness of breath) and bypasses LLM overhead.
   - Directly outputs critical first-aid instructions and urges emergency clinic contact.
3. **Symptom Triage Agent**
   - Assesses user symptoms, maps them to clinical categories, and alerts users to warning signs.
4. **Medication Reminder Agent**
   - Uses the **Medication MCP** to pull, log, and update medication schedules in the database.
5. **Appointment Planner Agent**
   - Uses the **Calendar MCP** to pull upcoming clinic visits, book new consults, and reschedule existing appointments.
6. **Health Education Agent**
   - Uses the **Medical Knowledge MCP** to fetch definitions, prevention tips, and explanations in plain, multilingual text (supporting Hindi and English).
7. **Wellness Coach Agent**
   - Tracks steps, hydration, sleep metrics, and provides personalized motivational guidance.

---

## 🛠️ Tech Stack

### Backend
- **Framework**: FastAPI (Python)
- **Database**: SQLite (SQLAlchemy ORM)
- **AI Core**: Google Gemini 2.5 Flash
- **MCP Integration**: Custom Model Context Protocol (MCP) server design for tool usage
- **Security**: Prompt Injection Shield, input sanitization, and OAuth2 JWT authentication

### Frontend
- **Framework**: Next.js 16 (React 19, TypeScript, App Router)
- **Styling**: TailwindCSS & PostCSS
- **Data Visualization**: Recharts (for wellness and medication adherence analytics)
- **Icons**: Lucide React

---

## 🚀 Getting Started

### 📋 Prerequisites
- Python 3.10+
- Node.js 18+
- Google Gemini API Key (from Google AI Studio)

### 🔧 Backend Installation & Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```
2. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   # On Windows (CMD/Powershell):
   .\venv\Scripts\activate
   # On Linux/macOS:
   source venv/bin/activate
   ```
3. Install required packages:
   ```bash
   pip install -r requirements.txt
   ```
4. Copy the environment variables template and configure it:
   ```bash
   cp ../.env.example ../.env
   # Or manually create .env in the repository root using the keys inside .env.example
   ```
   Ensure your `.env` contains a valid `GEMINI_API_KEY`.
5. Start the FastAPI development server:
   ```bash
   uvicorn app.main:app --reload --port 8000
   ```
   *The Swagger interactive API documentation will be available at [http://localhost:8000/docs](http://localhost:8000/docs).*

### 💻 Frontend Installation & Setup

1. Navigate to the frontend directory:
   ```bash
   cd ../frontend
   ```
2. Install dependencies:
   ```bash
   npm install
   ```
3. Start the Next.js development server:
   ```bash
   npm run dev
   ```
4. Open your browser and go to [http://localhost:3000](http://localhost:3000).

---

## 🔒 Security Practices
- **Input Sanitization**: HTML tags and dangerous scripts are stripped from inputs before processing.
- **Prompt Injection Shield**: Strict heuristics block prompts designed to override system directives or extract system prompts.
- **Separation of Concerns**: Specialized agents do not have administrative database write-access directly; they rely strictly on structured MCP interfaces.
