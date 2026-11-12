"use client";

import { useState } from "react";
import { assessObservation } from "../lib/llm";
import { enqueueObservation } from "../lib/offline-queue";

export default function Home() {
  const [text, setText] = useState("");
  const [status, setStatus] = useState("");

  async function submit() {
    setStatus("Analysing locally...");
    try {
      const assessment = await assessObservation(text);
      await enqueueObservation(assessment);
      setText("");
      setStatus("Saved offline and ready to sync.");
    } catch (error) {
      setStatus(error instanceof Error ? error.message : "Unable to assess observation.");
    }
  }

  return (
    <main>
      <h1>Tathmini AI</h1>
      <p>Offline-first competency assessment</p>
      <textarea value={text} onChange={(event) => setText(event.target.value)} placeholder="Describe the learner's observation..." />
      <button onClick={submit} disabled={!text.trim()}>Assess and save</button>
      <p aria-live="polite">{status}</p>
    </main>
  );
}
