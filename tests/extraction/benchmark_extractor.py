import json
import urllib.error
import urllib.request

import pandas as pd

OLLAMA_URL = "http://localhost:11434/api/chat"
DATASET_PATH = "tathmini_llm_dataset_3000.csv"
SAMPLE_SIZE = 50

SYSTEM_PROMPT = """
You are a Kenyan Competency-Based Education (CBE) assessment parser for Tathmini AI.
Read the teacher's classroom observation and extract structured data into valid JSON ONLY.

Use KICD's 4 Mastery Levels for 'cba_mastery_level' (match the severity in the teacher note):
1 = Below Expectations (completely unable to attempt task, failed even with guidance)
2 = Approaching Expectations (made partial progress, needed heavy teacher prompting, still has a gap)
3 = Meeting Expectations (completed standard lesson objectives independently and correctly)
4 = Exceeding Expectations (outstanding mastery, completed extension tasks, mentored peers)

Use the same 1-to-4 scale for 'engagement_score', based on the learner's participation and persistence.

Use ONLY these exact KICD 7 Core Competencies for 'kicd_core_competency':
- Communication and Collaboration (teamwork, organizing group members, peer explanations, listening)
- Critical Thinking and Problem Solving (calculations, equations, logic, analyzing experiments)
- Imagination and Creativity (original ideas, artistic expression, designing solutions)
- Citizenship (civic responsibility, ethics, environmental care, community values)
- Digital Literacy (using computers, tablets, software, or digital tools)
- Learning to Learn (self-reflection, asking questions, independent study habits)
- Self-Efficacy (confidence, persistence, overcoming frustration, resilience)

Return ONLY a JSON object with these exact keys:
{
  "national_learner_id": "string",
  "student_name": "string",
  "grade": "string",
  "school_tier": "Primary | Junior Secondary | Senior Secondary",
  "resource_level": "Low | Medium | High",
  "learning_area": "string",
  "kicd_core_competency": "string",
  "cba_mastery_level": integer (1 to 4),
  "engagement_score": integer (1 to 4),
  "identified_gap": "string",
  "observed_strength": "string"
}
"""


def main() -> None:
    df = pd.read_csv(DATASET_PATH)
    task_a = df[df["completion"].str.strip().str.startswith("{")].sample(
        n=SAMPLE_SIZE, random_state=42
    )

    valid_json = 0
    comp_matches = 0
    mastery_matches = 0
    errors = []

    print(
        f"Benchmarking llama3.2:1b on {len(task_a)} classroom observations...\n"
    )

    for idx, row in task_a.iterrows():
        ground_truth = json.loads(row["completion"])
        payload = {
            "model": "llama3.2:1b",
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": row["prompt"]},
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

        try:
            with urllib.request.urlopen(request, timeout=60) as response:
                raw_output = json.loads(response.read().decode("utf-8"))["message"]["content"]
                prediction = json.loads(raw_output)
                valid_json += 1

                if (
                    prediction.get("kicd_core_competency")
                    == ground_truth["kicd_core_competency"]
                ):
                    comp_matches += 1
                else:
                    errors.append(
                        f"ID {ground_truth['national_learner_id']}: expected "
                        f"'{ground_truth['kicd_core_competency']}', got "
                        f"'{prediction.get('kicd_core_competency')}'"
                    )

                if (
                    int(prediction.get("cba_mastery_level", -1))
                    == int(ground_truth["cba_mastery_level"])
                ):
                    mastery_matches += 1
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, KeyError) as error:
            errors.append(f"Row {idx} failed: {error}")
        except Exception as error:
            errors.append(f"Row {idx} failed: {error}")

    sample_size = len(task_a)
    print("--- EXTRACTION BENCHMARK RESULTS ---")
    print(
        f"Valid JSON Rate:       {valid_json}/{sample_size} "
        f"({valid_json/sample_size*100:.1f}%)"
    )
    print(
        f"Competency Accuracy:   {comp_matches}/{sample_size} "
        f"({comp_matches/sample_size*100:.1f}%)"
    )
    print(
        f"Mastery Level Accuracy:{mastery_matches}/{sample_size} "
        f"({mastery_matches/sample_size*100:.1f}%)"
    )

    if errors:
        print("\nSample Mismatches (first 5):")
        for error in errors[:5]:
            print(" -", error)


if __name__ == "__main__":
    main()
