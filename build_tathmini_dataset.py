"""Generate deterministic synthetic fixtures for pipeline development only.

These fixtures are not a substitute for human-labelled classroom data and must
not be used to validate educational decisions or make claims of field accuracy.
"""

import csv
import json
import random

import numpy as np

SEED = 42
TOTAL_OBSERVATIONS = 3000
TOTAL_PROFILES = 1000
random.seed(SEED)
np.random.seed(SEED)

FIRST_NAMES = [
    "Amina", "Brian", "Faith", "Kevin", "Wanjiku", "Mutua", "Naliaka", "Abdi",
    "Cherono", "Baraka", "Otieno", "Chebet", "Kamau", "Makena", "Kiprop",
    "Zawadi", "Omondi", "Njeri", "Hassan", "Moraa", "Mwangi", "Nekesa",
    "Juma", "Atieno", "Kiptoo", "Sainapei", "Mwende", "Ochieng", "Halima", "Barasa",
]
LAST_NAMES = [
    "Hassan", "Kamau", "Chebet", "Otieno", "Mwangi", "Musyoka", "Wekesa",
    "Mohamed", "Kiprop", "Mwalimu", "Odhiambo", "Njoroge", "Mutiso", "Koech",
    "Wafula", "Abubakar", "Githae", "Nyambura", "Simiyu", "Bett",
]
GRADES = [
    ("Grade 1", "Primary", True),
    ("Grade 2", "Primary", True),
    ("Grade 3", "Primary", True),
    ("Grade 4", "Primary", True),
    ("Grade 5", "Primary", True),
    ("Grade 6", "Primary", True),
    ("Grade 7", "Junior Secondary", False),
    ("Grade 8", "Junior Secondary", False),
    ("Grade 9", "Junior Secondary", False),
    ("Grade 10", "Senior Secondary", False),
    ("Grade 11", "Senior Secondary", False),
    ("Grade 12", "Senior Secondary", False),
]
COMPETENCIES = [
    {
        "en": "Communication and Collaboration",
        "sw": "Mawasiliano na Ushirikiano",
        "subjects": ["Integrated Science", "English", "Kiswahili", "Social Studies"],
        "pathway": "Social Sciences",
        "gap": "hesitated to share findings and listen to teammates",
        "strength": "organized group roles and explained ideas clearly to peers",
        "sw_behavior": "alieleza mawazo kwa wenzake na kushirikiana nao",
    },
    {
        "en": "Critical Thinking and Problem Solving",
        "sw": "Fikra Tunduizi",
        "subjects": ["Mathematics", "Integrated Science", "Pre-Technical Studies", "Agriculture"],
        "pathway": "STEM",
        "gap": "struggled to solve multi-step equations and check the reasoning",
        "strength": "tested alternative solutions and explained each logical step",
        "sw_behavior": "alitumia hatua za mantiki kutatua hesabu",
    },
    {
        "en": "Imagination and Creativity",
        "sw": "Ubunifu",
        "subjects": ["Creative Arts and Sports", "Pre-Technical Studies", "English"],
        "pathway": "Arts and Sports Science",
        "gap": "found it difficult to develop an original design from the materials",
        "strength": "designed an original model from locally available materials",
        "sw_behavior": "alitengeneza mfano wa kipekee kwa kutumia vifaa vilivyopatikana",
    },
    {
        "en": "Citizenship",
        "sw": "Uraia",
        "subjects": ["Social Studies", "Religious Education", "Agriculture"],
        "pathway": "Social Sciences",
        "gap": "struggled to connect community rules with civic responsibility",
        "strength": "proposed fair community rules and helped with the school cleanup",
        "sw_behavior": "alipendekeza kanuni za haki na kusaidia usafi wa shule",
    },
    {
        "en": "Digital Literacy",
        "sw": "Ujuzi wa Kidijitali",
        "subjects": ["Pre-Technical Studies", "Integrated Science", "Mathematics"],
        "pathway": "STEM",
        "gap": "needed support saving files and using spreadsheet formulas",
        "strength": "used spreadsheet tools accurately and organized digital files",
        "sw_behavior": "alitumia programu ya kompyuta na kuhifadhi faili vizuri",
    },
    {
        "en": "Learning to Learn",
        "sw": "Kujifunza Jinsi ya Kujifunza",
        "subjects": ["English", "Mathematics", "Integrated Science", "Kiswahili"],
        "pathway": "STEM",
        "gap": "did not review feedback or plan independent revision",
        "strength": "reviewed correction notes and kept a structured revision log",
        "sw_behavior": "alikagua maoni ya mwalimu na kupanga muda wa kujisomea",
    },
    {
        "en": "Self-Efficacy",
        "sw": "Kujiamini",
        "subjects": ["Kiswahili", "English", "Creative Arts and Sports", "Mathematics"],
        "pathway": "Arts and Sports Science",
        "gap": "lost confidence after an early mistake and stopped attempting the task",
        "strength": "persisted after setbacks and presented confidently despite nerves",
        "sw_behavior": "aliendelea kujaribu baada ya kushindwa na akazungumza kwa kujiamini",
    },
]
RESOURCES = {
    "Low": "large rural class with shared textbooks and improvised materials",
    "Medium": "peri-urban class with shared science kits and printed worksheets",
    "High": "well-equipped lab with individual devices and full apparatus",
}
RESOURCE_MULTIPLIER = {"Low": 1.05, "Medium": 1.0, "High": 0.95}
INTERVENTIONS = [
    "Peer Pairing",
    "Practical Group Task",
    "Local Visual Aids",
    "Structured Revision Log",
    "Parental SMS Follow-up",
    "1-on-1 Remediation",
    "Enrichment & Peer Leadership",
]


