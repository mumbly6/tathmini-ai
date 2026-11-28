package services

import (
	"encoding/json"
	"fmt"
	"os"
)

type FeatureManifest struct {
	Models map[string]ModelFeatureManifest `json:"models"`
}

type ModelFeatureManifest struct {
	InputDim            int                 `json:"input_dim"`
	FeatureNames        []string            `json:"feature_names"`
	CategoricalFeatures map[string][]string `json:"categorical_features"`
	NumericFeatures     []string            `json:"numeric_features"`
}

func LoadFeatureManifest(path string) (FeatureManifest, error) {
	raw, err := os.ReadFile(path)
	if err != nil {
		return FeatureManifest{}, fmt.Errorf("read feature manifest: %w", err)
	}
	var manifest FeatureManifest
	if err := json.Unmarshal(raw, &manifest); err != nil {
		return FeatureManifest{}, fmt.Errorf("decode feature manifest: %w", err)
	}
	if len(manifest.Models) == 0 {
		return FeatureManifest{}, fmt.Errorf("feature manifest contains no models")
	}
	return manifest, nil
}

// EncodeFeatureVector applies the one-hot category order and numeric column
// order written by ml/train_ml_pipeline.py.
func EncodeFeatureVector(
	manifest ModelFeatureManifest,
	categorical map[string]string,
	numeric map[string]float32,
) ([]float32, error) {
	if manifest.InputDim <= 0 || len(manifest.FeatureNames) != manifest.InputDim {
		return nil, fmt.Errorf("invalid model feature manifest dimensions")
	}
	encoded := make(map[string]float32, manifest.InputDim)
	for column, categories := range manifest.CategoricalFeatures {
		for _, category := range categories {
			encoded[column+"_"+category] = 0
		}
		value, ok := categorical[column]
		if !ok {
			return nil, fmt.Errorf("missing categorical feature %q", column)
		}
		found := false
		for _, category := range categories {
			if value == category {
				encoded[column+"_"+category] = 1
				found = true
				break
			}
		}
		if !found {
			return nil, fmt.Errorf("unknown value %q for categorical feature %q", value, column)
		}
	}
	for _, column := range manifest.NumericFeatures {
		value, ok := numeric[column]
		if !ok {
			return nil, fmt.Errorf("missing numeric feature %q", column)
		}
		encoded[column] = value
	}

	vector := make([]float32, len(manifest.FeatureNames))
	for i, name := range manifest.FeatureNames {
		value, ok := encoded[name]
		if !ok {
			return nil, fmt.Errorf("manifest feature %q has no encoder value", name)
		}
		vector[i] = value
	}
	return vector, nil
}
