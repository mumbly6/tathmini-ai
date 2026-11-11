import { useMemo, useState } from 'react'
import './App.css'

const SYSTEM_PROMPT = `You are an education assessment extraction engine.
Always return strict JSON only with this exact shape:
{
  "Competency": "string",
  "Sentiment": "Positive|Neutral|Negative",
  "Learner_Type": "Visual|Auditory|Kinesthetic|Reading/Writing|Mixed"
}
If uncertain, use "Unknown" for the value. Do not add markdown, commentary, or extra keys.`

function App() {
  const [studentId, setStudentId] = useState('')
  const [utterance, setUtterance] = useState('')
  const [result, setResult] = useState(null)
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState('')

  const browserSupportsWebGPU = useMemo(
    () => typeof navigator !== 'undefined' && 'gpu' in navigator,
    [],
  )

  const extractJsonFromText = (text) => {
    const start = text.indexOf('{')
    const end = text.lastIndexOf('}')
    if (start < 0 || end < 0 || end <= start) {
      throw new Error('Model did not return JSON')
    }

    const parsed = JSON.parse(text.slice(start, end + 1))
    return {
      Competency: parsed.Competency ?? 'Unknown',
      Sentiment: parsed.Sentiment ?? 'Unknown',
      Learner_Type: parsed.Learner_Type ?? 'Unknown',
    }
  }

  const sendAssessment = async () => {
    if (!utterance.trim()) {
      setError('Please provide text from Android voice dictation before submitting.')
      return
    }

    setIsLoading(true)
    setError('')

    try {
      const { CreateMLCEngine } = await import('@mlc.ai/web-llm')
      const engine = await CreateMLCEngine('Llama-3.2-1B-Instruct-q4f16_1-MLC')

      const completion = await engine.chat.completions.create({
        temperature: 0,
        messages: [
          { role: 'system', content: SYSTEM_PROMPT },
          { role: 'user', content: utterance },
        ],
      })

      const modelText = completion.choices?.[0]?.message?.content ?? '{}'
      const tags = extractJsonFromText(modelText)

      const response = await fetch('/api/assessment', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          studentId,
          utterance,
          tags,
        }),
      })

      if (!response.ok) {
        throw new Error(`Backend error (${response.status})`)
      }

      const payload = await response.json()
      setResult(payload)
    } catch (submissionError) {
      setError(submissionError instanceof Error ? submissionError.message : 'Request failed')
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <main className="app-shell">
      <section className="card">
        <h1>Tathmini AI</h1>
        <p className="subtitle">
          Mobile-first PWA assessment helper. Use Android keyboard microphone to dictate learner
          responses.
        </p>

        {!browserSupportsWebGPU ? (
          <p className="warning">WebGPU was not detected. WebLLM inference may not run here.</p>
        ) : null}

        <label htmlFor="student-id">Student ID (optional)</label>
        <input
          id="student-id"
          type="text"
          value={studentId}
          onChange={(event) => setStudentId(event.target.value)}
          placeholder="e.g. STU-1024"
        />

        <label htmlFor="utterance">Learner input</label>
        <textarea
          id="utterance"
          rows="7"
          value={utterance}
          onChange={(event) => setUtterance(event.target.value)}
          placeholder="Tap Android keyboard mic and dictate learner response here..."
        />

        <button type="button" onClick={sendAssessment} disabled={isLoading}>
          {isLoading ? 'Analyzing...' : 'Analyze and send'}
        </button>

        {error ? <p className="error">{error}</p> : null}

        {result ? (
          <pre aria-live="polite">{JSON.stringify(result, null, 2)}</pre>
        ) : (
          <p className="hint">Model tags and backend response will appear here.</p>
        )}
      </section>
    </main>
  )
}

export default App
