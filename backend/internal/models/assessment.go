package models

import (
	"fmt"
	"strings"
	"time"

	"gorm.io/datatypes"
)

type CompetencyArea string

const (
	CommunicationCollaboration CompetencyArea = "Communication and Collaboration"
	CriticalThinking           CompetencyArea = "Critical Thinking and Problem Solving"
	CreativityImagination      CompetencyArea = "Imagination and Creativity"
	Citizenship                CompetencyArea = "Citizenship"
	DigitalLiteracy            CompetencyArea = "Digital Literacy"
	SelfEfficacy               CompetencyArea = "Self-Efficacy"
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

type ExtractionPayload struct {
	NationalLearnerID string         `json:"national_learner_id"`
	StudentName       string         `json:"student_name"`
	Grade             string         `json:"grade"`
	SchoolTier        string         `json:"school_tier"`
	ResourceLevel     string         `json:"resource_level"`
	LearningArea      string         `json:"learning_area"`
	Competency        CompetencyArea `json:"kicd_core_competency"`
	MasteryLevel      MasteryLevel   `json:"cba_mastery_level"`
	EngagementScore   MasteryLevel   `json:"engagement_score"`
	IdentifiedGap     string         `json:"identified_gap"`
	ObservedStrength  string         `json:"observed_strength"`
}

func (p ExtractionPayload) Validate() error {
	for _, field := range []struct {
		name  string
		value string
	}{
		{"national_learner_id", p.NationalLearnerID},
		{"student_name", p.StudentName},
		{"grade", p.Grade},
		{"learning_area", p.LearningArea},
	} {
		if strings.TrimSpace(field.value) == "" {
			return fmt.Errorf("%s is required", field.name)
		}
	}
	if !contains([]string{"Primary", "Junior Secondary", "Senior Secondary"}, p.SchoolTier) {
		return fmt.Errorf("invalid school_tier: %q", p.SchoolTier)
	}
	if !contains([]string{"Low", "Medium", "High"}, p.ResourceLevel) {
		return fmt.Errorf("invalid resource_level: %q", p.ResourceLevel)
	}
	if !containsCompetency(p.Competency) {
		return fmt.Errorf("invalid kicd_core_competency: %q", p.Competency)
	}
	if p.MasteryLevel < MasteryBeginning || p.MasteryLevel > MasteryExceeding {
		return fmt.Errorf("cba_mastery_level must be from 1 to 4")
	}
	if p.EngagementScore < MasteryBeginning || p.EngagementScore > MasteryExceeding {
		return fmt.Errorf("engagement_score must be from 1 to 4")
	}
	return nil
}

func contains(values []string, target string) bool {
	for _, value := range values {
		if value == target {
			return true
		}
	}
	return false
}

func containsCompetency(target CompetencyArea) bool {
	for _, competency := range CoreCompetencies {
		if competency == target {
			return true
		}
	}
	return false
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
