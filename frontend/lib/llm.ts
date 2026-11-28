import { CreateMLCEngine, type MLCEngine } from "@mlc-ai/web-llm";
import { CORE_COMPETENCIES, type AssessmentPayload } from "./types";

let enginePromise: Promise<MLCEngine> | undefined;

const MODEL = "Llama-3.2-1B-Instruct-q4f16_1-MLC";
const extractionSchema = {
  type: "object",
  properties: {
    national_learner_id: { type: "string", minLength: 1 },
    student_name: { type: "string", minLength: 1 },
    grade: { type: "string", minLength: 1 },
    school_tier: {
      type: "string",
      enum: ["Primary", "Junior Secondary", "Senior Secondary"]
    },
    resource_level: { type: "string", enum: ["Low", "Medium", "High"] },
    learning_area: { type: "string", minLength: 1 },
    kicd_core_competency: { type: "string", enum: CORE_COMPETENCIES },
    cba_mastery_level: { type: "integer", minimum: 1, maximum: 4 },
    engagement_score: { type: "integer", minimum: 1, maximum: 4 },
    identified_gap: { type: "string" },
    observed_strength: { type: "string" }
  },
  required: [
    "national_learner_id",
    "student_name",
    "grade",
    "school_tier",
    "resource_level",
    "learning_area",
    "kicd_core_competency",
    "cba_mastery_level",
    "engagement_score",
    "identified_gap",
    "observed_strength"
  ],
  additionalProperties: false
} as const;

export function assessmentSystemPrompt(): string {
  return `You are a Kenyan CBE assessment parser. Extract only facts supported by the teacher observation. Return one JSON object matching the supplied JSON Schema exactly.

Mastery is evidence about the assessed learning objective:
1 = could not begin or continue the core task even with step-by-step guidance.
2 = partial progress, frequent prompting, or an unfinished objective.
3 = lesson objectives completed independently and correctly.
4 = standard objectives plus independent extension work and peer mentoring.
Do not score confidence or participation as mastery.

Choose one primary competency based on demonstrated behavior:
- Communication and Collaboration: listening, explaining, sharing, teamwork.
- Critical Thinking and Problem Solving: reasoning, calculations, evidence.
- Imagination and Creativity: original design, expression, novel solutions.
- Citizenship: civic responsibility, ethics, community/environmental care.
- Digital Literacy: competent use of digital devices, software, or tools.
- Learning to Learn: reflection, study planning, and applying feedback.
- Self-Efficacy: confidence and persistence after setbacks.
Self-Efficacy is confidence/resilience; Learning to Learn is study/reflection behavior.
Use only observed facts. Do not invent learner identifiers, grade, or school resource level.`;
}

async function getEngine(): Promise<MLCEngine> {
  enginePromise ??= CreateMLCEngine(MODEL, { initProgressCallback: () => undefined });
  return enginePromise;
}

function isAssessmentPayload(value: unknown): value is AssessmentPayload {
  if (!value || typeof value !== "object" || Array.isArray(value)) return false;
  const parsed = value as Record<string, unknown>;
  const expectedKeys = Object.keys(extractionSchema.properties).sort();
  if (Object.keys(parsed).sort().join("|") !== expectedKeys.join("|")) return false;
  return (
    typeof parsed.national_learner_id === "string" &&
    parsed.national_learner_id.trim().length > 0 &&
    typeof parsed.student_name === "string" &&
    parsed.student_name.trim().length > 0 &&
    typeof parsed.grade === "string" &&
    parsed.grade.trim().length > 0 &&
    ["Primary", "Junior Secondary", "Senior Secondary"].includes(String(parsed.school_tier)) &&
    ["Low", "Medium", "High"].includes(String(parsed.resource_level)) &&
    typeof parsed.learning_area === "string" &&
    parsed.learning_area.trim().length > 0 &&
    CORE_COMPETENCIES.includes(parsed.kicd_core_competency as typeof CORE_COMPETENCIES[number]) &&
    Number.isInteger(parsed.cba_mastery_level) &&
    Number(parsed.cba_mastery_level) >= 1 &&
    Number(parsed.cba_mastery_level) <= 4 &&
    Number.isInteger(parsed.engagement_score) &&
    Number(parsed.engagement_score) >= 1 &&
    Number(parsed.engagement_score) <= 4 &&
    typeof parsed.identified_gap === "string" &&
    typeof parsed.observed_strength === "string"
  );
}

export async function assessObservation(
  observation: string
): Promise<AssessmentPayload> {
  if (!observation.trim()) throw new Error("Observation is required.");
  const engine = await getEngine();
  const response = await engine.chat.completions.create({
    messages: [
      { role: "system", content: assessmentSystemPrompt() },
      { role: "user", content: observation }
    ],
    temperature: 0,
    response_format: {
      type: "json_object",
      schema: JSON.stringify(extractionSchema)
    }
  });
  const content = response.choices[0]?.message.content;
  if (!content) throw new Error("The local model returned an empty assessment.");
  const parsed: unknown = JSON.parse(content);
  if (!isAssessmentPayload(parsed)) {
    throw new Error("The local model returned an invalid assessment.");
  }
  return parsed;
}
