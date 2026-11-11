# Tathmini AI

Offline-first ed-tech PWA scaffold with a lightweight Node.js backend.

## Project structure

- `/frontend` - React + Vite Progressive Web App with WebLLM tagging flow.
- `/backend` - Express API with PostgreSQL persistence boilerplate.

## Setup

```bash
# frontend
cd /home/runner/work/tathmini-ai/tathmini-ai/frontend
npm install
npm run dev

# backend (new terminal)
cd /home/runner/work/tathmini-ai/tathmini-ai/backend
npm install
cp .env.example .env
npm run dev
```

## Frontend flow (React/Vite PWA)

- Mobile-first chat-style UI uses `<textarea>` to support Android keyboard voice dictation.
- Uses `@mlc.ai/web-llm` package aliasing to `@mlc-ai/web-llm` from npm registry.
- Sends strict tagged JSON (`Competency`, `Sentiment`, `Learner_Type`) to `POST /api/assessment`.
- Registers service worker with `vite-plugin-pwa` and runtime cache strategies for API/CDN.

## Backend flow (Node/Express)

- `POST /api/assessment` validates tagged JSON, then attempts PostgreSQL insert.
- SQL schema is provided at `/backend/src/schema.sql`.
- `POST /api/notify-parent` is a mock external notification trigger payload.

## Suggested deployment notes

- Frontend: static host or CDN with HTTPS + service worker support.
- Backend: container/service host with `PORT`, `DATABASE_URL`, and optional TLS DB settings.
- For WebGPU acceleration, use a Chromium-based browser with WebGPU enabled.
