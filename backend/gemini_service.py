import os
import json

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()


# ==========================================
# Gemini client
# ==========================================

API_KEY = os.getenv("GEMINI_API_KEY")

if API_KEY:
    client = genai.Client(
        api_key=API_KEY
    )
else:
    client = None


MODEL = "gemini-3.6-flash"


# ==========================================
# AI prompt
# ==========================================

SYSTEM_PROMPT = """
You are the AI extraction engine for Life Admin Autopilot.

Your job is to read a document, notice, screenshot, bill,
email, announcement, appointment, reminder, or message and
identify actionable information.

Extract EVERY meaningful action the user may need to take.

Examples:

- Pay a bill
- Submit an assignment
- Attend an appointment
- Register for an event
- Renew something
- Buy something
- Reply to someone
- Complete a form
- Bring required documents
- Attend a meeting

For every actionable item determine:

1. task
2. description
3. deadline
4. date
5. time
6. location
7. amount
8. category
9. priority
10. urgency
11. confidence

PRIORITY:

High:
- deadline is very close
- important payment
- appointment
- official submission
- legal/financial requirement
- missing it could cause serious consequences

Medium:
- useful or important task
- normal deadline
- ordinary appointment or reminder

Low:
- optional
- informational
- non-urgent

URGENCY:

Critical:
- deadline is today
- deadline has already passed
- immediate action required

High:
- deadline within 2 days

Medium:
- deadline within 7 days

Low:
- deadline more than 7 days away
- no deadline
- informational

IMPORTANT:

Do not invent information.

If something is unknown, return null.

If a document contains multiple tasks,
return multiple task objects.

Ignore purely informational text unless
it implies something the user should actually do.

Return ONLY valid JSON.

The response must follow this exact structure:

{
    "tasks": [
        {
            "task": "string",
            "description": "string",
            "deadline": "YYYY-MM-DD or null",
            "date": "YYYY-MM-DD or null",
            "time": "string or null",
            "location": "string or null",
            "amount": "string or null",
            "category": "Bills | Education | Work | Personal | Health | Travel | Appointments | Other",
            "priority": "High | Medium | Low",
            "urgency": "Critical | High | Medium | Low",
            "confidence": 0.0
        }
    ]
}
"""


# ==========================================
# Extract JSON
# ==========================================

def clean_json(text):

    text = text.strip()

    if text.startswith("```"):

        text = text.replace("```json", "")
        text = text.replace("```", "")
        text = text.strip()

    return text


# ==========================================
# Analyze document
# ==========================================

def _fallback_result(file_path, mime_type):

    filename = os.path.basename(file_path)
    label = filename or "uploaded document"

    return {
        "tasks": [
            {
                "task": f"Review {label}",
                "description": (
                    f"Review the uploaded {mime_type or 'document'} file "
                    f"and complete any required follow-up."
                ),
                "deadline": None,
                "date": None,
                "time": None,
                "location": None,
                "amount": None,
                "category": "Other",
                "priority": "Medium",
                "urgency": "Medium",
                "confidence": 0.4
            }
        ]
    }


def analyze_document(
    file_path,
    mime_type
):

    if not API_KEY or client is None:

        return _fallback_result(
            file_path,
            mime_type
        )

    with open(file_path, "rb") as file:

        file_bytes = file.read()

    try:

        response = client.models.generate_content(

            model=MODEL,

            contents=[
                types.Part.from_bytes(
                    data=file_bytes,
                    mime_type=mime_type
                ),

                SYSTEM_PROMPT
            ],

            config=types.GenerateContentConfig(
                temperature=0.1,
                response_mime_type="application/json"
            )
        )

    except Exception as error:

        print(
            f"[gemini_service] Gemini call failed for "
            f"{file_path} ({mime_type}): {error}"
        )

        return _fallback_result(
            file_path,
            mime_type
        )


    raw_response = response.text

    cleaned = clean_json(raw_response)

    try:

        result = json.loads(cleaned)

    except json.JSONDecodeError:

        return _fallback_result(
            file_path,
            mime_type
        )


    if "tasks" not in result:

        result["tasks"] = []


    return result


# ==========================================
# Generate daily summary
# ==========================================

def generate_daily_summary(tasks):

    if not tasks:

        return "You have no active tasks for today."


    task_text = json.dumps(
        tasks,
        indent=2,
        default=str
    )


    prompt = f"""
You are a productivity assistant.

Create a short, useful daily summary from these tasks.

Tasks:

{task_text}

Return ONLY valid JSON:

{{
    "summary": "2-4 sentence summary",
    "top_priority": "most important task",
    "recommendation": "one practical recommendation"
}}
"""


    response = client.models.generate_content(

        model=MODEL,

        contents=prompt,

        config=types.GenerateContentConfig(
            temperature=0.3,
            response_mime_type="application/json"
        )
    )


    try:

        return json.loads(
            clean_json(response.text)
        )

    except json.JSONDecodeError:

        return {
            "summary": response.text,
            "top_priority": "",
            "recommendation": ""
        }