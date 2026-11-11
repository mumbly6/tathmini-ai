import cors from 'cors'
import dotenv from 'dotenv'
import express from 'express'
import { saveAssessment } from './db.js'

dotenv.config()

const app = express()

app.use(cors())
app.use(express.json())

app.get('/health', (_request, response) => {
  response.json({ status: 'ok' })
})

app.post('/api/assessment', async (request, response) => {
  const { studentId = '', utterance = '', tags = {} } = request.body || {}

  if (!utterance || !tags.Competency || !tags.Sentiment || !tags.Learner_Type) {
    response.status(400).json({
      error: 'utterance and tags {Competency, Sentiment, Learner_Type} are required',
    })
    return
  }

  try {
    const storageResult = await saveAssessment({ studentId, utterance, tags })
    response.status(201).json({
      received: true,
      studentId: studentId || null,
      tags,
      storage: storageResult,
    })
  } catch (error) {
    response.status(500).json({
      error: 'Failed to save assessment',
      details: error instanceof Error ? error.message : 'Unknown error',
    })
  }
})

app.post('/api/notify-parent', async (request, response) => {
  const { channel = 'sms', parentContact, message, studentId } = request.body || {}

  if (!parentContact || !message) {
    response.status(400).json({
      error: 'parentContact and message are required',
    })
    return
  }

  response.json({
    queued: true,
    provider: 'mock-notifier',
    payload: {
      channel,
      parentContact,
      message,
      studentId: studentId || null,
    },
  })
})

const port = Number(process.env.PORT || 8080)

if (process.env.NODE_ENV !== 'test') {
  app.listen(port, () => {
    console.log(`Tathmini backend listening on :${port}`)
  })
}

export default app
