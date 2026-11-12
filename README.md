# Tathmini AI

Offline-first educational assessment platform aligned with the KICD core competencies.

## Structure

- `backend/` - Go 1.22, Fiber, GORM, PostgreSQL, and ONNX inference boundary.
- `frontend/` - Next.js PWA, IndexedDB offline queue, and `@mlc-ai/web-llm` local inference.

## Local development

```bash
docker compose up -d postgres
cd backend
cp .env.example .env
go mod tidy
go run ./cmd/server
```

In another terminal:

```bash
cd frontend
npm install
npm run dev
```

Place the trained model at `backend/models/pathway-classifier.onnx` or set `ONNX_MODEL_PATH`.
The ONNX predictor is intentionally isolated behind a service boundary so model-specific tensor
encoding can be added without changing the HTTP API.