def intervention_for(resource: str, mastery: int, competency: str) -> str:
    if mastery >= 3:
        return "Enrichment & Peer Leadership"
    if resource == "Low":
        if competency == "Self-Efficacy" and mastery == 1:
            return "Parental SMS Follow-up"
        if competency in {"Critical Thinking and Problem Solving", "Digital Literacy"}:
            return "Local Visual Aids"
        return "Practical Group Task"
    if mastery == 1:
        return "1-on-1 Remediation"
    if competency == "Learning to Learn":
        return "Structured Revision Log"
    return "Peer Pairing"


def mastery_note(level: int) -> str:
    cues = {
        1: "could not begin the core task and could not continue even after step-by-step guidance",
        2: "made partial progress but needed frequent teacher prompts and left one part unfinished",
        3: "completed the lesson objectives independently and checked the work",
        4: "completed extension challenges independently and then mentored classmates",
    }
    return cues[level]


llm_rows = []
ml_rows = []

for index in range(1, TOTAL_OBSERVATIONS + 1):
    learner_id = f"KE-{index:04d}"
    student_name = f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"
    grade, school_tier, foundational = random.choice(GRADES)
    resource = random.choice(list(RESOURCES))
    competency = random.choice(COMPETENCIES)
    subject = random.choice(competency["subjects"])
    mastery = (index - 1) % 4 + 1
    at_risk = int(mastery <= 2)

    # Predictor variables overlap across risk groups; synthetic relationship is
    # intentionally noisy and does not encode the target with a hard threshold.
    if at_risk:
        prior_mean, attendance_mean, engagement_mean = 1.95, 0.78, 1.95
    else:
        prior_mean, attendance_mean, engagement_mean = 3.10, 0.90, 3.25
    prev_two = int(np.clip(round(np.random.normal(prior_mean, 0.8)), 1, 4))
    prev_one = int(np.clip(round(np.random.normal(prior_mean + 0.1, 0.75)), 1, 4))
    engagement = int(np.clip(round(np.random.normal(engagement_mean, 0.85)), 1, 4))
    attendance = round(float(np.clip(np.random.normal(attendance_mean, 0.10), 0.55, 1.0)), 2)
    observation_count = random.randint(3, 20)
    mastery_delta = prev_one - prev_two
    composite = mastery * 0.65 + engagement * 0.35
    normalized = round(min(4.0, composite * RESOURCE_MULTIPLIER[resource]), 3)

    if foundational:
        pathway = "Foundational"
    else:
        pathway = competency["pathway"] if random.random() < 0.8 else random.choice(
            ["STEM", "Social Sciences", "Arts and Sports Science"]
        )
    intervention = intervention_for(resource, mastery, competency["en"])
    gap = competency["gap"] if at_risk else "None"
    strength = competency["strength"]

    # This fixture is purpose-built synthetic prose. No competency label or
    # mastery number is given in Task A, avoiding direct answer leakage.
    note = (
        f"In {grade} {subject} at a {resource.lower()}-resource {school_tier} school "
        f"({RESOURCES[resource]}), {student_name} ({learner_id}) "
        f"{mastery_note(mastery)}. "
        f"The learner {competency['gap'] if at_risk else competency['strength']}. "
        f"During group work, they {competency['strength']}."
    )
    if index % 3 == 0:
        note += f" Kwa Kiswahili: {competency['sw_behavior']}."
    record = {
        "national_learner_id": learner_id,
        "student_name": student_name,
        "grade": grade,
        "school_tier": school_tier,
        "resource_level": resource,
        "learning_area": subject,
        "kicd_core_competency": competency["en"],
        "cba_mastery_level": mastery,
        "engagement_score": engagement,
        "identified_gap": gap,
        "observed_strength": strength,
    }
    if index % 5:
        llm_rows.append({
            "prompt": note,
            "completion": json.dumps(record, ensure_ascii=False),
            "resource_level": resource,
            "has_swahili": int(index % 3 == 0),
        })
    else:
        llm_rows.append({
            "prompt": (
                f"Learner CBA Record: {json.dumps(record, ensure_ascii=False)}\n"
                f"Teacher Question: What practical action should support {student_name} "
                f"in {grade} {subject}?"
            ),
            "completion": (
                f"Use {intervention} for {student_name}; review progress after two lessons."
            ),
            "resource_level": resource,
            "has_swahili": 0,
        })

    ml_rows.append({
        "national_learner_id": learner_id,
        "grade_num": int(grade.split()[1]),
        "school_tier": school_tier,
        "resource_level": resource,
        "learning_area": subject,
        "kicd_core_competency": competency["en"],
        "prev_year_2_mastery": prev_two,
        "prev_year_1_mastery": prev_one,
        "cba_mastery_level": mastery,
        "mastery_delta": mastery_delta,
        "engagement_score": engagement,
        "attendance_rate": attendance,
        "observation_count": observation_count,
        "resource_normalized_score": normalized,
        "at_risk_flag": at_risk,
        "senior_pathway_fit": pathway,
        "recommended_intervention": intervention,
    })

