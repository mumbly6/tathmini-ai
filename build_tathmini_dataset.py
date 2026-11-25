import csv
import json
import random

random.seed(42)
TOTAL_ROWS = 3000

FIRST_NAMES = [
    "Amina", "Brian", "Faith", "Kevin", "Wanjiku", "Mutua", "Naliaka", "Abdi",
    "Cherono", "Baraka", "Otieno", "Chebet", "Kamau", "Makena", "Kiprop",
    "Zawadi", "Omondi", "Njeri", "Hassan", "Moraa", "Mwangi", "Nekesa",
    "Juma", "Atieno", "Kiptoo", "Sainapei", "Mwende", "Ochieng", "Halima", "Barasa"
]

LAST_NAMES = [
    "Hassan", "Kamau", "Chebet", "Otieno", "Mwangi", "Musyoka", "Wekesa",
    "Mohamed", "Kiprop", "Mwalimu", "Odhiambo", "Njoroge", "Mutiso", "Koech",
    "Wafula", "Abubakar", "Githae", "Nyambura", "Simiyu", "Bett"
]

GRADES_CONFIG = [
    ("Grade 1", "Primary", "Foundational", ["PP1", "PP2", "G1"]),
    ("Grade 2", "Primary", "Foundational", ["PP2", "G1", "G2"]),
    ("Grade 3", "Primary", "Foundational", ["G1", "G2", "G3"]),
    ("Grade 4", "Primary", "Foundational", ["G2", "G3", "G4"]),
    ("Grade 5", "Primary", "Foundational", ["G3", "G4", "G5"]),
    ("Grade 6", "Primary", "Foundational", ["G4", "G5", "G6"]),
    ("Grade 7", "Junior Secondary", "PATHWAY", ["G5", "G6", "G7"]),
    ("Grade 8", "Junior Secondary", "PATHWAY", ["G6", "G7", "G8"]),
    ("Grade 9", "Junior Secondary", "PATHWAY", ["G7", "G8", "G9"]),
    ("Grade 10", "Senior Secondary", "PATHWAY", ["G8", "G9", "G10"]),
    ("Grade 11", "Senior Secondary", "PATHWAY", ["G9", "G10", "G11"]),
    ("Grade 12", "Senior Secondary", "PATHWAY", ["G10", "G11", "G12"]),
]

COMPETENCY_BANK = [
    {
        "en": "Communication and Collaboration",
        "sw": "Mawasiliano na Ushirikiano",
        "subjects": ["Integrated Science", "English", "Kiswahili", "Social Studies"],
        "pathway_bias": "Social Sciences",
        "gaps": [
            "hesitated to share group findings aloud during class feedback",
            "struggled to listen actively and interrupted teammates during debate",
            "had trouble summarizing peer observations into clear written points",
        ],
        "strengths": [
            "organized group roles fairly and helped quieter peers participate",
            "explained instructions clearly in both English and Kiswahili",
            "mediated disagreements calmly during the group activity",
        ],
        "interventions": ["Peer Pairing", "Practical Group Task"],
    },
    {
        "en": "Critical Thinking and Problem Solving",
        "sw": "Fikra Tunduizi",
        "subjects": ["Mathematics", "Integrated Science", "Pre-Technical Studies", "Agriculture"],
        "pathway_bias": "STEM",
        "gaps": [
            "could not translate word problems into multi-step linear equations",
            "struggled to identify variables when testing soil drainage samples",
            "guessed formulas without checking units or intermediate steps",
        ],
        "strengths": [
            "tested alternative solutions systematically using local bottle caps",
            "spotted measurement errors quickly during the practical experiment",
            "broke complex tasks into logical steps before answering",
        ],
        "interventions": ["Visual Aids", "1-on-1 Remediation"],
    },
    {
        "en": "Imagination and Creativity",
        "sw": "Ubunifu",
        "subjects": ["Creative Arts and Sports", "Pre-Technical Studies", "English"],
        "pathway_bias": "Arts and Sports Science",
        "gaps": [
            "copied sample patterns directly without adapting local sisal materials",
            "struggled to brainstorm original storylines for the drama skit",
            "relied on rigid templates instead of experimenting with form",
        ],
        "strengths": [
            "improvised functional models using recycled cartons and wire",
            "composed an original rhythmic poem linking local culture to the lesson",
            "designed a clever low-cost prototype with strong visual balance",
        ],
        "interventions": ["Practical Group Task", "Peer Pairing"],
    },
    {
        "en": "Citizenship",
        "sw": "Uraia",
        "subjects": ["Social Studies", "Religious Education", "Agriculture"],
        "pathway_bias": "Social Sciences",
        "gaps": [
            "confused county vs national government service responsibilities",
            "needed prompting to connect water conservation to community health",
            "struggled to explain constitutional rights during civic discussion",
        ],
        "strengths": [
            "led the school compound clean-up and waste sorting initiative",
            "showed strong empathy and respect for diverse cultural viewpoints",
            "proposed practical community rules for sharing limited textbooks",
        ],
        "interventions": ["Practical Group Task", "Parental SMS Follow-up"],
    },
    {
        "en": "Digital Literacy",
        "sw": "Ujuzi wa Kidijitali",
        "subjects": ["Pre-Technical Studies", "Integrated Science", "Mathematics"],
        "pathway_bias": "STEM",
        "gaps": [
            "struggled to enter formulas and format columns on the shared tablet",
            "had difficulty verifying credible sources during offline research",
            "needed step-by-step help saving and retrieving files safely",
        ],
        "strengths": [
            "navigated educational simulations efficiently and guided seatmates",
            "practiced strong password hygiene and safe device handling",
            "organized digital notes cleanly despite limited screen time",
        ],
        "interventions": ["1-on-1 Remediation", "Peer Pairing"],
    },
    {
        "en": "Learning to Learn",
        "sw": "Kujifunza Jinsi ya Kujifunza",
        "subjects": ["English", "Mathematics", "Integrated Science", "Kiswahili"],
        "pathway_bias": "STEM",
        "gaps": [
            "did not review teacher feedback notes from previous assessments",
            "struggled to plan revision time without constant reminders",
            "avoided asking clarifying questions when stuck on new vocabulary",
        ],
        "strengths": [
            "kept a structured correction log and self-checked weak topics",
            "asked targeted follow-up questions during peer study circles",
            "applied feedback from last week's rubric to improve today's work",
        ],
        "interventions": ["1-on-1 Remediation", "Parental SMS Follow-up"],
    },
    {
        "en": "Self-Efficacy",
        "sw": "Kujiamini",
        "subjects": ["Kiswahili", "English", "Creative Arts and Sports", "Mathematics"],
        "pathway_bias": "Arts and Sports Science",
        "gaps": [
            "gave up midway through the oral presentation due to stage anxiety",
            "doubted correct answers and erased valid work before submission",
            "withdrew when given unfamiliar problem formats",
        ],
        "strengths": [
            "persisted through three failed attempts until the circuit lit up",
            "volunteered to present group findings confidently before 60 peers",
            "maintained calm focus under timed practical conditions",
        ],
        "interventions": ["Parental SMS Follow-up", "Peer Pairing"],
    },
]

