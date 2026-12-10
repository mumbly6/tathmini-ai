"""Stratified local-Ollama extraction audit over synthetic development data.

Passing this audit is a software smoke test only, not evidence of field accuracy.
"""

import json
import csv
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import cohen_kappa_score, f1_score, mean_absolute_error

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from contracts.tathmini_contract import (  # noqa: E402
    EXTRACTION_JSON_SCHEMA,
    KICD_COMPETENCIES,
    validate_and_sanitize_extraction,
)

OLLAMA_URL = "http://localhost:11434/api/chat"
DATASET_PATH = ROOT / "tathmini_llm_dataset_3000.csv"
SAMPLES_PER_COMPETENCY_MASTERY = 5
RESULTS_PATH = ROOT / "tests" / "extraction" / "benchmark_results.csv"

SYSTEM_PROMPT = """
You extract a learner assessment from one teacher observation. Return only the
requested JSON object; do not infer facts that are not stated.

Mastery level is evidence about the assessed learning objective:
1 (Below Expectations): could not begin or continue the core task even with
step-by-step guidance.
2 (Approaching Expectations): partial progress, frequent prompting, or an
unfinished objective.
3 (Meeting Expectations): lesson objectives completed independently and
correctly.
4 (Exceeding Expectations): standard objectives plus independent extension
work and peer mentoring. Do not assign 4 for confidence or participation alone.

Rubric calibration examples:
- "could not start the core task despite step-by-step help" => 1.
- "made partial progress but needed frequent prompts" => 2.
- "completed objectives independently and checked the work" => 3.
- "completed extension challenges and mentored classmates" => 4.

Choose exactly one primary competency based on the demonstrated behavior:
- Communication and Collaboration: listening, explaining, sharing, teamwork.
- Critical Thinking and Problem Solving: reasoning, calculations, evidence.
- Imagination and Creativity: original design, expression, novel solutions.
- Citizenship: civic responsibility, ethics, community or environmental care.
- Digital Literacy: competent use of digital devices, software, or tools.
- Learning to Learn: reflection, study planning, using feedback independently.
- Self-Efficacy: confidence, persistence, resilience after setbacks.
Self-efficacy is confidence/resilience; learning to learn is study/reflection
behavior. Do not confuse these. Ignore unrelated behaviors when choosing the
primary competency. Each observation is written to focus on one assessed
competency. Do not select a different competency because of the subject name,
resource level, or general behavior that is not described as the assessed task.

Engagement is separate from mastery: 1=withdrawn, 2=participates with prompting,
3=active participation, 4=initiative/leadership. Output integer scores 1-4.
"""


def build_sample(frame: pd.DataFrame) -> pd.DataFrame:
    examples = frame[frame["completion"].str.strip().str.startswith("{")].copy()
    examples["truth"] = examples["completion"].map(json.loads)
    examples["competency"] = examples["truth"].map(
        lambda value: value["kicd_core_competency"]
    )
    examples["mastery"] = examples["truth"].map(
        lambda value: int(value["cba_mastery_level"])
    )
    groups = []
    for (competency, mastery), group in examples.groupby(["competency", "mastery"]):
        # Keep the 140-example run balanced across resource and language
        # subgroups as well as competency x mastery.
        pair_quotas = [
            ("Low", 0), ("Low", 1),
            ("Medium", 0), ("Medium", 1),
            ("High", 0),
        ]
        if len(pair_quotas) != SAMPLES_PER_COMPETENCY_MASTERY:
            raise RuntimeError("benchmark subgroup quotas do not match sample size")
        selected = []
        for resource, has_swahili in pair_quotas:
            candidates = group[
                (group["resource_level"] == resource)
                & (group["has_swahili"] == has_swahili)
            ]
            if candidates.empty:
                raise ValueError(
                    "Missing benchmark stratum: "
                    f"{competency}, mastery={mastery}, "
                    f"resource={resource}, has_swahili={has_swahili}"
                )
            selected.append(candidates.sample(n=1, random_state=42 + len(selected)))
        groups.extend(selected)
    return pd.concat(groups).sample(frac=1, random_state=42).reset_index(drop=True)


def percent(numerator: int, denominator: int) -> float:
    return numerator / denominator * 100 if denominator else 0.0


