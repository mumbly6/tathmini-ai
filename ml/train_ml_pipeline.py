"""Train synthetic development models and export numeric-input ONNX artifacts.

Scores from generated fixtures are smoke-test metrics, not estimates of field
performance. Use educator-labelled, governed data before operational deployment.
"""

import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import (
    accuracy_score,
    brier_score_loss,
    f1_score,
    roc_auc_score,
    silhouette_score,
)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from skl2onnx import convert_sklearn, update_registered_converter
from skl2onnx.common.data_types import FloatTensorType
from skl2onnx.common.shape_calculator import calculate_linear_classifier_output_shapes
from onnxmltools.convert.xgboost.operator_converters.XGBoost import convert_xgboost
from xgboost import XGBClassifier

ROOT = Path(__file__).resolve().parents[1]
OBSERVATIONS_PATH = ROOT / "tathmini_ml_training_3000.csv"
PROFILES_PATH = ROOT / "tathmini_learner_profiles_1000.csv"
MODELS_DIR = ROOT / "models"
SEED = 42

update_registered_converter(
    XGBClassifier,
    "TathminiXGBoostClassifier",
    calculate_linear_classifier_output_shapes,
    convert_xgboost,
    options={"nocl": [True, False], "zipmap": [True, False, "columns"]},
)


def encoded_matrix(
    frame: pd.DataFrame,
    categorical: list[str],
    numeric: list[str],
) -> tuple[np.ndarray, OneHotEncoder, list[str]]:
    encoder = OneHotEncoder(handle_unknown="ignore", sparse_output=False)
    encoded = encoder.fit_transform(frame[categorical])
    values = np.hstack(
        [encoded, frame[numeric].astype(np.float32).to_numpy()]
    ).astype(np.float32)
    feature_names = list(encoder.get_feature_names_out(categorical)) + numeric
    return values, encoder, feature_names


def train_xgb(
    name: str,
    frame: pd.DataFrame,
    target_column: str,
    categorical: list[str],
    numeric: list[str],
    output_classes: list[str] | None = None,
) -> dict:
    matrix, encoder, feature_names = encoded_matrix(frame, categorical, numeric)
    target_values = frame[target_column].to_numpy()
    labels = sorted(np.unique(target_values).tolist())
    class_to_index = {label: index for index, label in enumerate(labels)}
    target = np.array([class_to_index[value] for value in target_values], dtype=np.int64)
    train_indices, test_indices = train_test_split(
        np.arange(len(frame)),
        test_size=0.2,
        random_state=SEED,
        stratify=target,
    )
    classifier = XGBClassifier(
        n_estimators=180,
        max_depth=4,
        learning_rate=0.06,
        subsample=0.85,
        colsample_bytree=0.9,
        objective="binary:logistic" if len(labels) == 2 else "multi:softprob",
        eval_metric="logloss" if len(labels) == 2 else "mlogloss",
        random_state=SEED,
        n_jobs=2,
    )
    classifier.fit(matrix[train_indices], target[train_indices])
    probabilities = classifier.predict_proba(matrix[test_indices])
    predictions = probabilities.argmax(axis=1)
    truth = target[test_indices]
    metrics = {
        "accuracy": float(accuracy_score(truth, predictions)),
        "macro_f1": float(f1_score(truth, predictions, average="macro")),
    }
    if len(labels) == 2:
        metrics["roc_auc"] = float(roc_auc_score(truth, probabilities[:, 1]))
        metrics["brier_score"] = float(brier_score_loss(truth, probabilities[:, 1]))
    else:
        metrics["roc_auc_ovr"] = float(
            roc_auc_score(truth, probabilities, multi_class="ovr", labels=np.arange(len(labels)))
        )

    model_path = MODELS_DIR / f"{name}.onnx"
    initial_type = [("float_input", FloatTensorType([None, matrix.shape[1]]))]
    graph = convert_sklearn(
        classifier,
        name,
        initial_types=initial_type,
        target_opset={"": 15, "ai.onnx.ml": 3},
        options={id(classifier): {"zipmap": False}},
    )
    model_path.write_bytes(graph.SerializeToString())
    joblib.dump(
        {
            "model": classifier,
            "encoder": encoder,
            "categorical_features": categorical,
            "numeric_features": numeric,
            "features": feature_names,
            "classes": [str(label) for label in labels],
            "test_x": matrix[test_indices],
            "test_y": truth,
            "test_rows": frame.iloc[test_indices].reset_index(drop=True),
            "metrics": metrics,
        },
        MODELS_DIR / f"{name}.joblib",
    )
    print(
        f"{name}: accuracy={metrics['accuracy']:.3f}, "
        f"macro-F1={metrics['macro_f1']:.3f}, "
        f"rows={len(train_indices)}/{len(test_indices)}"
    )
    return {
        "onnx_path": str(model_path.relative_to(ROOT)),
        "input_name": "float_input",
        "input_dim": int(matrix.shape[1]),
        "feature_names": feature_names,
        "categorical_features": {
            column: [str(value) for value in values]
            for column, values in zip(categorical, encoder.categories_)
        },
        "numeric_features": numeric,
        "classes": output_classes or [str(label) for label in labels],
        "metrics": metrics,
    }


