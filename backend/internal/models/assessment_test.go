package models

import "testing"

func TestExtractionPayloadUsesCanonicalCompetencyAndScores(t *testing.T) {
	payload := ExtractionPayload{
		NationalLearnerID: "KE-0001",
		StudentName:       "Amina",
		Grade:             "Grade 5",
		SchoolTier:        "Primary",
		ResourceLevel:     "Low",
		LearningArea:      "Integrated Science",
		Competency:        CommunicationCollaboration,
		MasteryLevel:      MasteryDeveloping,
		EngagementScore:   MasteryProficient,
	}
	if err := payload.Validate(); err != nil {
		t.Fatal(err)
	}
	payload.Competency = "Exceeding Expectations"
	if err := payload.Validate(); err == nil {
		t.Fatal("expected invalid competency to fail")
	}
}
