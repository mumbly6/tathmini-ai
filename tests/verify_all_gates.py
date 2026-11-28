"""Verify artifacts and parity for generated fixtures.

Passing indicates implementation consistency on synthetic fixtures only. It is
not a deployment or learner-assessment approval.
"""

import json
import sys
import time
from pathlib import Path

import joblib
import numpy as np
import onnxruntime as ort
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    brier_score_loss,
    f1_score,
    mean_absolute_error,
    roc_auc_score,
    silhouette_score,
)

ROOT = Path(__file__).resolve().parents[1]
MODELS = ROOT / "models"
observations = pd.read_csv(ROOT / "tathmini_ml_training_3000.csv")
profiles = pd.read_csv(ROOT / "tathmini_learner_profiles_1000.csv")
manifest = json.loads((MODELS / "feature_manifest.json").read_text(encoding="utf-8"))
percentile_lookup = json.loads(
    (MODELS / "cohort_percentile_lookup.json").read_text(encoding="utf-8")
)
failures = []


def check(name: str, condition: bool, detail: str) -> None:
    print(f"[{'PASS' if condition else 'FAIL'}] {name}: {detail}")
    if not condition:
        failures.append(name)


def session_for(model_name: str):
    info = manifest["models"][model_name]
    return ort.InferenceSession(
        str(ROOT / info["onnx_path"]),
        providers=["CPUExecutionProvider"],
    )


print("Tathmini AI artifact/parity audit")
print("NOTICE: generated fixtures only; this does not establish real-world accuracy.\n")

check(
    "fixture sizes",
    len(observations) == 3000 and len(profiles) == 1000,
    f"observations={len(observations)}, profiles={len(profiles)}",
)

low_risk = observations.loc[observations["at_risk_flag"] == 1, "attendance_rate"]
on_track = observations.loc[observations["at_risk_flag"] == 0, "attendance_rate"]
overlap = max(float(low_risk.min()), float(on_track.min())) <= min(
    float(low_risk.max()), float(on_track.max())
)
check(
    "attendance distributions overlap",
    overlap,
    f"at-risk range={low_risk.min():.2f}-{low_risk.max():.2f}, "
    f"on-track range={on_track.min():.2f}-{on_track.max():.2f}",
)

risk_manifest = manifest["models"]["xgb_early_warning"]
risk_features = risk_manifest["feature_names"]
check(
    "early-warning target excluded",
    "at_risk_flag" not in risk_features and "cba_mastery_level" not in risk_features,
    f"{len(risk_features)} declared input features; current outcome fields excluded",
)

low_resource_risky = observations[
    (observations["resource_level"] == "Low")
    & (observations["at_risk_flag"] == 1)
]
unscalable = low_resource_risky[
    low_resource_risky["recommended_intervention"] == "1-on-1 Remediation"
]
check(
    "low-resource intervention policy",
    unscalable.empty,
    f"{len(unscalable)} low-resource at-risk examples assigned 1-on-1 remediation",
)

cohort_data_valid = bool(percentile_lookup) and all(
    len(entry["percentiles"]) == 101 and entry["reference_sample_size"] >= 30
    for entry in percentile_lookup.values()
)
fallback_count = sum(
    entry["source"] == "grade_fallback" for entry in percentile_lookup.values()
)
check(
    "cohort percentile support",
    cohort_data_valid,
    f"{len(percentile_lookup)} grade/subject cohorts, {fallback_count} pooled to grade "
    "where the subject cohort has fewer than 30 examples",
)

profiles_bundle = joblib.load(MODELS / "kmeans_archetypes.joblib")
profile_matrix = profiles[profiles_bundle["features"]].astype(np.float32).to_numpy()
profile_scaled = profiles_bundle["pipeline"].named_steps["scaler"].transform(profile_matrix)
cluster_silhouette = silhouette_score(
    profile_scaled, profiles_bundle["pipeline"].predict(profile_matrix)
)
km_session = session_for("kmeans_archetypes")
km_input = km_session.get_inputs()[0].name
km_output = km_session.run(None, {km_input: profile_matrix})[0].reshape(-1)
python_clusters = profiles_bundle["pipeline"].predict(profile_matrix)
check(
    "K-Means ONNX parity",
    np.array_equal(python_clusters, km_output.astype(python_clusters.dtype)),
    f"{len(profile_matrix)} profiles; silhouette={cluster_silhouette:.3f}",
)
check(
    "K-Means synthetic archetype separation",
    cluster_silhouette >= 0.45,
    f"silhouette={cluster_silhouette:.3f} (threshold 0.450 on synthetic profiles)",
)

