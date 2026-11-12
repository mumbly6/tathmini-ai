package handlers

import (
	"encoding/json"
	"net/http"
	"time"

	"github.com/gofiber/fiber/v2"
	"github.com/google/uuid"
	"gorm.io/datatypes"
	"gorm.io/gorm"

	"github.com/mumbly6/tathmini-ai/backend/internal/models"
	"github.com/mumbly6/tathmini-ai/backend/internal/services"
)

func RegisterRoutes(app *fiber.App, database *gorm.DB, predictor *services.ONNXPredictor) {
	app.Get("/healthz", func(c *fiber.Ctx) error {
		return c.JSON(fiber.Map{"status": "ok", "service": "tathmini-ai"})
	})

	api := app.Group("/api/v1")
	api.Post("/learners/:learnerID/observations", createObservation(database, predictor))
	api.Get("/learners/:learnerID/trajectory", getTrajectory(database))
}

func createObservation(database *gorm.DB, predictor *services.ONNXPredictor) fiber.Handler {
	return func(c *fiber.Ctx) error {
		var payload models.AssessmentPayload
		if err := c.BodyParser(&payload); err != nil {
			return c.Status(http.StatusBadRequest).JSON(fiber.Map{"error": "invalid JSON payload"})
		}
		if err := validatePayload(payload); err != nil {
			return c.Status(http.StatusUnprocessableEntity).JSON(fiber.Map{"error": err.Error()})
		}
		learnerID := c.Params("learnerID")
		var learner models.Learner
		if err := database.First(&learner, "id = ?", learnerID).Error; err != nil {
			return c.Status(http.StatusNotFound).JSON(fiber.Map{"error": "learner not found"})
		}

		trajectory, err := predictor.Predict(payload)
		if err != nil {
			return c.Status(http.StatusServiceUnavailable).JSON(fiber.Map{"error": "pathway prediction unavailable"})
		}
		tags, _ := json.Marshal(payload.PedagogicalTags)
		observation := models.Observation{
			ID: uuid.NewString(), LearnerID: learnerID, CompetencyArea: payload.CompetencyArea,
			MasteryLevel: payload.MasteryLevel, ActionableIntervention: payload.ActionableIntervention,
			PedagogicalTags: datatypes.JSON(tags), ObservationText: payload.ObservationText,
			ObservedAt: time.Now().UTC(),
		}
		trajectory.ID = uuid.NewString()
		trajectory.LearnerID = learnerID
		trajectory.GeneratedAt = time.Now().UTC()
		if err := database.Transaction(func(tx *gorm.DB) error {
			if err := tx.Create(&observation).Error; err != nil {
				return err
			}
			return tx.Create(&trajectory).Error
		}); err != nil {
			return c.Status(http.StatusInternalServerError).JSON(fiber.Map{"error": "save observation failed"})
		}
		return c.Status(http.StatusCreated).JSON(fiber.Map{"observation": observation, "trajectory": trajectory})
	}
}

func getTrajectory(database *gorm.DB) fiber.Handler {
	return func(c *fiber.Ctx) error {
		var trajectory models.Trajectory
		if err := database.Where("learner_id = ?", c.Params("learnerID")).Order("generated_at DESC").First(&trajectory).Error; err != nil {
			return c.Status(http.StatusNotFound).JSON(fiber.Map{"error": "trajectory not found"})
		}
		return c.JSON(trajectory)
	}
}

func validatePayload(payload models.AssessmentPayload) error {
	validCompetency := false
	for _, competency := range models.CoreCompetencies {
		if payload.CompetencyArea == competency {
			validCompetency = true
			break
		}
	}
	if !validCompetency {
		return fiber.ErrBadRequest
	}
	if payload.MasteryLevel < models.MasteryBeginning || payload.MasteryLevel > models.MasteryExceeding {
		return fiber.ErrBadRequest
	}
	if payload.ActionableIntervention == "" {
		return fiber.ErrBadRequest
	}
	return nil
}
