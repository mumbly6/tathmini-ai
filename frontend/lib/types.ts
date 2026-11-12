export const CORE_COMPETENCIES = [
  "Communication and Collaboration",
  "Critical Thinking and Problem Solving",
  "Creativity and Imagination",
  "Citizenship",
  "Digital Literacy",
  "Self-efficacy",
  "Learning to Learn"
] as const;

export type CompetencyArea = typeof CORE_COMPETENCIES[number];
export type MasteryLevel = 1 | 2 | 3 | 4;

export type AssessmentPayload = {
  Competency_Area: CompetencyArea;
  Mastery_Level: MasteryLevel;
  Actionable_Intervention: string;
  Pedagogical_Tags: string[];
  Observation_Text: string;
};