def train_cluster_model(profiles: pd.DataFrame) -> dict:
    features = [
        "score_communication",
        "score_critical_thinking",
        "score_creativity",
        "score_citizenship",
        "score_digital_literacy",
        "score_learning_to_learn",
        "score_self_efficacy",
        "attendance_rate",
    ]
    matrix = profiles[features].astype(np.float32).to_numpy()
    pipeline = Pipeline([
        ("scaler", StandardScaler()),
        ("kmeans", KMeans(n_clusters=4, random_state=SEED, n_init=20)),
    ])
    clusters = pipeline.fit_predict(matrix)
    scaled = pipeline.named_steps["scaler"].transform(matrix)
    silhouette = float(silhouette_score(scaled, clusters))
    mapping = {}
    for cluster, group in profiles.assign(cluster=clusters).groupby("cluster"):
        mapping[str(int(cluster))] = str(group["true_archetype"].mode().iloc[0])

    graph = convert_sklearn(
        pipeline,
        "tathmini_kmeans_archetypes",
        initial_types=[("float_input", FloatTensorType([None, len(features)]))],
        target_opset={"": 15, "ai.onnx.ml": 3},
    )
    (MODELS_DIR / "kmeans_archetypes.onnx").write_bytes(graph.SerializeToString())
    joblib.dump(
        {
            "pipeline": pipeline,
            "features": features,
            "cluster_names": mapping,
            "test_x": matrix,
            "test_clusters": clusters,
            "silhouette": silhouette,
        },
        MODELS_DIR / "kmeans_archetypes.joblib",
    )
    print(f"kmeans_archetypes: silhouette={silhouette:.3f}; cluster map={mapping}")
    return {
        "onnx_path": "models/kmeans_archetypes.onnx",
        "input_name": "float_input",
        "input_dim": len(features),
        "feature_names": features,
        "cluster_names": mapping,
        "metrics": {"silhouette": silhouette},
    }


def main() -> None:
    MODELS_DIR.mkdir(exist_ok=True)
    observations = pd.read_csv(OBSERVATIONS_PATH)
    profiles = pd.read_csv(PROFILES_PATH)
    manifest = {
        "artifact_notice": (
            "Synthetic development data only. Do not use for student decisions."
        ),
        "models": {},
    }

    cohorts = {}
    grade_groups = {
        int(grade): group["resource_normalized_score"].to_numpy()
        for grade, group in observations.groupby("grade_num")
    }
    for (grade, subject), group in observations.groupby(["grade_num", "learning_area"]):
        cohort_size = len(group)
        if cohort_size >= 30:
            sample = group["resource_normalized_score"].to_numpy()
            source = "grade_and_subject"
        else:
            sample = grade_groups[int(grade)]
            source = "grade_fallback"
        cohorts[f"G{grade}::{subject}"] = {
            "percentiles": np.percentile(sample, np.arange(101)).round(4).tolist(),
            "source": source,
            "cohort_sample_size": cohort_size,
            "reference_sample_size": len(sample),
        }
    (MODELS_DIR / "cohort_percentile_lookup.json").write_text(
        json.dumps(cohorts, indent=2), encoding="utf-8"
    )
    print(f"cohort percentiles: {len(cohorts)} grade/subject groups")

    manifest["models"]["kmeans_archetypes"] = train_cluster_model(profiles)

    risk_categorical = [
        "school_tier",
        "resource_level",
        "learning_area",
        "kicd_core_competency",
    ]
    risk_numeric = [
        "grade_num",
        "prev_year_2_mastery",
        "prev_year_1_mastery",
        "mastery_delta",
        "engagement_score",
        "attendance_rate",
        "observation_count",
    ]
    manifest["models"]["xgb_early_warning"] = train_xgb(
        "xgb_early_warning",
        observations,
        "at_risk_flag",
        risk_categorical,
        risk_numeric,
        ["On-Track (0)", "At-Risk (1)"],
    )

    profile_cat = ["resource_level"]
    profile_numeric = [
        "score_communication",
        "score_critical_thinking",
        "score_creativity",
        "score_citizenship",
        "score_digital_literacy",
        "score_learning_to_learn",
        "score_self_efficacy",
        "attendance_rate",
        "grade_num",
        "resource_normalized_index",
    ]
    manifest["models"]["xgb_pathway_fit"] = train_xgb(
        "xgb_pathway_fit",
        profiles,
        "senior_pathway_fit",
        profile_cat,
        profile_numeric,
    )

    intervention_categorical = [
        "school_tier",
        "resource_level",
        "learning_area",
        "kicd_core_competency",
    ]
    intervention_numeric = [
        "grade_num",
        "cba_mastery_level",
        "engagement_score",
        "attendance_rate",
    ]
    manifest["models"]["xgb_intervention"] = train_xgb(
        "xgb_intervention",
        observations,
        "recommended_intervention",
        intervention_categorical,
        intervention_numeric,
        INTERVENTION_CLASSES,
    )

    (MODELS_DIR / "feature_manifest.json").write_text(
        json.dumps(manifest, indent=2), encoding="utf-8"
    )
    print("Wrote ONNX, parity-test bundles, cohort percentiles, and feature manifest.")


INTERVENTION_CLASSES = [
    "1-on-1 Remediation",
    "Enrichment & Peer Leadership",
    "Local Visual Aids",
    "Parental SMS Follow-up",
    "Peer Pairing",
    "Practical Group Task",
    "Structured Revision Log",
]


if __name__ == "__main__":
    main()
