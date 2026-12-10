
# Student Success Intelligence System (SSIS)

## COMP258 – Neural Networks Group Project

### Overview

The Student Success Intelligence System is a full-stack intelligent application that uses neural networks to predict student persistence and academic performance.

The application provides:
- First-year persistence classification.
- Second-term GPA regression.
- A React-based dashboard.
- A FastAPI REST backend.
- SQLite prediction storage.
- OpenAI-powered prediction explanations.

### Technologies

- Python
- Scikit-learn
- Pandas
- NumPy
- FastAPI
- SQLite
- SQLAlchemy
- React
- Vite
- Axios
- OpenAI API

### Installation

#### Backend

1. Navigate to the backend directory.

2. Create and activate a virtual environment.

3. Install dependencies:

   pip install -r requirements.txt

4. Place Student data.csv inside backend/data/.

5. Train the neural networks:

   python train_models.py

6. Start the API:

   uvicorn main:app --reload

#### Frontend

1. Navigate to the frontend directory.

2. Install dependencies:

   npm install

3. Start the frontend:

   npm run dev

### Accessing the Application

Frontend:
http://localhost:5173

Backend:
http://localhost:8000

API Documentation:
http://localhost:8000/docs

### Model Training

The training program generates:

- persistence_model.joblib
- gpa_model.joblib
- evaluation_results.json

### Database

SQLite stores prediction records in:

student_success.db

### Generative AI

Configure OPENAI_API_KEY in the backend .env file.

The application can also run without an API key using its built-in explanation fallback.

### Important

Predictions are estimates and should not be used as the sole basis for academic decisions.
