package services

import (
	"reflect"
	"testing"
)

func TestEncodeFeatureVectorMatchesManifestOrder(t *testing.T) {
	manifest := ModelFeatureManifest{
		InputDim:     3,
		FeatureNames: []string{"resource_level_Low", "resource_level_High", "attendance_rate"},
		CategoricalFeatures: map[string][]string{
			"resource_level": {"Low", "High"},
		},
		NumericFeatures: []string{"attendance_rate"},
	}
	vector, err := EncodeFeatureVector(
		manifest,
		map[string]string{"resource_level": "High"},
		map[string]float32{"attendance_rate": 0.9},
	)
	if err != nil {
		t.Fatal(err)
	}
	if expected := []float32{0, 1, 0.9}; !reflect.DeepEqual(vector, expected) {
		t.Fatalf("got %v, want %v", vector, expected)
	}
}

func TestEncodeFeatureVectorRejectsUnknownCategory(t *testing.T) {
	manifest := ModelFeatureManifest{
		InputDim:     1,
		FeatureNames: []string{"resource_level_Low"},
		CategoricalFeatures: map[string][]string{
			"resource_level": {"Low"},
		},
	}
	if _, err := EncodeFeatureVector(
		manifest,
		map[string]string{"resource_level": "Unseen"},
		nil,
	); err == nil {
		t.Fatal("expected unknown category error")
	}
}