model_specs = [
    ("xgb_early_warning", observations),
    ("xgb_pathway_fit", profiles),
    ("xgb_intervention", observations),
]
for name, source in model_specs:
    bundle = joblib.load(MODELS / f"{name}.joblib")
    matrix = bundle["test_x"].astype(np.float32)
    truth = bundle["test_y"]
    model = bundle["model"]
    py_probabilities = model.predict_proba(matrix)
    py_predictions = py_probabilities.argmax(axis=1)
    session = session_for(name)
    input_name = session.get_inputs()[0].name
    onnx_outputs = session.run(None, {input_name: matrix})

    # ONNX classifiers generally return labels then probabilities. Select by
    # shape to avoid relying on output ordering across converter versions.
    label_output = next(
        (output for output in onnx_outputs if output.ndim == 1 or output.shape[-1] == 1),
        onnx_outputs[0],
    ).reshape(-1)
    probability_output = next(
        (
            output
            for output in onnx_outputs
            if output.ndim == 2 and output.shape[-1] == py_probabilities.shape[-1]
        ),
        None,
    )
    expected_labels = label_output.astype(np.int64)
    label_parity = np.array_equal(py_predictions, expected_labels)
    probability_parity = (
        probability_output is not None
        and probability_output.shape == py_probabilities.shape
        and float(np.max(np.abs(py_probabilities - probability_output))) < 1e-4
    )
    check(
        f"{name} ONNX parity",
        bool(label_parity and probability_parity),
        f"label parity={label_parity}, probability parity={probability_parity}",
    )
    accuracy = float(accuracy_score(truth, py_predictions))
    macro_f1 = float(f1_score(truth, py_predictions, average="macro"))
    print(f"  held-out synthetic metrics: accuracy={accuracy:.3f}, macro-F1={macro_f1:.3f}")

    if name == "xgb_early_warning":
        auc = float(roc_auc_score(truth, py_probabilities[:, 1]))
        brier = float(brier_score_loss(truth, py_probabilities[:, 1]))
        print(f"  synthetic-only calibration: ROC-AUC={auc:.3f}, Brier={brier:.3f}")
        check(
            f"{name} synthetic discrimination/calibration",
            auc >= 0.80 and brier <= 0.20,
            f"ROC-AUC={auc:.3f} (>=0.80), Brier={brier:.3f} (<=0.20)",
        )

    latency_samples_ms = []
    for row in matrix[: min(100, len(matrix))]:
        start = time.perf_counter()
        for _ in range(3):
            session.run(None, {input_name: row.reshape(1, -1)})
        latency_samples_ms.append((time.perf_counter() - start) * 1000 / 3)
    latency_p99 = float(np.percentile(latency_samples_ms, 99))
    print(f"  ONNX single-row latency p99 (100 samples): {latency_p99:.2f} ms")
    check(
        f"{name} ONNX latency smoke gate",
        latency_p99 <= 250,
        f"p99={latency_p99:.2f} ms (threshold 250 ms on this host)",
    )

    if name == "xgb_pathway_fit":
        test_meta = bundle["test_rows"]
    else:
        test_meta = bundle["test_rows"]
    tier_accuracies = {}
    for tier in ("Low", "Medium", "High"):
        mask = test_meta["resource_level"].to_numpy() == tier
        if mask.any():
            tier_accuracies[tier] = float(
                accuracy_score(truth[mask], py_predictions[mask])
            )
    if len(tier_accuracies) == 3:
        gap = max(tier_accuracies.values()) - min(tier_accuracies.values())
        print(
            "  synthetic resource subgroup accuracy: "
            + ", ".join(f"{tier}={score:.3f}" for tier, score in tier_accuracies.items())
            + f"; gap={gap:.3f}"
        )
        check(
            f"{name} synthetic resource subgroup gap",
            gap <= 0.06,
            f"gap={gap:.3f} (threshold 0.060)",
        )

    required_accuracy = {
        "xgb_early_warning": 0.85,
        "xgb_pathway_fit": 0.88,
        "xgb_intervention": 0.90,
    }[name]
    check(
        f"{name} synthetic holdout metrics",
        accuracy >= required_accuracy and macro_f1 >= 0.85,
        f"accuracy={accuracy:.3f} (>= {required_accuracy:.2f}), "
        f"macro-F1={macro_f1:.3f} (>= 0.85)",
    )

print("\nSummary:")
if failures:
    print("FAILED checks: " + ", ".join(failures))
    print("Do not treat the synthetic models as approved for operational use.")
    sys.exit(1)
print("All artifact and implementation-consistency checks passed.")
print("This is not evidence that real-world assessment is accurate or fair.")
