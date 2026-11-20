import os

import joblib
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.compose import ColumnTransformer
from sklearn.metrics import accuracy_score, silhouette_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import LabelEncoder, OneHotEncoder, StandardScaler
from xgboost import XGBClassifier


DATASET_PATH = "tathmini_ml_training_3000.csv"
MODELS_DIR = "models"


def main() -> None:
    os.makedirs(MODELS_DIR, exist_ok=True)
    df = pd.read_csv(DATASET_PATH)
    print(f"Loaded {len(df)} rows from {DATASET_PATH}\n")

    cluster_features = [
        "resource_normalized_score",
        "cba_mastery_level",
        "engagement_score",
        "attendance_rate",
        "mastery_delta",
    ]

    cluster_pipeline = Pipeline([
        ("scaler", StandardScaler()),
        ("kmeans", KMeans(n_clusters=4, random_state=42, n_init=10)),
    ])

    df["cluster_id"] = cluster_pipeline.fit_predict(df[cluster_features])
    scaled_cluster_features = cluster_pipeline.named_steps["scaler"].transform(
        df[cluster_features]
    )
    sil_score = silhouette_score(scaled_cluster_features, df["cluster_id"])

    cluster_order = (
        df.groupby("cluster_id")["resource_normalized_score"]
        .mean()
        .sort_values()
        .index.tolist()
    )
    tier_labels = {
        cluster_order[0]: "Tier 1 (Bottom 25% - Intensive Support)",
        cluster_order[1]: "Tier 2 (25th-50th Percentile - Developing)",
        cluster_order[2]: "Tier 3 (50th-75th Percentile - Proficient)",
        cluster_order[3]: "Tier 4 (Top 25% - Advanced Cohort)",
    }
    df["percentile_cluster"] = df["cluster_id"].map(tier_labels)

    print(f"[1] K-Means Clustering Silhouette Score: {sil_score:.3f}")
    print(
        df.groupby("percentile_cluster")[
            ["resource_normalized_score", "cba_mastery_level"]
        ].mean()
    )
    print()

    joblib.dump(
        {
            "pipeline": cluster_pipeline,
            "tier_labels": tier_labels,
            "features": cluster_features,
        },
        f"{MODELS_DIR}/kmeans_competency_clusters.joblib",
    )

    risk_cat_cols = [
        "school_tier",
        "resource_level",
        "learning_area",
        "kicd_core_competency",
    ]
    risk_num_cols = [
        "grade_num",
        "prev_year_2_mastery",
        "prev_year_1_mastery",
        "engagement_score",
        "attendance_rate",
        "observation_count",
    ]

    risk_preprocessor = ColumnTransformer([
        ("cat", OneHotEncoder(handle_unknown="ignore"), risk_cat_cols),
        ("num", "passthrough", risk_num_cols),
    ])
    X_risk = df[risk_cat_cols + risk_num_cols]
    y_risk = df["at_risk_flag"]
    X_tr, X_te, y_tr, y_te = train_test_split(
        X_risk,
        y_risk,
        test_size=0.2,
        random_state=42,
        stratify=y_risk,
    )

    risk_model = Pipeline([
        ("prep", risk_preprocessor),
        (
            "xgb",
            XGBClassifier(
                n_estimators=150,
                max_depth=4,
                learning_rate=0.08,
                random_state=42,
            ),
        ),
    ])
    risk_model.fit(X_tr, y_tr)
    risk_preds = risk_model.predict(X_te)
    print(
        "[2] XGBoost Early-Warning At-Risk Accuracy: "
        f"{accuracy_score(y_te, risk_preds)*100:.2f}%"
    )
    joblib.dump(risk_model, f"{MODELS_DIR}/xgb_early_warning.joblib")

    sec_df = df[df["grade_num"] >= 7].copy()
    path_cat_cols = [
        "school_tier",
        "resource_level",
        "learning_area",
        "kicd_core_competency",
    ]
    path_num_cols = [
        "grade_num",
        "cba_mastery_level",
        "engagement_score",
        "resource_normalized_score",
        "mastery_delta",
    ]

    path_le = LabelEncoder()
    y_path = path_le.fit_transform(sec_df["senior_pathway_fit"])
    X_path = sec_df[path_cat_cols + path_num_cols]
    X_tr_p, X_te_p, y_tr_p, y_te_p = train_test_split(
        X_path,
        y_path,
        test_size=0.2,
        random_state=42,
        stratify=y_path,
    )

    path_preprocessor = ColumnTransformer([
        ("cat", OneHotEncoder(handle_unknown="ignore"), path_cat_cols),
        ("num", "passthrough", path_num_cols),
    ])
    path_model = Pipeline([
        ("prep", path_preprocessor),
        (
            "xgb",
            XGBClassifier(
                n_estimators=150,
                max_depth=4,
                learning_rate=0.08,
                random_state=42,
            ),
        ),
    ])
    path_model.fit(X_tr_p, y_tr_p)
    path_preds = path_model.predict(X_te_p)
    print(
        "[3] XGBoost Senior Pathway Fit Accuracy: "
        f"{accuracy_score(y_te_p, path_preds)*100:.2f}%"
    )
    joblib.dump(
        {"model": path_model, "label_encoder": path_le},
        f"{MODELS_DIR}/xgb_pathway_fit.joblib",
    )

    risk_df = df[df["at_risk_flag"] == 1].copy()
    int_cat_cols = [
        "school_tier",
        "resource_level",
        "learning_area",
        "kicd_core_competency",
    ]
    int_num_cols = [
        "grade_num",
        "cba_mastery_level",
        "engagement_score",
        "attendance_rate",
    ]

    int_le = LabelEncoder()
    y_int = int_le.fit_transform(risk_df["recommended_intervention"])
    X_int = risk_df[int_cat_cols + int_num_cols]
    X_tr_i, X_te_i, y_tr_i, y_te_i = train_test_split(
        X_int,
        y_int,
        test_size=0.2,
        random_state=42,
        stratify=y_int,
    )

    int_preprocessor = ColumnTransformer([
        ("cat", OneHotEncoder(handle_unknown="ignore"), int_cat_cols),
        ("num", "passthrough", int_num_cols),
    ])
    int_model = Pipeline([
        ("prep", int_preprocessor),
        (
            "xgb",
            XGBClassifier(
                n_estimators=150,
                max_depth=4,
                learning_rate=0.08,
                random_state=42,
            ),
        ),
    ])
    int_model.fit(X_tr_i, y_tr_i)
    int_preds = int_model.predict(X_te_i)
    print(
        "[4] XGBoost Intervention Accuracy: "
        f"{accuracy_score(y_te_i, int_preds)*100:.2f}%"
    )
    joblib.dump(
        {"model": int_model, "label_encoder": int_le},
        f"{MODELS_DIR}/xgb_intervention.joblib",
    )

    print("\nAll 4 trained models saved cleanly inside ./models/")


if __name__ == "__main__":
    main()
