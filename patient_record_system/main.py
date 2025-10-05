from fastapi import FastAPI, Path, HTTPException, Query
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
import json
from pydantic import BaseModel, Field, computed_field
from typing import Optional, Annotated, Literal
from fastapi.middleware.cors import CORSMiddleware
import os

app = FastAPI(title="Patient Record System")

# Restrict CORS in production (for development, keep it open)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:8501", "http://localhost:8000"],  # Restrict to Streamlit and FastAPI origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files (HTML, JS, CSS)
app.mount("/static", StaticFiles(directory="static"), name="static")

# ---------------- Models ---------------- #

class Patient(BaseModel):
    id: Annotated[str, Field(..., title="Patient ID", example="P001")]
    name: Annotated[str, Field(..., title="Name", example="Rahul")]
    city: Annotated[str, Field(..., title="City", example="Delhi")]
    age: Annotated[int, Field(..., gt=0, le=120, example=25)]
    gender: Annotated[Literal['male', 'female', 'other'], Field(...)]
    height: Annotated[float, Field(..., gt=0, le=10.5, example=1.75)]
    weight: Annotated[float, Field(..., gt=0, le=200, example=70.5)]

    @computed_field
    @property
    def bmi(self) -> float:
        return round(self.weight / (self.height ** 2), 2)

    @computed_field
    @property
    def verdict(self) -> str:
        if self.bmi < 18.5:
            return "Underweight"
        elif self.bmi <= 24.9:
            return "Normal"
        elif self.bmi <= 29.9:
            return "Overweight"
        else:
            return "Obese"

class PatientUpdate(BaseModel):
    name: Optional[str] = None
    city: Optional[str] = None
    age: Optional[int] = None
    gender: Optional[Literal['male', 'female', 'other']] = None
    height: Optional[float] = None
    weight: Optional[float] = None

# ---------------- Utility Functions ---------------- #

def load_data():
    try:
        # Use singular filename `patient.json` for persistent storage so UI changes reflect there
        if not os.path.exists('patient.json'):
            with open('patient.json', 'w') as f:
                json.dump({}, f)
            return {}
        with open('patient.json', 'r') as f:
            return json.load(f)
    except json.JSONDecodeError:
        raise HTTPException(status_code=500, detail="Error reading patients data: Invalid JSON")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error reading patients data: {str(e)}")

def save_data(data):
    try:
        # Persist to patient.json
        with open('patient.json', 'w') as f:
            json.dump(data, f, indent=4)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error saving patients data: {str(e)}")

# ---------------- API Routes ---------------- #

@app.get("/")
def root():
    return {"message": "Patient Record System running successfully!"}

@app.get("/view")
def view_patients():
    return load_data()

@app.get("/view/{patient_id}")
def get_patient(patient_id: str):
    data = load_data()
    if patient_id not in data:
        raise HTTPException(status_code=404, detail="Patient ID not found")
    return data[patient_id]

@app.post("/create")
def create_patient(patient: Patient):
    data = load_data()
    if patient.id in data:
        raise HTTPException(status_code=400, detail="Patient ID already exists")
    # Persist patient data including computed BMI and verdict
    store = patient.model_dump(exclude={'id'})
    # computed properties available on the Pydantic model
    store['bmi'] = patient.bmi
    store['verdict'] = patient.verdict
    data[patient.id] = store
    save_data(data)
    return JSONResponse(status_code=201, content={"message": "Patient added successfully"})

@app.put("/edit/{patient_id}")
def update_patient(patient_id: str, patient: PatientUpdate):
    data = load_data()
    if patient_id not in data:
        raise HTTPException(status_code=404, detail="Patient ID not found")

    existing = data[patient_id]
    update_data = patient.model_dump(exclude_unset=True)
    existing.update(update_data)

    # Recalculate BMI and Verdict and persist both
    updated_patient = Patient(id=patient_id, **existing)
    store = updated_patient.model_dump(exclude={'id'})
    store['bmi'] = updated_patient.bmi
    store['verdict'] = updated_patient.verdict
    data[patient_id] = store
    save_data(data)
    return {"message": "Patient updated successfully"}

@app.delete("/delete/{patient_id}")
def delete_patient(patient_id: str):
    data = load_data()
    if patient_id not in data:
        raise HTTPException(status_code=404, detail="Patient ID not found")
    del data[patient_id]
    save_data(data)
    return {"message": "Patient deleted successfully"}