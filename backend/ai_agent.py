
import os
import re

from groq import Groq
from dotenv import load_dotenv

from backend.hindsight_memory import recall_similar_repairs

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError("GROQ_API_KEY is missing from .env")

client = Groq(api_key=api_key)


def normalize_memory(text):
    """Normalize memory text to remove formatting differences."""

    text = text.lower()
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"[^\w\s]", "", text)

    return text.strip()


def find_similar_repairs(machine_type, symptoms, error_code=""):
    """Retrieve and deduplicate historical repair memories."""

    query = f"""
    Machine type: {machine_type}
    Current symptoms: {symptoms}
    Error code: {error_code}

    Find relevant historical machine incidents,
    technician-confirmed causes, repair actions and outcomes.
    Prefer distinct incidents over duplicate records.
    """

    results = recall_similar_repairs(query)

    memories = []
    seen = set()

    for memory in results:

        memory_text = getattr(memory, "text", None)

        if not memory_text or not memory_text.strip():
            continue

        clean_text = memory_text.strip()
        normalized = normalize_memory(clean_text)

        if normalized not in seen:
            seen.add(normalized)
            memories.append(clean_text)

    return memories[:5]


def get_troubleshooting_context(machine_type, symptoms, error_code=""):
    """Prepare historical memories for AI analysis."""

    memories = find_similar_repairs(
        machine_type,
        symptoms,
        error_code
    )

    if not memories:
        return "No similar historical repairs found."

    return "\n\n".join(
        f"Retrieved memory {index + 1}:\n{memory}"
        for index, memory in enumerate(memories)
    )


def generate_troubleshooting_advice(
    machine_type,
    symptoms,
    error_code=""
):
    """Generate cautious AI-assisted maintenance analysis."""

    memories = get_troubleshooting_context(
        machine_type,
        symptoms,
        error_code
    )

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "system",
                "content": """
You are FixTrail AI, an industrial maintenance
decision-support agent.

Analyse the current incident using historical
repair memories retrieved from Hindsight.

IMPORTANT EVIDENCE RULES:

1. Never present a suspected cause as confirmed.
2. Only technician-recorded causes and outcomes
   are confirmed historical facts.
3. Clearly distinguish the current incident
   from historical incidents.
4. Do not invent repair records, dates, measurements
   or evidence.
5. Never count duplicate or near-duplicate memories
   as independent incidents.
6. If several memories describe the same machine,
   symptoms, cause and repair, combine them into
   one historical case.
7. Do not claim that multiple independent repairs
   confirm a cause unless the records establish
   distinct incidents.

SAFETY RULES:

1. Do not instruct an unqualified user to touch,
   open, adjust, disassemble or test machinery.
2. Do not recommend measurements or physical
   inspections on operating equipment.
3. Never recommend bypassing safety systems,
   removing guards or working on energized equipment.
4. Prefer reviewing existing maintenance logs,
   operator reports, service manuals and already
   recorded equipment readings.
5. Any physical inspection or measurement must be
   performed only by qualified personnel under
   approved company procedures and isolation
   requirements, including LOTO where applicable.
6. If evidence is insufficient, clearly say so.

OUTPUT FORMAT:

### Problem Summary
Summarize the reported symptoms.

### Similar Historical Cases
Summarize distinct relevant historical cases.
Merge duplicate or overlapping memories.
State when no reliable match exists.

### Possible Causes (Unconfirmed)
List plausible causes, clearly marked unconfirmed.

### Safe Verification Checks
Suggest documentation review and other
non-invasive information checks only.

### Safety Reminder
Remind users to follow approved procedures
and consult qualified maintenance personnel.
                """
            },
            {
                "role": "user",
                "content": f"""
Current machine type: {machine_type}

Current symptoms: {symptoms}

Error code: {error_code}

Historical Hindsight memories:

{memories}

Analyse the incident using the available evidence.
Do not treat repeated copies of the same historical
record as separate confirmations.
                """
            }
        ],
        temperature=0.2,
        max_completion_tokens=1200
    )

    return response.choices[0].message.content
