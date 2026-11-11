import { Pool } from 'pg'

const hasConnectionConfig = Boolean(process.env.DATABASE_URL || process.env.PGHOST)

export const pool = hasConnectionConfig
  ? new Pool({
      connectionString: process.env.DATABASE_URL,
      ssl: process.env.PGSSLMODE === 'require' ? { rejectUnauthorized: false } : false,
    })
  : null

export async function saveAssessment({ studentId, utterance, tags }) {
  if (!pool) {
    return { persisted: false, reason: 'Database not configured' }
  }

  const insert = await pool.query(
    `INSERT INTO student_assessments (student_id, utterance, competency, sentiment, learner_type)
     VALUES ($1, $2, $3, $4, $5)
     RETURNING id, student_id AS "studentId", competency, sentiment, learner_type AS "learnerType", created_at AS "createdAt"`,
    [studentId || null, utterance, tags.Competency, tags.Sentiment, tags.Learner_Type],
  )

  return { persisted: true, record: insert.rows[0] }
}
