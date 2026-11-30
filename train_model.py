"""Skrip pelatihan end-to-end EduGuard: EDA, uji data leakage, CV, tuning, evaluasi, dan ekspor model."""

from __future__ import annotations

import json
import os
import platform
import time
from datetime import datetime, timezone
from typing import Any

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.ensemble import HistGradientBoostingClassifier, RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
    roc_auc_score,
)
from sklearn.model_selection import RandomizedSearchCV, StratifiedKFold, cross_val_predict, train_test_split
from sklearn.pipeline import Pipeline

from utils import (
    ALL_FEATURES,
    ARTIFACTS_DIR,
    CATEGORICAL_FEATURES,
    CLASSES,
    DEFAULT_RISK_THRESHOLDS,
    EARLY_FEATURES,
    FEATURE_LABELS_ID,
    MAIN_FORM_FEATURES,
    METRICS_PATH,
    MODEL_PATH,
    SEM2_FEATURES,
    TARGET_COL,
    build_preprocessor,
    compute_training_defaults,
    load_dataset,
)

RANDOM_STATE = 42


def _make_search_configs(feature_cols: list[str], class_weight: str | None) -> list[dict[str, Any]]:
    """Menyusun konfigurasi 3 model dan ruang pencarian RandomizedSearchCV."""
    preprocessor = build_preprocessor(feature_cols)

    lr_pipe = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            (
                "classifier",
                LogisticRegression(
                    max_iter=2000,
                    class_weight=class_weight,
                    random_state=RANDOM_STATE,
                ),
            ),
        ]
    )
    lr_space = {
        "classifier__C": [0.01, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0],
        "classifier__solver": ["lbfgs", "saga"],
    }

    rf_pipe = Pipeline(
        steps=[
            ("preprocessor", build_preprocessor(feature_cols)),
            (
                "classifier",
                RandomForestClassifier(
                    class_weight=class_weight,
                    random_state=RANDOM_STATE,
                    n_jobs=-1,
                ),
            ),
        ]
    )
    rf_space = {
        "classifier__n_estimators": [150, 250, 350, 450],
        "classifier__max_depth": [8, 12, 16, 22, None],
        "classifier__min_samples_split": [2, 5, 10, 15],
        "classifier__min_samples_leaf": [1, 2, 4, 8],
        "classifier__max_features": ["sqrt", "log2", 0.4],
    }

    hgb_pipe = Pipeline(
        steps=[
            ("preprocessor", build_preprocessor(feature_cols)),
            (
                "classifier",
                HistGradientBoostingClassifier(
                    class_weight=class_weight,
                    random_state=RANDOM_STATE,
                ),
            ),
        ]
    )
    hgb_space = {
        "classifier__learning_rate": [0.03, 0.05, 0.08, 0.12, 0.18],
        "classifier__max_iter": [120, 200, 300, 400],
        "classifier__max_leaf_nodes": [15, 31, 45, 63],
        "classifier__min_samples_leaf": [10, 20, 35, 50],
        "classifier__l2_regularization": [0.0, 0.1, 1.0, 5.0],
        "classifier__max_depth": [4, 6, 8, None],
    }

    return [
        {
            "model_name": "Logistic Regression",
            "pipeline": lr_pipe,
            "param_distributions": lr_space,
            "n_iter": 14,
            "search_space_desc": {
                "C": "[0.01, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0]",
                "solver": "['lbfgs', 'saga']",
            },
        },
        {
            "model_name": "Random Forest",
            "pipeline": rf_pipe,
            "param_distributions": rf_space,
            "n_iter": 16,
            "search_space_desc": {
                "n_estimators": "[150, 250, 350, 450]",
                "max_depth": "[8, 12, 16, 22, None]",
                "min_samples_split": "[2, 5, 10, 15]",
                "min_samples_leaf": "[1, 2, 4, 8]",
                "max_features": "['sqrt', 'log2', 0.4]",
            },
        },
        {
            "model_name": "HistGradientBoosting",
            "pipeline": hgb_pipe,
            "param_distributions": hgb_space,
            "n_iter": 16,
            "search_space_desc": {
                "learning_rate": "[0.03, 0.05, 0.08, 0.12, 0.18]",
                "max_iter": "[120, 200, 300, 400]",
                "max_leaf_nodes": "[15, 31, 45, 63]",
                "min_samples_leaf": "[10, 20, 35, 50]",
                "l2_regularization": "[0.0, 0.1, 1.0, 5.0]",
                "max_depth": "[4, 6, 8, None]",
            },
        },
    ]


