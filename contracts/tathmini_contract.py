import json
from typing import Any

KICD_COMPETENCIES = [
    "Communication and Collaboration",
    "Critical Thinking and Problem Solving",
    "Imagination and Creativity",
    "Citizenship",
    "Digital Literacy",
    "Learning to Learn",
    "Self-Efficacy",
]
SCHOOL_TIERS = ["Primary", "Junior Secondary", "Senior Secondary"]
RESOURCE_LEVELS = ["Low", "Medium", "High"]
SENIOR_PATHWAYS = [
    "STEM",
    "Social Sciences",
    "Arts and Sports Science",
    "Foundational",
]
INTERVENTIONS = [
    "Peer Pairing",
    "Practical Group Task",
    "Local Visual Aids",
    "Structured Revision Log",
    "Parental SMS Follow-up",
    "1-on-1 Remediation",
    "Enrichment & Peer Leadership",
]

EXTRACTION_JSON_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "national_learner_id": {"type": "string", "minLength": 1},
        "student_name": {"type": "string", "minLength": 1},
        "grade": {"type": "string", "minLength": 1},
        "school_tier": {"type": "string", "enum": SCHOOL_TIERS},
        "resource_level": {"type": "string", "enum": RESOURCE_LEVELS},
        "learning_area": {"type": "string", "minLength": 1},
        "kicd_core_competency": {
            "type": "string",
            "enum": KICD_COMPETENCIES,
        },
        "cba_mastery_level": {
            "type": "integer",
            "minimum": 1,
            "maximum": 4,
        },
        "engagement_score": {
            "type": "integer",
            "minimum": 1,
            "maximum": 4,
        },
        "identified_gap": {"type": "string"},
        "observed_strength": {"type": "string"},
    },
    "required": [
        "national_learner_id",
        "student_name",
        "grade",
        "school_tier",
        "resource_level",
        "learning_area",
        "kicd_core_competency",
        "cba_mastery_level",
        "engagement_score",
        "identified_gap",
        "observed_strength",
    ],
    "additionalProperties": False,
}

COMPETENCY_ALIASES = {
    "communication": "Communication and Collaboration",
    "communication and collaboration": "Communication and Collaboration",
    "critical thinking": "Critical Thinking and Problem Solving",
    "problem solving": "Critical Thinking and Problem Solving",
    "critical thinking and problem solving": "Critical Thinking and Problem Solving",
    "creativity": "Imagination and Creativity",
    "imagination": "Imagination and Creativity",
    "imagination and creativity": "Imagination and Creativity",
    "citizenship": "Citizenship",
    "digital literacy": "Digital Literacy",
    "learning to learn": "Learning to Learn",
    "self-efficacy": "Self-Efficacy",
    "self efficacy": "Self-Efficacy",
}


def validate_and_sanitize_extraction(
    raw_payload: str | dict[str, Any],
) -> tuple[bool, dict[str, Any], str]:
    """Validate an extraction payload and normalize known competency aliases."""
    try:
        data = json.loads(raw_payload) if isinstance(raw_payload, str) else dict(raw_payload)
    except (json.JSONDecodeError, TypeError, ValueError) as exc:
        return False, {}, f"Invalid JSON syntax: {exc}"

    if not isinstance(data, dict):
        return False, {}, "Payload must be a JSON object"

    required = set(EXTRACTION_JSON_SCHEMA["required"])
    missing = required - data.keys()
    extra = data.keys() - required
    if missing:
        return False, data, f"Missing required keys: {sorted(missing)}"
    if extra:
        return False, data, f"Unexpected keys: {sorted(extra)}"

    for key in (
        "national_learner_id",
        "student_name",
        "grade",
        "learning_area",
        "identified_gap",
        "observed_strength",
    ):
        if not isinstance(data[key], str):
            return False, data, f"{key} must be a string"
        if key in {
            "national_learner_id",
            "student_name",
            "grade",
            "learning_area",
        } and not data[key].strip():
            return False, data, f"{key} must not be empty"

    if not isinstance(data["school_tier"], str) or data["school_tier"] not in SCHOOL_TIERS:
        return False, data, f"Invalid school_tier: {data['school_tier']!r}"
    if not isinstance(data["resource_level"], str) or data["resource_level"] not in RESOURCE_LEVELS:
        return False, data, f"Invalid resource_level: {data['resource_level']!r}"

    competency = data["kicd_core_competency"]
    if not isinstance(competency, str):
        return False, data, "kicd_core_competency must be a string"
    if competency not in KICD_COMPETENCIES:
        mapped = COMPETENCY_ALIASES.get(competency.strip().casefold())
        if mapped is None:
            return False, data, f"Invalid kicd_core_competency: {competency!r}"
        data["kicd_core_competency"] = mapped

    for key in ("cba_mastery_level", "engagement_score"):
        score = data[key]
        if isinstance(score, bool) or not isinstance(score, int):
            return False, data, f"{key} must be an integer"
        if score not in (1, 2, 3, 4):
            return False, data, f"{key} must be between 1 and 4"

    return True, data, ""
