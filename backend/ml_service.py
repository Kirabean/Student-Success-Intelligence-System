
import os
import joblib
import numpy as np
import pandas as pd


BASE_DIR = os.path.dirname(os.path.abspath(__file__))

MODEL_DIR = os.path.join(
    BASE_DIR,
    "saved_models"
)


classification_path = os.path.join(
    MODEL_DIR,
    "persistence_model.joblib"
)

regression_path = os.path.join(
    MODEL_DIR,
    "gpa_model.joblib"
)


if not os.path.exists(classification_path):
    raise FileNotFoundError(
        "Persistence model missing. Run train_models.py first."
    )

if not os.path.exists(regression_path):
    raise FileNotFoundError(
        "GPA model missing. Run train_models.py first."
    )


persistence_model = joblib.load(
    classification_path
)

gpa_model = joblib.load(
    regression_path
)


def predict_student(student_data):

    data = student_data.model_dump()

    classification_features = [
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

    regression_features = [
        "first_term_gpa",
        "funding",
        "fast_track",
        "coop",
        "previous_education",
        "high_school_average",
        "math_score",
        "english_grade"
    ]

    classification_input = pd.DataFrame(
        [{
            key: data[key]
            for key in classification_features
        }]
    )

    regression_input = pd.DataFrame(
        [{
            key: data[key]
            for key in regression_features
        }]
    )

    persistence_prediction = int(
        persistence_model.predict(
            classification_input
        )[0]
    )

    probability = float(
        persistence_model.predict_proba(
            classification_input
        )[0][1]
    )

    predicted_gpa = float(
        gpa_model.predict(
            regression_input
        )[0]
    )

    predicted_gpa = float(
        np.clip(predicted_gpa, 0, 4.5)
    )

    if persistence_prediction == 1:
        message = "The model predicts first-year persistence."
    else:
        message = "The model predicts a risk of not persisting."

    return {
        "persistence_prediction": persistence_prediction,
        "persistence_probability": round(probability, 4),
        "predicted_second_term_gpa": round(predicted_gpa, 2),
        "message": message
    }