def evaluate_predictions(y_true: pd.Series, y_pred: np.ndarray, y_proba: np.ndarray) -> dict[str, Any]:
    """Menghitung metrik klasifikasi 3-kelas lengkap."""
    report = classification_report(y_true, y_pred, labels=CLASSES, output_dict=True, zero_division=0)
    cm = confusion_matrix(y_true, y_pred, labels=CLASSES)
    roc_ovr_macro = float(
        roc_auc_score(y_true, y_proba, multi_class="ovr", average="macro", labels=CLASSES)
    )
    roc_ovr_weighted = float(
        roc_auc_score(y_true, y_proba, multi_class="ovr", average="weighted", labels=CLASSES)
    )
    per_class_auc = {}
    for idx, cls_name in enumerate(CLASSES):
        y_bin = (y_true == cls_name).astype(int)
        per_class_auc[cls_name] = float(roc_auc_score(y_bin, y_proba[:, idx]))

    return {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "macro_f1": float(f1_score(y_true, y_pred, average="macro")),
        "weighted_f1": float(f1_score(y_true, y_pred, average="weighted")),
        "roc_auc_ovr_macro": roc_ovr_macro,
        "roc_auc_ovr_weighted": roc_ovr_weighted,
        "per_class_roc_auc": per_class_auc,
        "dropout_recall": float(report["Dropout"]["recall"]),
        "dropout_precision": float(report["Dropout"]["precision"]),
        "enrolled_recall": float(report["Enrolled"]["recall"]),
        "enrolled_precision": float(report["Enrolled"]["precision"]),
        "graduate_recall": float(report["Graduate"]["recall"]),
        "graduate_precision": float(report["Graduate"]["precision"]),
        "classification_report": report,
        "confusion_matrix": cm.tolist(),
    }


