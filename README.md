# Tathmini AI

Offline-first educational assessment platform aligned with the KICD core competencies.

## Structure

- `backend/` - Go 1.22, Fiber, GORM, PostgreSQL, and ONNX inference boundary.
- `frontend/` - Next.js PWA, IndexedDB offline queue, and `@mlc-ai/web-llm` local inference.
- `contracts/` - Python extraction schema and deterministic payload validation.
- `ml/` - Synthetic-fixture training and ONNX export pipeline.

## Synthetic ML pipeline audit

The generated CSVs, model scores, cluster names, and extraction benchmark are
development fixtures only. They are not human-labelled KICD evidence and must
not be used for learner placement, risk decisions, interventions, or claims of
field accuracy. Passing `tests/verify_all_gates.py` verifies artifact consistency
and ONNX parity on those fixtures only; it is not operational approval.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r ml/requirements.txt
.venv/bin/python -m pip install -r tests/extraction/requirements.txt
.venv/bin/python build_tathmini_dataset.py
.venv/bin/python ml/train_ml_pipeline.py
.venv/bin/python tests/verify_all_gates.py
```

For the Ollama benchmark, install `llama3.2:1b`, start Ollama separately, then
run `python tests/extraction/benchmark_extractor.py` from the repository root.
The benchmark intentionally exits nonzero when any quality threshold fails.

Model files and manifests are generated locally under the ignored `models/`
directory. A deployment still needs an authenticated learner/history data
contract, real educator-labelled validation data, an operational sync flow,
and integration of the generated feature manifest with observation handling in
Go. Do not send real learner data to this synthetic development pipeline.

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

Train the models from the repository root before starting the API. The default
ONNX path is `../models/xgb_pathway_fit.onnx` relative to `backend/`. Install
the native ONNX Runtime library for your platform and set
`ONNX_RUNTIME_LIBRARY_PATH` if it is not discoverable by the Go runtime.
The Go service can encode manifest-ordered feature vectors and execute ONNX,
but the observation endpoint does not yet assemble historical learner features
or connect inference to an authorized sync workflow.