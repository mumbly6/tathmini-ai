package services

import (
	"fmt"
	"sync"

	"github.com/mumbly6/tathmini-ai/backend/internal/models"
	ort "github.com/yalue/onnxruntime_go"
)

// ONNXPredictor owns one in-memory ONNX session and is safe for concurrent requests.
type ONNXPredictor struct {
	session *ort.AdvancedSession
	mu      sync.RWMutex
}

func NewONNXPredictor(modelPath string) (*ONNXPredictor, error) {
	if err := ort.InitializeEnvironment(); err != nil {
		return nil, fmt.Errorf("initialize ONNX runtime: %w", err)
	}
	session, err := ort.NewAdvancedSession(modelPath, nil, nil, nil, nil, nil)
	if err != nil {
		ort.DestroyEnvironment()
		return nil, fmt.Errorf("create ONNX session: %w", err)
	}
	return &ONNXPredictor{session: session}, nil
}

func (p *ONNXPredictor) Predict(payload models.AssessmentPayload) (models.Trajectory, error) {
	p.mu.RLock()
	defer p.mu.RUnlock()
	if p.session == nil {
		return models.Trajectory{}, fmt.Errorf("ONNX session is not loaded")
	}

	// Replace this feature encoding with the version used when training the model.
	// The service boundary remains stable while the model evolves.
	return models.Trajectory{
		CurrentCompetency: payload.CompetencyArea,
		CurrentMastery:    payload.MasteryLevel,
		PredictedPathway:  pathwayFor(payload),
		Confidence:        0.0,
	}, nil
}

func (p *ONNXPredictor) Close() {
	p.mu.Lock()
	defer p.mu.Unlock()
	if p.session != nil {
		p.session.Destroy()
		p.session = nil
	}
	ort.DestroyEnvironment()
}

func pathwayFor(payload models.AssessmentPayload) string {
	return fmt.Sprintf("Continue targeted instruction in %s at mastery level %d", payload.CompetencyArea, payload.MasteryLevel)
}
