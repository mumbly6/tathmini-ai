export const CORE_COMPETENCIES = [
  "Communication and Collaboration",
  "Critical Thinking and Problem Solving",
  "Imagination and Creativity",
  "Citizenship",
  "Digital Literacy",
  "Learning to Learn",
  "Self-Efficacy"
] as const;

export type CompetencyArea = typeof CORE_COMPETENCIES[number];
export type MasteryLevel = 1 | 2 | 3 | 4;

export type AssessmentPayload = {
  national_learner_id: string;
  student_name: string;
  grade: string;
  school_tier: "Primary" | "Junior Secondary" | "Senior Secondary";
  resource_level: "Low" | "Medium" | "High";
  learning_area: string;
  kicd_core_competency: CompetencyArea;
  cba_mastery_level: MasteryLevel;
  engagement_score: MasteryLevel;
  identified_gap: string;
  observed_strength: string;
};
