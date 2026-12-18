# FixTrail AI
### Every Repair Teaches the Next.

**FixTrail AI** is an AI-powered industrial maintenance decision-support system that learns from historical repair experiences and helps technicians investigate similar equipment problems.

Built for **HackwithHyderabad 4.0** — *AI Agents That Learn Using Hindsight.*

---

## 1. Problem Statement

Industrial maintenance teams often face recurring equipment failures. Technicians may spend valuable time searching old maintenance records to understand similar problems and their previous solutions.

Important repair knowledge can also be lost when experienced technicians leave an organization.

## 2. Our Solution

FixTrail AI uses persistent memory through **Hindsight** to retrieve relevant historical repair experiences.

When a technician reports a new equipment problem, the system:

1. Accepts machine details, symptoms and error codes.
2. Retrieves relevant historical repair memories from Hindsight.
3. Uses an AI model to analyse the current problem alongside those memories.
4. Presents possible causes as unconfirmed suggestions.
5. Provides safe, non-invasive verification checks.
6. Allows technicians to record confirmed causes, repair actions and outcomes.
7. Stores eligible repair knowledge in Hindsight for future incidents.

**Core idea:** Every recorded repair can help the next maintenance investigation.

## 3. Key Features

- **AI-powered analysis:** Uses an LLM to analyse reported equipment symptoms.
- **Persistent learning:** Uses Hindsight to retain and recall historical repair knowledge.
- **Similar incident retrieval:** Finds relevant previous repair experiences.
- **Technician feedback:** Records confirmed causes, repair actions and outcomes.
- **Duplicate prevention:** Avoids resubmitting an unchanged repair record.
- **Repair history:** Maintains incident records using SQLite.
- **Learning demonstration:** Demonstrates how previously recorded repair knowledge can inform a later incident.
- **Safety-focused recommendations:** Separates possible causes from technician-confirmed findings.

## 4. Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Streamlit | Web application interface |
| Hindsight | Persistent memory and experience retrieval |
| Groq | LLM inference |
| SQLite | Incident and repair record storage |
| Git and GitHub | Version control and project hosting |

## 5. System Architecture

```text
       Technician
           |
           v
    Streamlit Dashboard
           |
           v
    Incident Management
           |
           v
      AI Agent (Groq)
           |
           v
    Hindsight Memory
           |
      Recall Similar
      Repair Cases
           |
           v
    AI Troubleshooting
        Analysis
           |
           v
   Technician Reviews
      Suggestions
           |
           v
   Records Repair Outcome
           |
       +---+---+
       |       |
       v       v
    SQLite  Hindsight
    Records  Retain
       |       |
       +---+---+
           |
           v
   Future Incidents
   Learn From History
```

## 6. Project Workflow

### Step 1: Report an Incident
A technician enters the machine type, symptoms and optional error code.

### Step 2: Retrieve Historical Knowledge
FixTrail AI searches Hindsight for relevant previous incidents and repair experiences.

### Step 3: Generate AI Analysis
The AI analyses the current symptoms using the available historical information.

### Step 4: Review Recommendations
The application displays possible causes, historical cases and safe verification checks.

### Step 5: Record the Repair
A technician records the confirmed cause, repair action and actual outcome.

### Step 6: Retain New Knowledge
The system stores eligible repair information in Hindsight so it can be retrieved during future investigations.

## 7. Hindsight Integration

Hindsight is the central learning component of FixTrail AI.

The project uses:

- `retain()` to store technician-recorded repair experiences.
- `recall()` to retrieve relevant historical experiences.

This creates a continuous learning workflow in which new repair experiences become available to support future investigations.

## 8. Project Structure

```text
FixTrail-AI/
│
├── app.py
├── requirements.txt
├── README.md
├── .env.example
├── .gitignore
│
├── backend/
│   ├── hindsight_memory.py
│   ├── ai_agent.py
│   └── incident_manager.py
│
├── frontend/
│   └── dashboard.py
│
├── data/
│   └── sample_incidents.json
│
├── tests/
│   ├── test_memory.py
│   └── test_incidents.py
│
└── fixtrail.db
```

The local database and environment files should not be uploaded to a public repository.

## 9. Installation and Setup

### Prerequisites

- Python 3.11 or later
- Git
- VS Code (recommended)
- Hindsight API credentials
- Groq API credentials

### Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd FixTrail-AI
```

### Create a Virtual Environment

```bash
python -m venv venv
```

### Activate the Environment

Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

### Configure Environment Variables

Create a `.env` file in the project root:

```text
HINDSIGHT_API_KEY=your_hindsight_api_key
HINDSIGHT_BASE_URL=https://api.hindsight.vectorize.io
HINDSIGHT_BANK_ID=fixtrail-memory
GROQ_API_KEY=your_groq_api_key
```

Never commit `.env` or share API credentials publicly.

### Run the Application

```bash
python -m streamlit run app.py
```

The application will open in your browser.

## 10. Innovation

FixTrail AI focuses on converting individual repair experiences into reusable organizational knowledge.

Instead of treating every maintenance incident as an isolated problem, it retrieves relevant historical experiences and uses them as context for future AI analysis.

Its key innovation is the combination of:

- Persistent agent memory.
- Technician-confirmed feedback.
- Historical experience retrieval.
- AI-assisted maintenance investigation.
- Duplicate-submission prevention.

## 11. Safety and Responsible AI

FixTrail AI is a decision-support application, not an autonomous repair system.

- AI-generated causes are suggestions, not confirmed diagnoses.
- Historical repair records are distinguished from current incident findings.
- Technicians must verify findings.
- Physical inspections and maintenance activities must be performed by qualified personnel under approved procedures.
- The system does not authorize bypassing safety systems or working on energized equipment.
- Demonstrations use synthetic incident data.

## 12. Demo Scenario

The demonstration uses fictional pump incidents.

**First incident:** A technician reports unusual vibration and reduced water pressure. The system retrieves available historical knowledge and generates an analysis.

**Learning stage:** A technician records a confirmed cause, repair action and outcome.

**Second incident:** A similar incident is submitted. Hindsight retrieves the previously stored repair experience, allowing the AI to use that context in its new analysis.

This demonstrates persistent memory across incidents.

## 13. Future Enhancements

- Multi-machine maintenance analytics.
- Equipment failure trend dashboards.
- Technician feedback quality checks.
- Better semantic duplicate detection.
- Maintenance report generation.
- Integration with industrial maintenance management systems.

## 14. Team

**Project:** FixTrail AI  
**Hackathon:** HackwithHyderabad 4.0  
**Theme:** AI Agents That Learn Using Hindsight

---

**FixTrail AI — Every Repair Teaches the Next.**