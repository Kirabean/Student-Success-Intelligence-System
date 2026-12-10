
from pydantic import BaseModel, Field
from typing import Optional


class StudentInput(BaseModel):
    first_term_gpa: float = Field(ge=0, le=4.5)

    second_term_gpa: Optional[float] = Field(
        default=None,
        ge=0,
        le=4.5
    )

    funding: int = Field(ge=1, le=9)
    fast_track: int = Field(ge=1, le=2)
    coop: int = Field(ge=1, le=2)

    previous_education: int = Field(ge=0, le=2)

    high_school_average: Optional[float] = Field(
        default=None,
        ge=0,
        le=110
    )

    math_score: Optional[float] = Field(
        default=None,
        ge=0,
        le=50
    )

    english_grade: int = Field(ge=1, le=11)


class PredictionResponse(BaseModel):
    persistence_prediction: int
    persistence_probability: float
    predicted_second_term_gpa: float
    message: str


class ExplanationRequest(BaseModel):
    persistence_prediction: int
    persistence_probability: float
    predicted_second_term_gpa: float
