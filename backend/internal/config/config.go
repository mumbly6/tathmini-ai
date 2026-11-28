package config

import (
	"os"

	"github.com/joho/godotenv"
)

type Config struct {
	Port                   string
	Environment            string
	DatabaseURL            string
	ONNXModelPath          string
	ONNXRuntimeLibraryPath string
}

func Load() Config {
	_ = godotenv.Load()
	return Config{
		Port:                   env("PORT", "8080"),
		Environment:            env("APP_ENV", "development"),
		DatabaseURL:            env("DATABASE_URL", "host=localhost user=postgres password=postgres dbname=tathmini port=5432 sslmode=disable"),
		ONNXModelPath:          env("ONNX_MODEL_PATH", "../models/xgb_pathway_fit.onnx"),
		ONNXRuntimeLibraryPath: env("ONNX_RUNTIME_LIBRARY_PATH", ""),
	}
}

func env(key, fallback string) string {
	if value := os.Getenv(key); value != "" {
		return value
	}
	return fallback
}
