package services

import (
	"fmt"
	"sync"

	"github.com/mumbly6/tathmini-ai/backend/internal/models"
	ort "github.com/yalue/onnxruntime_go"
)

// ONNXPredictor owns one in-memory ONNX session and is safe for concurrent requests.
type ONNXPredictor struct {
	session *ort.DynamicAdvancedSession
	input   string
	outputs []string
	columns int64
	mu      sync.RWMutex
}

func NewONNXPredictor(modelPath, runtimeLibraryPath string) (*ONNXPredictor, error) {
	if runtimeLibraryPath != "" {
		ort.SetSharedLibraryPath(runtimeLibraryPath)
	}
	if err := ort.InitializeEnvironment(); err != nil {
		return nil, fmt.Errorf("initialize ONNX runtime: %w", err)
	}
	inputs, outputs, err := ort.GetInputOutputInfo(modelPath)
	if err != nil {
		ort.DestroyEnvironment()
		return nil, fmt.Errorf("inspect ONNX model: %w", err)
	}
	if len(inputs) != 1 || len(inputs[0].Dimensions) != 2 || inputs[0].Dimensions[1] <= 0 {
		ort.DestroyEnvironment()
		return nil, fmt.Errorf("ONNX model must have one rank-2 input with fixed feature width")
	}
	inputNames := []string{inputs[0].Name}
	outputNames := make([]string, len(outputs))
	for i, output := range outputs {
		outputNames[i] = output.Name
	}
	session, err := ort.NewDynamicAdvancedSession(modelPath, inputNames, outputNames, nil)
	if err != nil {
		ort.DestroyEnvironment()
		return nil, fmt.Errorf("create ONNX session: %w", err)
	}
	return &ONNXPredictor{
		session: session,
		input:   inputs[0].Name,
		outputs: outputNames,
		columns: inputs[0].Dimensions[1],
	}, nil
}

func (p *ONNXPredictor) Predict(payload models.AssessmentPayload) (models.Trajectory, error) {
	return models.Trajectory{}, fmt.Errorf(
		"assessment payload lacks the historical and school features required by the ONNX model",
	)
}

// PredictVector runs a pre-encoded row from feature_manifest.json through the model.
// The caller must apply the manifest's categorical one-hot encoding in feature order.
func (p *ONNXPredictor) PredictVector(features []float32) ([][]float64, error) {
	p.mu.Lock()
	defer p.mu.Unlock()
	if p.session == nil {
		return nil, fmt.Errorf("ONNX session is not loaded")
	}
	if int64(len(features)) != p.columns {
		return nil, fmt.Errorf("feature width mismatch: got %d, want %d", len(features), p.columns)
	}

	input, err := ort.NewTensor(ort.NewShape(1, p.columns), features)
	if err != nil {
		return nil, fmt.Errorf("create ONNX input tensor: %w", err)
	}
	defer input.Destroy()

	inputValues := []ort.Value{input}
	outputValues := make([]ort.Value, len(p.outputs))
	if err := p.session.Run(inputValues, outputValues); err != nil {
		return nil, fmt.Errorf("run ONNX inference: %w", err)
	}
	defer func() {
		for _, output := range outputValues {
			if output != nil {
				output.Destroy()
			}
		}
	}()

	converted := make([][]float64, len(outputValues))
	for i, output := range outputValues {
		switch tensor := output.(type) {
		case *ort.Tensor[float32]:
			converted[i] = make([]float64, len(tensor.GetData()))
			for j, value := range tensor.GetData() {
				converted[i][j] = float64(value)
			}
		case *ort.Tensor[float64]:
			converted[i] = append([]float64(nil), tensor.GetData()...)
		case *ort.Tensor[int64]:
			converted[i] = make([]float64, len(tensor.GetData()))
			for j, value := range tensor.GetData() {
				converted[i][j] = float64(value)
			}
		case *ort.Tensor[int32]:
			converted[i] = make([]float64, len(tensor.GetData()))
			for j, value := range tensor.GetData() {
				converted[i][j] = float64(value)
			}
		default:
			return nil, fmt.Errorf("unsupported ONNX output tensor type %T", output)
		}
	}
	return converted, nil
}

func (p *ONNXPredictor) Close() {
	p.mu.Lock()
	defer p.mu.Unlock()
	if p.session != nil {
		p.session.Destroy()
		p.session = nil
	}
	_ = ort.DestroyEnvironment()
}