def main() -> int:
    frame = pd.read_csv(DATASET_PATH)
    sample = build_sample(frame)
    total = len(sample)
    syntax_valid = 0
    schema_valid = 0
    comp_truth: list[str] = []
    comp_pred: list[str] = []
    mastery_truth: list[int] = []
    mastery_pred: list[int] = []
    subgroups: list[dict] = []
    latencies_ms: list[float] = []
    failures: list[str] = []
    result_rows: list[dict] = []

    print(
        f"Auditing {total} synthetic rows across competency x mastery strata "
        f"with Ollama JSON Schema enforcement.\n"
    )
    for index, row in sample.iterrows():
        truth = row["truth"]
        result = {
            "national_learner_id": truth["national_learner_id"],
            "resource_level": row["resource_level"],
            "has_swahili": int(row["has_swahili"]),
            "expected_competency": truth["kicd_core_competency"],
            "predicted_competency": "",
            "competency_correct": "",
            "expected_mastery": int(truth["cba_mastery_level"]),
            "predicted_mastery": "",
            "mastery_correct": "",
            "json_valid": False,
            "schema_valid": False,
            "latency_ms": "",
            "error": "",
        }
        request_data = {
            "model": "llama3.2:1b",
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": row["prompt"]},
            ],
            "format": EXTRACTION_JSON_SCHEMA,
            "stream": False,
            "options": {"temperature": 0.0, "seed": 42},
        }
        request = urllib.request.Request(
            OLLAMA_URL,
            data=json.dumps(request_data).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        try:
            request_started = time.perf_counter()
            with urllib.request.urlopen(request, timeout=120) as response:
                body = json.loads(response.read().decode("utf-8"))
            latency = (time.perf_counter() - request_started) * 1000
            result["latency_ms"] = round(latency, 2)
            latencies_ms.append(latency)
            raw_output = body["message"]["content"]
            prediction = json.loads(raw_output)
            result["json_valid"] = True
            syntax_valid += 1
            valid, prediction, reason = validate_and_sanitize_extraction(prediction)
            if not valid:
                failures.append(f"{truth['national_learner_id']} schema error: {reason}")
                result["error"] = reason
                continue
            schema_valid += 1
            result["schema_valid"] = True
            result["predicted_competency"] = prediction["kicd_core_competency"]
            result["competency_correct"] = (
                prediction["kicd_core_competency"] == truth["kicd_core_competency"]
            )
            result["predicted_mastery"] = int(prediction["cba_mastery_level"])
            result["mastery_correct"] = (
                int(prediction["cba_mastery_level"])
                == int(truth["cba_mastery_level"])
            )
            comp_truth.append(truth["kicd_core_competency"])
            comp_pred.append(prediction["kicd_core_competency"])
            mastery_truth.append(int(truth["cba_mastery_level"]))
            mastery_pred.append(int(prediction["cba_mastery_level"]))
            subgroups.append({
                "resource": row["resource_level"],
                "swahili": int(row["has_swahili"]),
                "comp_correct": int(
                    truth["kicd_core_competency"]
                    == prediction["kicd_core_competency"]
                ),
                "mastery_correct": int(
                    int(truth["cba_mastery_level"])
                    == int(prediction["cba_mastery_level"])
                ),
            })
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, KeyError) as exc:
            failures.append(f"sample {index} request/response error: {exc}")
            result["error"] = str(exc)
        finally:
            result_rows.append(result)
            if (index + 1) % 10 == 0:
                print(f"Processed {index + 1}/{total} observations")

    comp_accuracy = float(np.mean(np.array(comp_truth) == np.array(comp_pred))) if comp_truth else 0.0
    comp_macro_f1 = (
        f1_score(
            comp_truth,
            comp_pred,
            labels=KICD_COMPETENCIES,
            average="macro",
            zero_division=0,
        )
        if comp_truth else 0.0
    )
    mastery_exact = float(np.mean(np.array(mastery_truth) == np.array(mastery_pred))) if mastery_truth else 0.0
    mastery_within_one = (
        float(np.mean(np.abs(np.array(mastery_truth) - np.array(mastery_pred)) <= 1))
        if mastery_truth else 0.0
    )
    mastery_qwk = (
        cohen_kappa_score(mastery_truth, mastery_pred, weights="quadratic")
        if len(set(mastery_truth)) > 1 and len(set(mastery_pred)) > 1 else 0.0
    )
    mastery_mae = (
        mean_absolute_error(mastery_truth, mastery_pred) if mastery_truth else float("inf")
    )
    audit = pd.DataFrame(subgroups)

    def subgroup_accuracy(mask: pd.Series, column: str) -> float:
        selected = audit.loc[mask, column]
        return float(selected.mean() * 100) if len(selected) else 0.0

    low_comp = subgroup_accuracy(audit["resource"] == "Low", "comp_correct") if len(audit) else 0.0
    high_comp = subgroup_accuracy(audit["resource"] == "High", "comp_correct") if len(audit) else 0.0
    low_mastery = subgroup_accuracy(audit["resource"] == "Low", "mastery_correct") if len(audit) else 0.0
    high_mastery = subgroup_accuracy(audit["resource"] == "High", "mastery_correct") if len(audit) else 0.0
    swahili_comp = subgroup_accuracy(audit["swahili"] == 1, "comp_correct") if len(audit) else 0.0
    english_comp = subgroup_accuracy(audit["swahili"] == 0, "comp_correct") if len(audit) else 0.0
    swahili_mastery = subgroup_accuracy(audit["swahili"] == 1, "mastery_correct") if len(audit) else 0.0
    english_mastery = subgroup_accuracy(audit["swahili"] == 0, "mastery_correct") if len(audit) else 0.0
    resource_counts = (
        audit["resource"].value_counts().to_dict() if len(audit) else {}
    )
    language_counts = (
        audit["swahili"].value_counts().to_dict() if len(audit) else {}
    )
    resource_groups_present = all(
        resource_counts.get(resource, 0) > 0
        for resource in ("Low", "Medium", "High")
    )
    language_groups_present = (
        language_counts.get(0, 0) > 0 and language_counts.get(1, 0) > 0
    )
    resource_gap = (
        max(abs(low_comp - high_comp), abs(low_mastery - high_mastery))
        if resource_groups_present else float("inf")
    )
    language_gap = (
        max(abs(swahili_comp - english_comp), abs(swahili_mastery - english_mastery))
        if language_groups_present else float("inf")
    )
    latency_p99 = float(np.percentile(latencies_ms, 99)) if latencies_ms else float("inf")

    confusion = pd.crosstab(
        pd.Series(mastery_truth, name="actual"),
        pd.Series(mastery_pred, name="predicted"),
        rownames=["actual"],
        colnames=["predicted"],
        dropna=False,
    ).reindex(index=[1, 2, 3, 4], columns=[1, 2, 3, 4], fill_value=0)

    gates = [
        ("JSON syntax", syntax_valid == total),
        ("strict schema", schema_valid == total),
        ("competency accuracy", comp_accuracy >= 0.95),
        ("competency macro-F1", comp_macro_f1 >= 0.94),
        ("mastery exact accuracy", mastery_exact >= 0.90),
        ("mastery within-one", mastery_within_one >= 0.99),
        ("mastery QWK", mastery_qwk >= 0.92),
        ("mastery MAE", mastery_mae <= 0.12),
        ("resource competency gap", resource_gap <= 5.0),
        ("resource/language subgroup sample size", len(audit) == total),
        (
            "minimum subgroup support",
            resource_groups_present
            and language_groups_present
            and min(resource_counts.values()) >= 20
            and min(language_counts.values()) >= 20,
        ),
        ("Swahili/English subgroup gap", language_gap <= 5.0),
        ("request p99 latency <= 60s", latency_p99 <= 60000),
    ]

    print("--- SYNTHETIC DEVELOPMENT AUDIT (NOT FIELD VALIDATION) ---")
    print(f"JSON syntax:              {syntax_valid}/{total} ({percent(syntax_valid,total):.1f}%)")
    print(f"Strict schema:            {schema_valid}/{total} ({percent(schema_valid,total):.1f}%)")
    print(f"Competency accuracy/F1:   {comp_accuracy*100:.1f}% / {comp_macro_f1:.3f}")
    print(
        f"Mastery exact/within-1:   {mastery_exact*100:.1f}% / "
        f"{mastery_within_one*100:.1f}%"
    )
    print(f"Mastery QWK/MAE:          {mastery_qwk:.3f} / {mastery_mae:.3f}")
    print(f"Mastery confusion matrix:\n{confusion.to_string()}")
    print(
        f"Subgroups competency: Low={low_comp:.1f}% High={high_comp:.1f}% "
        f"Swahili={swahili_comp:.1f}%"
    )
    print(
        f"Subgroups mastery:    Low={low_mastery:.1f}% High={high_mastery:.1f}% "
        f"Swahili={swahili_mastery:.1f}% max resource gap={resource_gap:.1f}%"
    )
    print(
        "Subgroup audited rows: "
        f"Low={resource_counts.get('Low', 0)}, "
        f"Medium={resource_counts.get('Medium', 0)}, "
        f"High={resource_counts.get('High', 0)}, "
        f"English={language_counts.get(0, 0)}, "
        f"Swahili={language_counts.get(1, 0)}"
    )
    print(
        f"Language gap: competency={abs(swahili_comp-english_comp):.1f}% "
        f"mastery={abs(swahili_mastery-english_mastery):.1f}% "
        f"maximum={language_gap:.1f}% (threshold 5.0%)"
    )
    print(f"Request latency p99: {latency_p99:.0f} ms")
    RESULTS_PATH.parent.mkdir(parents=True, exist_ok=True)
    with RESULTS_PATH.open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=list(result_rows[0]))
        writer.writeheader()
        writer.writerows(result_rows)
    print(f"Per-row predictions and errors: {RESULTS_PATH}")
    for name, passed in gates:
        print(f"[{'PASS' if passed else 'FAIL'}] {name}")
    if failures:
        print("\nFailures (first 10):")
        for failure in failures[:10]:
            print(f"- {failure}")
    return 0 if all(passed for _, passed in gates) else 1


if __name__ == "__main__":
    raise SystemExit(main())