ARCHETYPES = [
    ("STEM Analytical Cohort", [2.8, 3.8, 2.7, 2.9, 3.7, 3.5, 3.2], 0.93),
    ("Social and Civic Leaders", [3.8, 2.8, 2.9, 3.8, 2.7, 3.2, 3.6], 0.91),
    ("Creative and Applied Makers", [3.3, 2.7, 3.9, 3.0, 2.8, 3.0, 3.5], 0.90),
    ("Intensive Multi-Area Support", [1.6, 1.5, 1.8, 1.9, 1.5, 1.6, 1.5], 0.76),
]
profile_rows = []
for index in range(1, TOTAL_PROFILES + 1):
    archetype, means, attendance_mean = ARCHETYPES[(index - 1) % len(ARCHETYPES)]
    resource = random.choice(list(RESOURCES))
    scores = [round(float(np.clip(np.random.normal(mean, 0.30), 1.0, 4.0)), 2) for mean in means]
    attendance = round(float(np.clip(np.random.normal(attendance_mean, 0.05), 0.55, 1.0)), 2)
    stem = (scores[1] + scores[4]) / 2
    social = (scores[0] + scores[3]) / 2
    arts = (scores[2] + scores[6]) / 2
    pathway = ["STEM", "Social Sciences", "Arts and Sports Science"][int(np.argmax([stem, social, arts]))]
    profile_rows.append({
        "national_learner_id": f"KE-P{index:04d}",
        "grade_num": random.randint(7, 12),
        "resource_level": resource,
        "score_communication": scores[0],
        "score_critical_thinking": scores[1],
        "score_creativity": scores[2],
        "score_citizenship": scores[3],
        "score_digital_literacy": scores[4],
        "score_learning_to_learn": scores[5],
        "score_self_efficacy": scores[6],
        "attendance_rate": attendance,
        "resource_normalized_index": round(
            min(4.0, float(np.mean(scores)) * RESOURCE_MULTIPLIER[resource]), 3
        ),
        "true_archetype": archetype,
        "senior_pathway_fit": pathway,
    })


def write_csv(path: str, rows: list[dict]) -> None:
    with open(path, "w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(
            output,
            fieldnames=list(rows[0]),
            lineterminator="\n",
        )
        writer.writeheader()
        writer.writerows(rows)


write_csv("tathmini_llm_dataset_3000.csv", llm_rows)
write_csv("tathmini_ml_training_3000.csv", ml_rows)
write_csv("tathmini_learner_profiles_1000.csv", profile_rows)
print("Generated synthetic development fixtures (not field-validation data):")
print(f"- tathmini_llm_dataset_3000.csv: {len(llm_rows)} rows")
print(f"- tathmini_ml_training_3000.csv: {len(ml_rows)} rows")
print(f"- tathmini_learner_profiles_1000.csv: {len(profile_rows)} rows")
