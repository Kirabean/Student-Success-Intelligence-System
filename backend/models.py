
from sqlalchemy import Column, Integer, Float, String, DateTime
from sqlalchemy.sql import func

from database import Base


class StudentPrediction(Base):
    __tablename__ = "student_predictions"

    id = Column(Integer, primary_key=True, index=True)

    first_term_gpa = Column(Float, nullable=False)
    second_term_gpa = Column(Float, nullable=True)

    funding = Column(Integer, nullable=False)
    fast_track = Column(Integer, nullable=False)
    coop = Column(Integer, nullable=False)
    previous_education = Column(Integer, nullable=False)

    high_school_average = Column(Float, nullable=True)
    math_score = Column(Float, nullable=True)
    english_grade = Column(Integer, nullable=False)

    persistence_probability = Column(Float, nullable=False)
    persistence_prediction = Column(Integer, nullable=False)

    predicted_second_term_gpa = Column(Float, nullable=True)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
