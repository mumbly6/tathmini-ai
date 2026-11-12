package db

import (
	"gorm.io/driver/postgres"
	"gorm.io/gorm"

	"github.com/mumbly6/tathmini-ai/backend/internal/models"
)

func Connect(databaseURL string) (*gorm.DB, error) {
	return gorm.Open(postgres.Open(databaseURL), &gorm.Config{})
}

func Migrate(database *gorm.DB) error {
	return database.AutoMigrate(
		&models.Learner{},
		&models.Observation{},
		&models.Trajectory{},
	)
}
