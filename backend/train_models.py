
import os
import json
import warnings

import numpy as np
import pandas as pd
import joblib

from sklearn.model_selection import (
    train_test_split,
    GridSearchCV,
    StratifiedKFold,
    KFold
)

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline

from sklearn.neural_network import (
    MLPClassifier,
    MLPRegressor
)

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
    mean_absolute_error,
    mean_squared_error,
    r2_score
)

warnings.filterwarnings("ignore")

RANDOM_STATE = 42

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(BASE_DIR, "data", "Student data.csv")
MODEL_DIR = os.path.join(BASE_DIR, "saved_models")

os.makedirs(MODEL_DIR, exist_ok=True)

COLUMNS = [
    "first_term_gpa",
    "second_term_gpa",
    "first_language",
    "funding",
    "school",
    "fast_track",
    "coop",
    "residency",
    "gender",
    "previous_education",
    "age_group",
    "high_school_average",
    "math_score",
    "english_grade",
    "first_year_persistence"
]

CLASSIFICATION_FEATURES = [
    "first_term_gpa",
    "second_term_gpa",
    "funding",
    "fast_track",
    "coop",
    "previous_education",
    "high_school_average",
    "math_score",
    "english_grade"
]

REGRESSION_FEATURES = [
    "first_term_gpa",
    "funding",
    "fast_track",
    "coop",
    "previous_education",
    "high_school_average",
    "math_score",
    "english_grade"
]

CATEGORICAL_FEATURES = [
    "funding",
    "fast_track",
    "coop",
    "previous_education",
    "english_grade"
]

NUMERICAL_CLASSIFICATION = [
    "first_term_gpa",
    "second_term_gpa",
    "high_school_average",
    "math_score"
]

NUMERICAL_REGRESSION = [
    "first_term_gpa",
    "high_school_average",
    "math_score"
]


def load_data():

    if not os.path.exists(DATA_PATH):
        raise FileNotFoundError(
            f"Dataset not found: {DATA_PATH}"
        )

    # The CSV contains descriptive rows before its records.
    # Actual student records begin at zero-based row 23.
    raw = pd.read_csv(
        DATA_PATH,
        header=None,
        skiprows=23
    )

    if raw.shape[1] != 15:
        raise ValueError(
            "Expected 15 columns in the student dataset."
        )

    raw.columns = COLUMNS

    # Convert '?' and other invalid entries to NaN.
    for column in COLUMNS:
        raw[column] = pd.to_numeric(
            raw[column].replace("?", np.nan),
            errors="coerce"
        )

    return raw


def build_preprocessor(numerical_features):

    numerical_pipeline = Pipeline([
        (
            "imputer",
            SimpleImputer(
                strategy="median",
                add_indicator=True
            )
        ),
        (
            "scaler",
            StandardScaler()
        )
    ])

    categorical_pipeline = Pipeline([
        (
            "imputer",
            SimpleImputer(
                strategy="most_frequent"
            )
        ),
        (
            "encoder",
            OneHotEncoder(
                handle_unknown="ignore"
            )
        )
    ])

    preprocessor = ColumnTransformer([
        (
            "numerical",
            numerical_pipeline,
            numerical_features
        ),
        (
            "categorical",
            categorical_pipeline,
            CATEGORICAL_FEATURES
        )
    ])

    return preprocessor


def train_classification(data):

    print("\n================================")
    print("FIRST-YEAR PERSISTENCE MODEL")
    print("================================")

    # The target must be present.
    dataset = data.dropna(
        subset=["first_year_persistence"]
    ).copy()

    X = dataset[CLASSIFICATION_FEATURES]

    y = dataset["first_year_persistence"].astype(int)

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=RANDOM_STATE,
        stratify=y
    )

    preprocessor = build_preprocessor(
        NUMERICAL_CLASSIFICATION
    )

    pipeline = Pipeline([
        ("preprocessor", preprocessor),

        (
            "neural_network",
            MLPClassifier(
                max_iter=400,
                early_stopping=True,
                random_state=RANDOM_STATE
            )
        )
    ])

    parameters = {
        "neural_network__hidden_layer_sizes": [
            (32, 16),
            (64, 32)
        ],

        "neural_network__alpha": [
            0.001,
            0.01
        ]
    }

    search = GridSearchCV(
        estimator=pipeline,
        param_grid=parameters,
        cv=StratifiedKFold(
            n_splits=3,
            shuffle=True,
            random_state=RANDOM_STATE
        ),
        scoring="f1",
        n_jobs=-1
    )

    print("Training classification neural network...")

    search.fit(X_train, y_train)

    best_model = search.best_estimator_

    predictions = best_model.predict(X_test)

    probabilities = best_model.predict_proba(X_test)[:, 1]

    metrics = {
        "training_records": int(len(X_train)),
        "testing_records": int(len(X_test)),

        "accuracy": float(
            accuracy_score(y_test, predictions)
        ),

        "precision": float(
            precision_score(
                y_test,
                predictions,
                zero_division=0
            )
        ),

        "recall": float(
            recall_score(
                y_test,
                predictions,
                zero_division=0
            )
        ),

        "f1_score": float(
            f1_score(
                y_test,
                predictions,
                zero_division=0
            )
        ),

        "roc_auc": float(
            roc_auc_score(y_test, probabilities)
        ),

        "confusion_matrix": confusion_matrix(
            y_test,
            predictions
        ).tolist(),

        "best_parameters": {
            key: str(value)
            for key, value in search.best_params_.items()
        },

        "cross_validation_f1": float(search.best_score_)
    }

    model_path = os.path.join(
        MODEL_DIR,
        "persistence_model.joblib"
    )

    joblib.dump(best_model, model_path)

    print("\nClassification Results:")

    for key, value in metrics.items():
        print(f"{key}: {value}")

    return metrics


