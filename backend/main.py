
import os
import json

from fastapi import (
    FastAPI,
    Depends,
    HTTPException
)

from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy.orm import Session

from database import (
    get_db,
    create_database
)

from models import StudentPrediction

from schemas import (
    StudentInput,
    ExplanationRequest
)

from ml_service import predict_student

from ai_service import explain_prediction


app = FastAPI(
    title="Student Success Intelligence System",
    description=(
        "Neural network powered student success "
        "and academic performance prediction API."
    ),
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)


@app.on_event("startup")
def startup():

    create_database()


@app.get("/")
def home():

    return {
        "application": "Student Success Intelligence System",
        "status": "Running",
        "version": "1.0.0"
    }


@app.get("/api/health")
def health():

    return {
        "status": "healthy",
        "database": "SQLite",
        "machine_learning": "Loaded"
    }


@app.post("/api/predict")
def predict(
    student: StudentInput,
    db: Session = Depends(get_db)
):

    try:

        results = predict_student(student)

        record = StudentPrediction(
            first_term_gpa=student.first_term_gpa,
            second_term_gpa=student.second_term_gpa,

            funding=student.funding,
            fast_track=student.fast_track,
            coop=student.coop,

            previous_education=student.previous_education,

            high_school_average=student.high_school_average,
            math_score=student.math_score,
            english_grade=student.english_grade,

            persistence_probability=(
                results["persistence_probability"]
            ),

            persistence_prediction=(
                results["persistence_prediction"]
            ),

            predicted_second_term_gpa=(
                results["predicted_second_term_gpa"]
            )
        )

        db.add(record)
        db.commit()
        db.refresh(record)

        return {
            "record_id": record.id,
            **results
        }

    except Exception as error:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )


@app.post("/api/explain")
def explain(request: ExplanationRequest):

    if not 0 <= request.persistence_probability <= 1:
        raise HTTPException(
            status_code=400,
            detail="Probability must be between 0 and 1."
        )

    if request.persistence_prediction not in [0, 1]:
        raise HTTPException(
            status_code=400,
            detail="Prediction must be 0 or 1."
        )

    if not 0 <= request.predicted_second_term_gpa <= 4.5:
        raise HTTPException(
            status_code=400,
            detail="GPA must be between 0 and 4.5."
        )

    explanation = explain_prediction(
        request.persistence_prediction,
        request.persistence_probability,
        request.predicted_second_term_gpa
    )

    return {
        "explanation": explanation
    }


@app.get("/api/history")
def history(db: Session = Depends(get_db)):

    records = (
        db.query(StudentPrediction)
        .order_by(StudentPrediction.id.desc())
        .limit(100)
        .all()
    )

    return [
        {
            "id": record.id,

            "first_term_gpa": record.first_term_gpa,

            "predicted_second_term_gpa": (
                record.predicted_second_term_gpa
            ),

            "persistence_prediction": (
                record.persistence_prediction
            ),

            "persistence_probability": (
                record.persistence_probability
            ),

            "created_at": (
                record.created_at.isoformat()
                if record.created_at else None
            )
        }

        for record in records
    ]


@app.get("/api/analytics")
def analytics(db: Session = Depends(get_db)):

    total = db.query(StudentPrediction).count()

    persisted = (
        db.query(StudentPrediction)
        .filter(
            StudentPrediction.persistence_prediction == 1
        )
        .count()
    )

    at_risk = total - persisted

    average_gpa = (
        db.query(
            StudentPrediction.predicted_second_term_gpa
        )
        .filter(
            StudentPrediction.predicted_second_term_gpa.isnot(None)
        )
        .all()
    )

    average = (
        sum(row[0] for row in average_gpa) / len(average_gpa)
        if average_gpa else 0
    )

    return {
        "total_predictions": total,
        "predicted_persisted": persisted,
        "predicted_at_risk": at_risk,
        "average_predicted_gpa": round(average, 2)
    }


@app.get("/api/model-metrics")
def model_metrics():

    results_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)),
        "saved_models",
        "evaluation_results.json"
    )

    if not os.path.exists(results_path):

        raise HTTPException(
            status_code=404,
            detail="Model evaluation results not found."
        )

    with open(results_path, "r") as file:
        return json.load(file)