RESOURCE_CONTEXT = {
    "Low": [
        "large 75-learner class with shared textbooks and no lab equipment",
        "rural school setting using improvised local materials and chalkboard notes",
        "under-resourced classroom with intermittent electricity",
    ],
    "Medium": [
        "peri-urban classroom with shared science kits and one projector",
        "standard 50-learner class with basic library and shared tablets",
        "moderately equipped school with printed worksheets",
    ],
    "High": [
        "well-equipped urban lab with individual digital devices",
        "modern classroom with full science apparatus and fast internet",
        "high-resource school with dedicated studio and lab facilities",
    ],
}

RESOURCE_MULTIPLIER = {"Low": 1.15, "Medium": 1.00, "High": 0.90}

llm_rows = []
ml_rows = []

for i in range(1, TOTAL_ROWS + 1):
    learner_id = f"KE-{i:04d}"
    student_name = f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"
    grade, tier, pathway_mode, trend_grades = random.choice(GRADES_CONFIG)
    resource = random.choice(["Low", "Medium", "High"])
    comp = random.choice(COMPETENCY_BANK)
    subject = random.choice(comp["subjects"])

    mastery = random.choices([1, 2, 3, 4], weights=[20, 25, 35, 20])[0]
    at_risk = mastery <= 2

    prev_2 = max(1, min(4, mastery + random.choice([-1, 0, 1])))
    prev_1 = max(1, min(4, mastery + random.choice([-1, 0, 1])))
    trend_str = f"{trend_grades[0]}:{prev_2}->{trend_grades[1]}:{prev_1}->{trend_grades[2]}:{mastery}"

    engagement = random.choice([1, 2, 2, 3]) if at_risk else random.choice([3, 4, 4])
    attendance_rate = round(
        random.uniform(0.62, 0.84) if at_risk else random.uniform(0.85, 0.99), 2
    )
    observation_count = random.randint(4, 18)

    raw_composite = (mastery * 0.65) + (engagement * 0.35)
    resource_normalized_score = round(
        min(4.0, raw_composite * RESOURCE_MULTIPLIER[resource]), 3
    )

    if pathway_mode == "Foundational":
        pathway = "Foundational"
    elif random.random() < 0.78:
        pathway = comp["pathway_bias"]
    else:
        pathway = random.choice(["STEM", "Social Sciences", "Arts and Sports Science"])

    gap = random.choice(comp["gaps"]) if at_risk else "None"
    strength = random.choice(comp["strengths"])
    intervention = random.choice(comp["interventions"]) if at_risk else "Enrichment & Peer Leadership"
    res_desc = random.choice(RESOURCE_CONTEXT[resource])

    record = {
        "national_learner_id": learner_id,
        "student_name": student_name,
        "grade": grade,
        "school_tier": tier,
        "resource_level": resource,
        "learning_area": subject,
        "kicd_core_competency": comp["en"],
        "cba_mastery_level": mastery,
        "engagement_score": engagement,
        "longitudinal_trend": trend_str,
        "at_risk_flag": at_risk,
        "senior_pathway_fit": pathway,
        "identified_gap": gap,
        "observed_strength": strength,
        "recommended_intervention": intervention,
        "bilingual_pedagogical_tags": [comp["en"], comp["sw"]],
    }

    if i % 5 != 0:
        level_templates = {
            1: (
                f"In {grade} {subject} ({res_desc}), {student_name} ({learner_id}) was completely unable to "
                f"attempt the task even with step-by-step teacher guidance and {gap}. Lakini during "
                f"kazi ya kikundi, the learner {strength}. Competency focus: {comp['en']}."
            ),
            2: (
                f"Today's {grade} {subject} lesson in our {resource}-resource {tier} school: {student_name} "
                f"({learner_id}) made partial progress with heavy teacher prompting, though they still "
                f"{gap}. On the positive side, they {strength}. Assessed under {comp['en']}."
            ),
            3: (
                f"During {grade} {subject} ({res_desc}), {student_name} ({learner_id}) met all lesson "
                f"objectives independently under {comp['en']} and {strength} vizuri."
            ),
            4: (
                f"Outstanding work in {grade} {subject} at our {resource}-resource {tier} school: "
                f"{student_name} ({learner_id}) went far beyond expectations in {comp['en']}, mastered "
                f"extension tasks effortlessly, and {strength} while mentoring peers."
            ),
        }
        prompt = level_templates[mastery]
        completion = json.dumps(record, ensure_ascii=False)
    elif i % 10 == 0:
        prompt = (
            f"Rekodi ya Mwanafunzi: {json.dumps(record, ensure_ascii=False)}\n"
            f"Swali la Mwalimu: {student_name} yuko {grade} katika shule ya rasilimali ya kiwango cha '{resource}' na mwenendo wake ni {trend_str} katika {comp['sw']}. Nifanye nini darasani kesho kumsaidia?"
        )
        completion = (
            f"Kulingana na rekodi ya {student_name} ({trend_str}) katika {comp['sw']} kwenye mazingira ya rasilimali ya '{resource}', tumia mbinu ya {intervention}. "
            f"1. Tumia uwezo wake wa asili ({strength}) kama daraja la kujenga ujuzi anaokosa bila kuhitaji vifaa vya gharama kubwa. "
            f"2. Pima tena kiwango chake cha umahiri (1–4) baada ya vipindi viwili na utume ujumbe mfupi (SMS) kwa mzazi kufuatilia mazoezi ya nyumbani."
        )
    else:
        prompt = (
            f"Learner CBA Record: {json.dumps(record, ensure_ascii=False)}\n"
            f"Teacher Question: {student_name} is in {grade} ({resource}-resource {tier} school) with trajectory {trend_str} in {comp['en']}. What practical action should I take tomorrow?"
        )
        completion = (
            f"Given {student_name}'s {trend_str} trajectory in {comp['en']} ({comp['sw']}) within a {resource}-resource {tier} classroom, prioritize {intervention}. "
            f"1. Anchor tomorrow's task around their proven strength ({strength}) using low-cost, locally available classroom resources. "
            f"2. Re-score mastery on KICD's 1–4 scale after two lessons and trigger a plain-text parent SMS update if mastery stays below Level 3."
        )

    llm_rows.append({"prompt": prompt, "completion": completion})
    ml_rows.append({
        "national_learner_id": learner_id,
        "grade_num": int(grade.split()[1]),
        "school_tier": tier,
        "resource_level": resource,
        "learning_area": subject,
        "kicd_core_competency": comp["en"],
        "prev_year_2_mastery": prev_2,
        "prev_year_1_mastery": prev_1,
        "cba_mastery_level": mastery,
        "mastery_delta": mastery - prev_1,
        "engagement_score": engagement,
        "attendance_rate": attendance_rate,
        "observation_count": observation_count,
        "resource_normalized_score": resource_normalized_score,
        "at_risk_flag": int(at_risk),
        "senior_pathway_fit": pathway,
        "recommended_intervention": intervention,
    })

with open("tathmini_llm_dataset_3000.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["prompt", "completion"])
    writer.writeheader()
    writer.writerows(llm_rows)

with open("tathmini_ml_training_3000.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=list(ml_rows[0].keys()))
    writer.writeheader()
    writer.writerows(ml_rows)

print("Done! Generated:")
print(f"1. tathmini_llm_dataset_3000.csv ({len(llm_rows)} rows)")
print(f"2. tathmini_ml_training_3000.csv ({len(ml_rows)} rows)")
