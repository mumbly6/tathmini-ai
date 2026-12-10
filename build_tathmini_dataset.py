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
        "evidence": [
            "did not take a group role and could not explain a finding after support",
            "shared one idea only after prompting and often missed teammates' points",
            "listened to teammates, took a fair role, and explained the group finding",
            "coordinated the group discussion, resolved a disagreement, and coached peers",
        ],
        "evidence_sw": [
            "hakuchukua jukumu la kikundi wala kueleza matokeo hata baada ya kusaidiwa",
            "alitoa wazo moja baada ya kuombwa na hakufuata mawazo ya wenzake",
            "alisikiliza wenzake, akatekeleza jukumu lake, na kueleza matokeo ya kikundi",
            "aliongoza majadiliano, akatatua kutokubaliana, na kuwasaidia wenzake",
        ],
    },
    {
        "en": "Critical Thinking and Problem Solving",
        "sw": "Fikra Tunduizi",
        "subjects": ["Mathematics", "Integrated Science", "Pre-Technical Studies", "Agriculture"],
        "pathway": "STEM",
        "gap": "struggled to solve multi-step equations and check the reasoning",
        "strength": "tested alternative solutions and explained each logical step",
        "evidence": [
            "could not identify the information needed to begin solving the problem",
            "tried one calculation with prompts but could not explain why it worked",
            "compared the evidence, solved the problem, and checked the result independently",
            "tested an alternative solution, justified it with evidence, and extended the problem",
        ],
        "evidence_sw": [
            "hakuweza kutambua taarifa za kuanzia kutatua tatizo",
            "alijaribu hesabu moja kwa maelekezo lakini hakuweza kueleza sababu yake",
            "alilinganisha ushahidi, akatatua tatizo, na kukagua jibu bila msaada",
            "alijaribu njia nyingine, akaitetea kwa ushahidi, na kuongeza changamoto",
        ],
    },
    {
        "en": "Imagination and Creativity",
        "sw": "Ubunifu",
        "subjects": ["Creative Arts and Sports", "Pre-Technical Studies", "English"],
        "pathway": "Arts and Sports Science",
        "gap": "found it difficult to develop an original design from the materials",
        "strength": "designed an original model from locally available materials",
        "evidence": [
            "could not suggest an idea or adapt the example even with guidance",
            "changed one part of the example after prompts but did not develop the design",
            "created an original design and completed the task independently",
            "developed an original design beyond the task and showed peers how to adapt it",
        ],
        "evidence_sw": [
            "hakuweza kutoa wazo au kubadilisha mfano hata baada ya kusaidiwa",
            "alibadilisha sehemu moja ya mfano baada ya maelekezo lakini hakukamilisha ubunifu",
            "alibuni wazo jipya na kukamilisha kazi bila msaada",
            "alibuni zaidi ya mahitaji ya kazi na kuwaonyesha wenzake jinsi ya kuboresha",
        ],
    },
    {
        "en": "Citizenship",
        "sw": "Uraia",
        "subjects": ["Social Studies", "Religious Education", "Agriculture"],
        "pathway": "Social Sciences",
        "gap": "struggled to connect community rules with civic responsibility",
        "strength": "proposed fair community rules and helped with the school cleanup",
        "evidence": [
            "could not identify a fair way to share the class materials after guidance",
            "named one community responsibility after prompting but could not apply it",
            "explained a fair community rule and followed it during the activity",
            "organized a fair group decision and helped peers consider community impact",
        ],
        "evidence_sw": [
            "hakuweza kutaja njia ya haki ya kugawana vifaa hata baada ya kusaidiwa",
            "alitaja wajibu mmoja wa jamii baada ya kuombwa lakini hakuweza kuutumia",
            "alieleza kanuni ya haki ya jamii na kuifuata wakati wa shughuli",
            "aliongoza uamuzi wa haki na kuwasaidia wenzake kufikiria athari kwa jamii",
        ],
    },
    {
        "en": "Digital Literacy",
        "sw": "Ujuzi wa Kidijitali",
        "subjects": ["Pre-Technical Studies", "Integrated Science", "Mathematics"],
        "pathway": "STEM",
        "gap": "needed support saving files and using spreadsheet formulas",
        "strength": "used spreadsheet tools accurately and organized digital files",
        "evidence": [
            "could not open the learning tool or save the task even with step-by-step help",
            "entered some information with prompts but could not save or retrieve the file",
            "used the digital tool to complete the task and saved the file independently",
            "used the tool's advanced feature and showed peers how to save their work safely",
        ],
        "evidence_sw": [
            "hakuweza kufungua kifaa cha kujifunzia au kuhifadhi kazi hata kwa maelekezo",
            "aliingiza taarifa kwa maelekezo lakini hakuweza kuhifadhi au kupata faili",
            "alitumia kifaa kukamilisha kazi na kuhifadhi faili bila msaada",
            "alitumia kipengele cha ziada na kuwaonyesha wenzake jinsi ya kuhifadhi kazi salama",
        ],
    },
    {
        "en": "Learning to Learn",
        "sw": "Kujifunza Jinsi ya Kujifunza",
        "subjects": ["English", "Mathematics", "Integrated Science", "Kiswahili"],
        "pathway": "STEM",
        "gap": "did not review feedback or plan independent revision",
        "strength": "reviewed correction notes and kept a structured revision log",
        "evidence": [
            "did not use the correction notes to begin revising even after teacher guidance",
            "reviewed one correction with prompts but did not plan how to practise it",
            "used feedback to correct the work and planned independent practice",
            "tracked progress across tasks, adjusted a study plan, and shared the strategy",
        ],
        "evidence_sw": [
            "hakutumia maelezo ya marekebisho kuanza kujifunza hata baada ya kusaidiwa",
            "alikagua marekebisho moja kwa maelekezo lakini hakupanga mazoezi",
            "alitumia maoni kurekebisha kazi na kupanga mazoezi binafsi",
            "alifuatilia maendeleo, akabadilisha mpango wa kujifunza, na kushiriki mbinu",
        ],
    },
    {
        "en": "Self-Efficacy",
        "sw": "Kujiamini",
        "subjects": ["Kiswahili", "English", "Creative Arts and Sports", "Mathematics"],
        "pathway": "Arts and Sports Science",
        "gap": "lost confidence after an early mistake and stopped attempting the task",
        "strength": "persisted after setbacks and presented confidently despite nerves",
        "evidence": [
            "stopped attempting after the first mistake despite step-by-step encouragement",
            "resumed the task after reassurance but needed frequent encouragement to continue",
            "continued after a mistake and completed the task independently",
            "persisted through several setbacks, completed an extension, and encouraged peers",
        ],
        "evidence_sw": [
            "aliacha kujaribu baada ya kosa la kwanza licha ya kutiwa moyo hatua kwa hatua",
            "alianza tena baada ya kutiwa moyo lakini alihitaji kuhamasishwa mara nyingi",
            "aliendelea baada ya kosa na kukamilisha kazi bila msaada",
            "aliendelea baada ya changamoto kadhaa, akakamilisha kazi ya ziada, na kuwatia moyo wenzake",
        ],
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
    strength = competency["strength"] if mastery >= 3 else "Developing the assessed competency with support"

    # Each note describes one competency and one mastery-consistent performance.
    # Do not append contradictory strengths to a learner who did not demonstrate them.
    evidence_index = mastery - 1
    swahili = index % 3 == 0
    evidence = competency["evidence_sw"][evidence_index] if swahili else competency["evidence"][evidence_index]
    note = (
        f"In {grade} {subject} at a {resource.lower()}-resource {school_tier} school "
        f"({RESOURCES[resource]}), {student_name} ({learner_id}) was observed during "
        f"the assessed activity: {evidence}."
    )
    mastery_cue = {
        1: "The learner could not complete the core objective even after step-by-step support.",
        2: "The learner made partial progress and needed frequent prompts to continue.",
        3: "The learner completed the standard objective independently.",
        4: "The learner completed an extension task and supported peers.",
    }[mastery]
    note += f" {mastery_cue}"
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