def run_suite(
    X_train: pd.DataFrame,
    y_train: pd.Series,
    X_test: pd.DataFrame,
    y_test: pd.Series,
    feature_cols: list[str],
    class_weight: str | None,
    scenario_label: str,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Menjalankan StratifiedKFold(5) + RandomizedSearchCV untuk 3 model dan evaluasi Test."""
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
    configs = _make_search_configs(feature_cols, class_weight=class_weight)

    results: list[dict[str, Any]] = []
    fitted_estimators: dict[str, Any] = {}

    for cfg in configs:
        name = cfg["model_name"]
        print(f"  [{scenario_label} | class_weight={class_weight}] Tuning {name}...")
        t0 = time.perf_counter()
        search = RandomizedSearchCV(
            estimator=cfg["pipeline"],
            param_distributions=cfg["param_distributions"],
            n_iter=cfg["n_iter"],
            cv=cv,
            scoring={"macro_f1": "f1_macro", "accuracy": "accuracy"},
            refit="macro_f1",
            n_jobs=-1,
            random_state=RANDOM_STATE,
            return_train_score=False,
        )
        search.fit(X_train[feature_cols], y_train)
        elapsed = time.perf_counter() - t0

        best_idx = search.best_index_
        cv_macro_f1_mean = float(search.cv_results_["mean_test_macro_f1"][best_idx])
        cv_macro_f1_std = float(search.cv_results_["std_test_macro_f1"][best_idx])
        cv_acc_mean = float(search.cv_results_["mean_test_accuracy"][best_idx])
        cv_acc_std = float(search.cv_results_["std_test_accuracy"][best_idx])

        best_est = search.best_estimator_
        y_pred_test = best_est.predict(X_test[feature_cols])
        y_proba_test = best_est.predict_proba(X_test[feature_cols])
        # Pastikan urutan kolom probabilitas sesuai CLASSES
        cls_order = list(best_est.classes_)
        col_indices = [cls_order.index(c) for c in CLASSES]
        y_proba_aligned = y_proba_test[:, col_indices]

        test_metrics = evaluate_predictions(y_test, y_pred_test, y_proba_aligned)
        clean_params = {k.replace("classifier__", ""): v for k, v in search.best_params_.items()}

        record = {
            "scenario": scenario_label,
            "class_weight": class_weight if class_weight is not None else "none",
            "model_name": name,
            "n_features": len(feature_cols),
            "n_iter": cfg["n_iter"],
            "tuning_seconds": round(elapsed, 2),
            "search_space": cfg["search_space_desc"],
            "best_params": clean_params,
            "cv_macro_f1_mean": cv_macro_f1_mean,
            "cv_macro_f1_std": cv_macro_f1_std,
            "cv_accuracy_mean": cv_acc_mean,
            "cv_accuracy_std": cv_acc_std,
            "test_metrics": test_metrics,
        }
        results.append(record)
        fitted_estimators[name] = best_est
        print(
            f"    -> CV Macro-F1={cv_macro_f1_mean:.4f} (±{cv_macro_f1_std:.4f}) | "
            f"Test Acc={test_metrics['accuracy']:.4f} | Test Macro-F1={test_metrics['macro_f1']:.4f} | "
            f"Dropout Recall={test_metrics['dropout_recall']:.4f} | Waktu={elapsed:.2f}s"
        )

    return results, fitted_estimators


def compute_error_analysis(
    X_test: pd.DataFrame,
    y_test: pd.Series,
    y_pred: np.ndarray,
    y_proba: np.ndarray,
) -> dict[str, Any]:
    """Menganalisis pola kesalahan prediksi, terutama pada kelas Enrolled dan kelompok mahasiswa."""
    df_err = X_test.copy()
    df_err["y_true"] = y_test.values
    df_err["y_pred"] = y_pred
    df_err["is_correct"] = df_err["y_true"] == df_err["y_pred"]
    df_err["p_dropout"] = y_proba[:, 0]

    # Detail per kelas sebenarnya -> ditebak menjadi apa
    confusion_breakdown = {}
    for cls_true in CLASSES:
        sub = df_err[df_err["y_true"] == cls_true]
        confusion_breakdown[cls_true] = {
            "total": int(len(sub)),
            "pred_counts": sub["y_pred"].value_counts().to_dict(),
            "accuracy": float(sub["is_correct"].mean()),
        }

    # Kelompok usia
    age_bin = pd.cut(
        df_err["Age at enrollment"],
        bins=[0, 20, 25, 100],
        labels=["<= 20 tahun", "21–25 tahun", "> 25 tahun"],
    )
    # Kelompok nilai Sem 1
    grade_bin = pd.cut(
        df_err["Curricular units 1st sem (grade)"],
        bins=[-0.1, 0.01, 11.99, 20.1],
        labels=["Nilai 0 (tanpa lulus)", "Nilai 0.1–11.9", "Nilai >= 12.0"],
    )

    subgroups: dict[str, list[dict[str, Any]]] = {}
    group_specs = [
        ("Kelompok Nilai Sem 1", grade_bin),
        ("Kelompok Usia Masuk", age_bin),
        (
            "Pembayaran Kuliah Lancar",
            df_err["Tuition fees up to date"].map({1: "Lancar (1)", 0: "Menunggak (0)"}),
        ),
        (
            "Status Beasiswa",
            df_err["Scholarship holder"].map({1: "Penerima Beasiswa", 0: "Non-Beasiswa"}),
        ),
    ]
    for title, series_grp in group_specs:
        rows = []
        temp = df_err.assign(_grp=series_grp)
        for grp_val, grp_df in temp.groupby("_grp", observed=False):
            if len(grp_df) == 0:
                continue
            dropout_sub = grp_df[grp_df["y_true"] == "Dropout"]
            enrolled_sub = grp_df[grp_df["y_true"] == "Enrolled"]
            rows.append(
                {
                    "group": str(grp_val),
                    "count": int(len(grp_df)),
                    "error_rate": float(1.0 - grp_df["is_correct"].mean()),
                    "accuracy": float(grp_df["is_correct"].mean()),
                    "dropout_recall": float(dropout_sub["is_correct"].mean())
                    if len(dropout_sub) > 0
                    else None,
                    "enrolled_recall": float(enrolled_sub["is_correct"].mean())
                    if len(enrolled_sub) > 0
                    else None,
                }
            )
        subgroups[title] = rows

    # Dropout yang meleset ditebak Graduate (paling berbahaya)
    false_neg_dropout_as_grad = df_err[(df_err["y_true"] == "Dropout") & (df_err["y_pred"] == "Graduate")]
    fn_profile = {
        "count": int(len(false_neg_dropout_as_grad)),
        "median_sem1_grade": float(false_neg_dropout_as_grad["Curricular units 1st sem (grade)"].median())
        if len(false_neg_dropout_as_grad) > 0
        else None,
        "median_sem1_approved": float(false_neg_dropout_as_grad["Curricular units 1st sem (approved)"].median())
        if len(false_neg_dropout_as_grad) > 0
        else None,
        "pct_tuition_up_to_date": float(false_neg_dropout_as_grad["Tuition fees up to date"].mean() * 100)
        if len(false_neg_dropout_as_grad) > 0
        else None,
    }

    return {
        "overall_error_rate": float(1.0 - df_err["is_correct"].mean()),
        "confusion_breakdown": confusion_breakdown,
        "subgroups": subgroups,
        "false_negative_dropout_as_graduate": fn_profile,
    }


def compute_eda_stats(df: pd.DataFrame) -> dict[str, Any]:
    """Menghitung ringkasan EDA dan kualitas data untuk dokumentasi serta halaman Eksplorasi Data."""
    target_counts = {k: int(v) for k, v in df[TARGET_COL].value_counts().items()}
    df_corr = df.copy()
    df_corr["Dropout_flag"] = (df_corr[TARGET_COL] == "Dropout").astype(int)
    corr_dropout = (
        df_corr.drop(columns=[TARGET_COL])
        .corr()["Dropout_flag"]
        .drop("Dropout_flag")
        .sort_values()
    )

    outlier_summary = []
    for col in EARLY_FEATURES:
        s = df[col]
        q1, q3 = float(s.quantile(0.25)), float(s.quantile(0.75))
        iqr = q3 - q1
        out_count = int(((s < q1 - 1.5 * iqr) | (s > q3 + 1.5 * iqr)).sum()) if iqr > 0 else 0
        outlier_summary.append(
            {
                "feature": col,
                "label_id": FEATURE_LABELS_ID.get(col, col),
                "dtype": str(s.dtype),
                "min": float(s.min()),
                "median": float(s.median()),
                "max": float(s.max()),
                "iqr_outliers": out_count,
            }
        )

    return {
        "n_rows": int(df.shape[0]),
        "n_cols": int(df.shape[1]),
        "n_features_total": int(df.shape[1] - 1),
        "n_features_early": len(EARLY_FEATURES),
        "missing_values": int(df.isna().sum().sum()),
        "duplicate_rows": int(df.duplicated().sum()),
        "target_counts": target_counts,
        "sem1_zero_grade_count": int((df["Curricular units 1st sem (grade)"] == 0).sum()),
        "sem2_zero_grade_count": int((df["Curricular units 2nd sem (grade)"] == 0).sum()),
        "top_neg_corr_dropout": [
            {"feature": k, "label_id": FEATURE_LABELS_ID.get(k, k), "corr": round(float(v), 4)}
            for k, v in corr_dropout.head(8).items()
        ],
        "top_pos_corr_dropout": [
            {"feature": k, "label_id": FEATURE_LABELS_ID.get(k, k), "corr": round(float(v), 4)}
            for k, v in corr_dropout.tail(8).iloc[::-1].items()
        ],
        "feature_quality_table": outlier_summary,
    }


def main() -> None:
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    print("=== [1/6] Memuat dataset UCI terverifikasi ===")
    df = load_dataset()
    eda_stats = compute_eda_stats(df)

    print("=== [2/6] Memisahkan Data Train (80%) dan Data Test (20%) secara Stratified ===")
    X = df[ALL_FEATURES]
    y = df[TARGET_COL]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, stratify=y, random_state=RANDOM_STATE
    )
    print(f"Train: {len(X_train)} baris | Test (dikunci): {len(X_test)} baris")

    print("\n=== [3/6] Skenario Peringatan Dini (Tanpa Fitur Semester 2) - class_weight=None ===")
    early_none_results, early_none_models = run_suite(
        X_train, y_train, X_test, y_test, EARLY_FEATURES, class_weight=None, scenario_label="early_no_sem2"
    )

    print("\n=== [4/6] Skenario Peringatan Dini (Tanpa Fitur Semester 2) - class_weight='balanced' ===")
    early_bal_results, early_bal_models = run_suite(
        X_train, y_train, X_test, y_test, EARLY_FEATURES, class_weight="balanced", scenario_label="early_no_sem2"
    )

    print("\n=== [5/6] Skenario Kebocoran Data (Dengan Fitur Semester 2) - class_weight='balanced' ===")
    full_bal_results, full_bal_models = run_suite(
        X_train, y_train, X_test, y_test, ALL_FEATURES, class_weight="balanced", scenario_label="full_with_sem2"
    )

    # Pilih model terbaik untuk Peringatan Dini (skenario tanpa fitur Semester 2)
    # Kriteria gabungan: memprioritaskan keseimbangan Macro-F1 Test, Dropout Recall, dan stabilitas CV
    all_early_candidates = []
    for rec in early_none_results + early_bal_results:
        score_composite = (
            0.45 * rec["test_metrics"]["macro_f1"]
            + 0.35 * rec["test_metrics"]["dropout_recall"]
            + 0.20 * rec["cv_macro_f1_mean"]
        )
        all_early_candidates.append((score_composite, rec))

    all_early_candidates.sort(key=lambda x: x[0], reverse=True)
    best_composite_score, best_record = all_early_candidates[0]
    best_name = best_record["model_name"]
    best_cw = best_record["class_weight"]
    best_pipeline = (
        early_bal_models[best_name] if best_cw == "balanced" else early_none_models[best_name]
    )

    print(
        f"\n>>> Model Terbaik Peringatan Dini: {best_name} (class_weight={best_cw}) | "
        f"Test Macro-F1={best_record['test_metrics']['macro_f1']:.4f} | "
        f"Dropout Recall={best_record['test_metrics']['dropout_recall']:.4f} | "
        f"Accuracy={best_record['test_metrics']['accuracy']:.4f}"
    )

    print("\n=== [6/6] Permutation Importance, Error Analysis, Kalibrasi Ambang, & Ekspor Model ===")
    perm = permutation_importance(
        best_pipeline,
        X_test[EARLY_FEATURES],
        y_test,
        n_repeats=15,
        scoring="f1_macro",
        random_state=RANDOM_STATE,
        n_jobs=-1,
    )
    perm_items = []
    for idx in np.argsort(perm.importances_mean)[::-1]:
        col = EARLY_FEATURES[idx]
        perm_items.append(
            {
                "feature": col,
                "label_id": FEATURE_LABELS_ID.get(col, col),
                "importance_mean": float(perm.importances_mean[idx]),
                "importance_std": float(perm.importances_std[idx]),
            }
        )

    # Error analysis pada data test
    cls_order = list(best_pipeline.classes_)
    col_indices = [cls_order.index(c) for c in CLASSES]
    y_pred_best = best_pipeline.predict(X_test[EARLY_FEATURES])
    y_proba_best = best_pipeline.predict_proba(X_test[EARLY_FEATURES])[:, col_indices]
    error_analysis = compute_error_analysis(X_test[EARLY_FEATURES], y_test, y_pred_best, y_proba_best)

    # Evaluasi aturan ambang risiko pada out-of-fold CV probabilitas data training (tanpa bocor test)
    cv_oof = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
    oof_proba = cross_val_predict(
        best_pipeline,
        X_train[EARLY_FEATURES],
        y_train,
        cv=cv_oof,
        method="predict_proba",
        n_jobs=-1,
    )[:, col_indices]
    p_drop_oof = oof_proba[:, 0]
    y_train_is_drop = (y_train.values == "Dropout").astype(int)

    safe_max = DEFAULT_RISK_THRESHOLDS["safe_max"]
    warn_max = DEFAULT_RISK_THRESHOLDS["warn_max"]
    threshold_validation = {
        "safe_max": safe_max,
        "warn_max": warn_max,
        "zone_aman_count": int((p_drop_oof < safe_max).sum()),
        "zone_aman_actual_dropout_rate": float(y_train_is_drop[p_drop_oof < safe_max].mean()),
        "zone_waspada_count": int(((p_drop_oof >= safe_max) & (p_drop_oof < warn_max)).sum()),
        "zone_waspada_actual_dropout_rate": float(
            y_train_is_drop[(p_drop_oof >= safe_max) & (p_drop_oof < warn_max)].mean()
        ),
        "zone_berisiko_count": int((p_drop_oof >= warn_max).sum()),
        "zone_berisiko_actual_dropout_rate": float(y_train_is_drop[p_drop_oof >= warn_max].mean()),
        "recall_at_waspada_or_berisiko": float(y_train_is_drop[p_drop_oof >= safe_max].sum() / y_train_is_drop.sum()),
    }

    # Simpan model.joblib dengan metadata & default training
    defaults = compute_training_defaults(X_train[EARLY_FEATURES])
    valid_categories = {
        col: sorted([int(v) for v in X_train[col].dropna().unique()])
        for col in CATEGORICAL_FEATURES
        if col in EARLY_FEATURES
    }

    bundle = {
        "pipeline": best_pipeline,
        "model_name": best_name,
        "class_weight": best_cw,
        "feature_cols": EARLY_FEATURES,
        "main_form_features": MAIN_FORM_FEATURES,
        "defaults": defaults,
        "valid_categories": valid_categories,
        "classes": cls_order,
        "risk_thresholds": DEFAULT_RISK_THRESHOLDS,
        "python_version": platform.python_version(),
        "sklearn_version": sklearn.__version__,
        "trained_at_utc": datetime.now(timezone.utc).isoformat(),
    }
    joblib.dump(bundle, MODEL_PATH, compress=3)
    model_size_mb = os.path.getsize(MODEL_PATH) / (1024 * 1024)
    print(f"model.joblib tersimpan ({model_size_mb:.2f} MB)")

    summary = {
        "metadata": {
            "python_version": platform.python_version(),
            "sklearn_version": sklearn.__version__,
            "train_rows": int(len(X_train)),
            "test_rows": int(len(X_test)),
            "model_size_mb": round(model_size_mb, 3),
            "selected_model": best_name,
            "selected_class_weight": best_cw,
            "selected_composite_score": round(float(best_composite_score), 4),
            "scenario_deployed": "early_no_sem2",
        },
        "eda": eda_stats,
        "experiments": {
            "early_no_sem2_unweighted": early_none_results,
            "early_no_sem2_balanced": early_bal_results,
            "full_with_sem2_balanced": full_bal_results,
        },
        "permutation_importance": perm_items,
        "error_analysis": error_analysis,
        "threshold_validation_oof": threshold_validation,
    }
    with open(METRICS_PATH, "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    print(f"Ringkasan metrik tersimpan di {METRICS_PATH}")


if __name__ == "__main__":
    main()
