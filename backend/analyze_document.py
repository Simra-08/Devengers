import os
import json
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env")

client = genai.Client(api_key=api_key)

image_path = "uploads/test_notice.png"

with open(image_path, "rb") as f:
    image_bytes = f.read()

prompt = """
Analyze this document for Life Admin Autopilot.

Your job is to identify every actionable task in the document.

Extract the following information:

- task
- description
- deadline
- date
- time
- location
- amount
- category
- priority

Allowed categories:
Education, Finance, Appointment, Travel, Work, Personal, Bills, Government, Other

Allowed priorities:
High, Medium, Low

If a piece of information does not exist, use null.

Return ONLY valid JSON using exactly this structure:

{
  "tasks": [
    {
      "task": "",
      "description": "",
      "deadline": "",
      "date": "",
      "time": "",
      "location": "",
      "amount": "",
      "category": "",
      "priority": ""
    }
  ]
}
"""

response = client.models.generate_content(
    model="gemini-3.6-flash",
    contents=[
        types.Part.from_bytes(
            data=image_bytes,
            mime_type="image/png"
        ),
        prompt
    ]
)

print(response.text)