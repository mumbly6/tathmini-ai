package main

import (
	"log"

	"github.com/gofiber/fiber/v2"
	"github.com/mumbly6/tathmini-ai/backend/internal/config"
	"github.com/mumbly6/tathmini-ai/backend/internal/db"
	"github.com/mumbly6/tathmini-ai/backend/internal/handlers"
	"github.com/mumbly6/tathmini-ai/backend/internal/services"
)

func main() {
	cfg := config.Load()

	database, err := db.Connect(cfg.DatabaseURL)
	if err != nil {
		log.Fatalf("connect database: %v", err)
	}
	if err := db.Migrate(database); err != nil {
		log.Fatalf("migrate database: %v", err)
	}

	predictor, err := services.NewONNXPredictor(cfg.ONNXModelPath, cfg.ONNXRuntimeLibraryPath)
	if err != nil {
		log.Fatalf("load ONNX model: %v", err)
	}
	defer predictor.Close()

	app := fiber.New(fiber.Config{
		AppName:           "Tathmini AI",
		Concurrency:       256 * 1024,
		EnablePrintRoutes: cfg.Environment != "production",
	})

	handlers.RegisterRoutes(app, database, predictor)
	log.Printf("Tathmini AI API listening on :%s", cfg.Port)
	log.Fatal(app.Listen(":" + cfg.Port))
}