def train_regression(data):

    print("\n================================")
    print("SECOND-TERM GPA MODEL")
    print("================================")

    # A regression target must exist.
    # First-term GPA is also required because
    # it is an important predictor.
    dataset = data.dropna(
        subset=[
            "second_term_gpa",
            "first_term_gpa"
        ]
    ).copy()

    X = dataset[REGRESSION_FEATURES]

    y = dataset["second_term_gpa"]

    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=RANDOM_STATE
    )

    preprocessor = build_preprocessor(
        NUMERICAL_REGRESSION
    )

    pipeline = Pipeline([
        ("preprocessor", preprocessor),

        (
            "neural_network",
            MLPRegressor(
                max_iter=500,
                early_stopping=True,
                random_state=RANDOM_STATE
            )
        )
    ])

    parameters = {
        "neural_network__hidden_layer_sizes": [
            (32, 16),
            (64, 32)
        ],

        "neural_network__alpha": [
            0.001,
            0.01
        ]
    }

    search = GridSearchCV(
        estimator=pipeline,
        param_grid=parameters,
        cv=KFold(
            n_splits=3,
            shuffle=True,
            random_state=RANDOM_STATE
        ),
        scoring="neg_mean_absolute_error",
        n_jobs=-1
    )

    print("Training regression neural network...")

    search.fit(X_train, y_train)

    best_model = search.best_estimator_

    predictions = best_model.predict(X_test)

    # GPA must remain within its documented range.
    predictions = np.clip(
        predictions,
        0,
        4.5
    )

    metrics = {
        "training_records": int(len(X_train)),
        "testing_records": int(len(X_test)),

        "mae": float(
            mean_absolute_error(
                y_test,
                predictions
            )
        ),

        "mse": float(
            mean_squared_error(
                y_test,
                predictions
            )
        ),

        "rmse": float(
            np.sqrt(
                mean_squared_error(
                    y_test,
                    predictions
                )
            )
        ),

        "r2": float(
            r2_score(
                y_test,
                predictions
            )
        ),

        "best_parameters": {
            key: str(value)
            for key, value in search.best_params_.items()
        },

        "cross_validation_mae": float(
            -search.best_score_
        )
    }

    model_path = os.path.join(
        MODEL_DIR,
        "gpa_model.joblib"
    )

    joblib.dump(best_model, model_path)

    print("\nRegression Results:")

    for key, value in metrics.items():
        print(f"{key}: {value}")

    return metrics


def main():

    print("Loading student dataset...")

    data = load_data()

    print("\nDataset Information")

    print("Total records:", len(data))

    print("\nMissing values:")

    print(data.isnull().sum())

    print("\nPersistence distribution:")

    print(data["first_year_persistence"].value_counts())

    classification_results = train_classification(data)

    regression_results = train_regression(data)

    results = {
        "dataset_records": int(len(data)),
        "classification": classification_results,
        "regression": regression_results
    }

    results_path = os.path.join(
        MODEL_DIR,
        "evaluation_results.json"
    )

    with open(results_path, "w") as file:
        json.dump(
            results,
            file,
            indent=4
        )

    print("\n================================")
    print("TRAINING COMPLETED")
    print("================================")

    print("Models saved in:", MODEL_DIR)

    print("Evaluation saved in:", results_path)


if __name__ == "__main__":
    main()
