import { CreateMLCEngine, type MLCEngine } from "@mlc-ai/web-llm";
import { CORE_COMPETENCIES, type AssessmentPayload } from "./types";

let enginePromise: Promise<MLCEngine> | undefined;

const MODEL = "Llama-3.2-1B-Instruct-q4f16_1-MLC";

export function assessmentSystemPrompt(): string {
  return `You are Tathmini AI, an assessment assistant aligned to Kenya's KICD curriculum.
Convert the teacher's observation into exactly one JSON object. Do not output markdown, prose, or code fences.
The object must contain exactly these keys:
{
  "Competency_Area": one of ["Communication and Collaboration","Critical Thinking and Problem Solving","Creativity and Imagination","Citizenship","Digital Literacy","Self-efficacy","Learning to Learn"],
  "Mastery_Level": one of [1,2,3,4],
  "Actionable_Intervention": a specific, practical next teaching action,
  "Pedagogical_Tags": an array of short tags,
  "Observation_Text": the original observation
}
Mastery levels: 1=Beginning, 2=Developing, 3=Proficient, 4=Exceeding. Never invent learner identity data.`;
}

async function getEngine(): Promise<MLCEngine> {
  enginePromise ??= CreateMLCEngine(MODEL, { initProgressCallback: () => undefined });
  return enginePromise;
}

export async function assessObservation(observation: string): Promise<AssessmentPayload> {
  if (!observation.trim()) throw new Error("Observation is required.");
  const engine = await getEngine();
  const response = await engine.chat.completions.create({
    messages: [
      { role: "system", content: assessmentSystemPrompt() },
      { role: "user", content: observation }
    ],
    temperature: 0,
    response_format: { type: "json_object" }
  });
  const parsed = JSON.parse(response.choices[0]?.message.content ?? "{}") as AssessmentPayload;
  if (
    !CORE_COMPETENCIES.includes(parsed.Competency_Area) ||
    ![1, 2, 3, 4].includes(parsed.Mastery_Level) ||
    !parsed.Actionable_Intervention ||
    !Array.isArray(parsed.Pedagogical_Tags)
  ) {
    throw new Error("The local model returned an invalid assessment.");
  }
  return { ...parsed, Observation_Text: observation };
}
