CREATE TABLE IF NOT EXISTS student_assessments (
  id BIGSERIAL PRIMARY KEY,
  student_id TEXT,
  utterance TEXT NOT NULL,
  competency TEXT NOT NULL,
  sentiment TEXT NOT NULL,
  learner_type TEXT NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
