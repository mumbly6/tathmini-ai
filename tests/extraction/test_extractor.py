import json
import urllib.request

# The address where Ollama is running locally.
OLLAMA_URL = "http://localhost:11434/api/chat"

SYSTEM_PROMPT = """
You are a Kenyan Competency-Based Education (CBE) assessment parser for Tathmini AI.
Read the teacher's classroom observation and extract structured data into valid JSON ONLY.

Use KICD's 4 Mastery Levels for all numeric scores:
1 = Below Expectations (BE)
2 = Approaching Expectations (AE)
3 = Meeting Expectations (ME)
4 = Exceeding Expectations (EE)

Use ONLY these exact KICD 7 Core Competencies for 'primary_competency' (choose based on the definitions):
- Communication and Collaboration (teamwork, organizing group members, peer explanations, listening)
- Critical Thinking and Problem Solving (calculations, equations, logic, analyzing experiments)
- Imagination and Creativity (original ideas, artistic expression, designing solutions)
- Citizenship (civic responsibility, ethics, environmental care, community values)
- Digital Literacy (using computers, tablets, software, or digital tools)
- Learning to Learn (self-reflection, asking questions, independent study habits)
- Self-Efficacy (confidence, persistence, overcoming frustration, resilience)

Return ONLY a JSON object with these exact keys:
{
  "student_name": "string",
  "learning_area": "string (e.g., Mathematics, Integrated Science, English)",
  "primary_competency": "string (must match one of the 7 competencies above)",
  "mastery_level": integer (1 to 4),
  "engagement_score": integer (1 to 4),
  "identified_gap": "string (specific concept struggled with, or 'None')",
  "observed_strength": "string (specific strength shown, or 'None')"
}
"""

SAMPLE_TEACHER_NOTE = (
    "In Integrated Science today, Amina struggled to balance the chemical equations "
    "on the board and got frustrated. Lakini when we moved to the group lab activity, "
    "she organized her group members well and explained the apparatus setup clearly."
)

EXPECTED_KEYS = {
    "student_name",
    "learning_area",
    "primary_competency",
    "mastery_level",
    "engagement_score",
    "identified_gap",
    "observed_strength",
}
CORE_COMPETENCIES = {
    "Communication and Collaboration",
    "Critical Thinking and Problem Solving",
    "Imagination and Creativity",
    "Citizenship",
    "Digital Literacy",
    "Learning to Learn",
    "Self-Efficacy",
}


def extract_observation(note: str) -> dict:
    payload = {
        "model": "llama3.2:1b",
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": note},
        ],
        "format": "json",
        "stream": False,
        "options": {"temperature": 0.1},
    }
    request = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=120) as response:
        result = json.loads(response.read().decode("utf-8"))

    content = result["message"]["content"]
    extracted = json.loads(content)
    validate_extraction(extracted)
    return extracted


def validate_extraction(extracted: dict) -> None:
    if set(extracted) != EXPECTED_KEYS:
        raise ValueError(f"Unexpected JSON keys: {sorted(extracted)}")
    if extracted["primary_competency"] not in CORE_COMPETENCIES:
        raise ValueError("primary_competency is not a KICD core competency")
    for key in ("mastery_level", "engagement_score"):
        if not isinstance(extracted[key], int) or extracted[key] not in range(1, 5):
            raise ValueError(f"{key} must be an integer from 1 to 4")


if __name__ == "__main__":
    print("Sending observation to local llama3.2:1b...\n")
    try:
        parsed_data = extract_observation(SAMPLE_TEACHER_NOTE)
    except urllib.error.URLError as error:
        raise SystemExit(
            "Could not reach Ollama at http://localhost:11434. "
            "Start Ollama and run `ollama run llama3.2:1b` first."
        ) from error
    print(json.dumps(parsed_data, indent=2, ensure_ascii=False))
