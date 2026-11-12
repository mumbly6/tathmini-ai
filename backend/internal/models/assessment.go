package models

import (
	"time"

	"gorm.io/datatypes"
)

type CompetencyArea string

const (
	CommunicationCollaboration CompetencyArea = "Communication and Collaboration"
	CriticalThinking           CompetencyArea = "Critical Thinking and Problem Solving"
	CreativityImagination      CompetencyArea = "Creativity and Imagination"
	Citizenship                CompetencyArea = "Citizenship"
	DigitalLiteracy            CompetencyArea = "Digital Literacy"
	SelfEfficacy               CompetencyArea = "Self-efficacy"
	LearningToLearn            CompetencyArea = "Learning to Learn"
)

var CoreCompetencies = []CompetencyArea{
	CommunicationCollaboration,
	CriticalThinking,
	CreativityImagination,
	Citizenship,
	DigitalLiteracy,
	SelfEfficacy,
	LearningToLearn,
}

type MasteryLevel uint8

const (
	MasteryBeginning  MasteryLevel = 1
	MasteryDeveloping MasteryLevel = 2
	MasteryProficient MasteryLevel = 3
	MasteryExceeding  MasteryLevel = 4
)

type AssessmentPayload struct {
	CompetencyArea         CompetencyArea `json:"Competency_Area" validate:"required"`
	MasteryLevel           MasteryLevel   `json:"Mastery_Level" validate:"required,oneof=1 2 3 4"`
	ActionableIntervention string         `json:"Actionable_Intervention" validate:"required"`
	PedagogicalTags        []string       `json:"Pedagogical_Tags,omitempty"`
	ObservationText        string         `json:"Observation_Text,omitempty"`
}

type Learner struct {
	ID           string        `gorm:"type:uuid;default:gen_random_uuid();primaryKey" json:"id"`
	AdmissionNo  string        `gorm:"uniqueIndex;not null" json:"admission_no"`
	Name         string        `gorm:"not null" json:"name"`
	Grade        string        `json:"grade"`
	SchoolID     string        `gorm:"index" json:"school_id"`
	CreatedAt    time.Time     `json:"created_at"`
	UpdatedAt    time.Time     `json:"updated_at"`
	Observations []Observation `json:"observations,omitempty"`
}

type Observation struct {
	ID                     string         `gorm:"type:uuid;default:gen_random_uuid();primaryKey" json:"id"`
	LearnerID              string         `gorm:"type:uuid;not null;index" json:"learner_id"`
	CompetencyArea         CompetencyArea `gorm:"type:varchar(80);not null" json:"Competency_Area"`
	MasteryLevel           MasteryLevel   `gorm:"not null" json:"Mastery_Level"`
	ActionableIntervention string         `gorm:"type:text;not null" json:"Actionable_Intervention"`
	PedagogicalTags        datatypes.JSON `gorm:"type:jsonb" json:"Pedagogical_Tags"`
	ObservationText        string         `gorm:"type:text" json:"Observation_Text"`
	ObservedAt             time.Time      `gorm:"not null" json:"observed_at"`
	CreatedAt              time.Time      `json:"created_at"`
}

type Trajectory struct {
	ID                string         `gorm:"type:uuid;default:gen_random_uuid();primaryKey" json:"id"`
	LearnerID         string         `gorm:"type:uuid;not null;index" json:"learner_id"`
	CurrentCompetency CompetencyArea `gorm:"type:varchar(80);not null" json:"current_competency"`
	CurrentMastery    MasteryLevel   `gorm:"not null" json:"current_mastery"`
	PredictedPathway  string         `gorm:"type:text;not null" json:"predicted_pathway"`
	Confidence        float32        `json:"confidence"`
	GeneratedAt       time.Time      `json:"generated_at"`
}
