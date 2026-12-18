from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from pathlib import Path
from functools import lru_cache


router = APIRouter(
    prefix="/heart-disease",
    tags=["Heart Disease Prediction"]
)


# ==================================================
# MODEL PATH
# ==================================================

BASE_DIR = Path(__file__).resolve().parents[2]

MODEL_PATH = (
    BASE_DIR
    / "models"
    / "heart_disease_model.pkl"
)


# ==================================================
# LAZY LOAD HEART DISEASE MODEL
# ==================================================

@lru_cache(maxsize=1)
def get_heart_disease_model():

    try:
        import joblib

        print("Loading Heart Disease Model...")

        model = joblib.load(MODEL_PATH)

        print("Heart Disease Model loaded successfully.")

        return model

    except Exception as e:

        print(
            "Heart disease model could not be loaded:",
            repr(e)
        )

        raise HTTPException(
            status_code=500,
            detail="Heart disease model is not available"
        )


# ==================================================
# REQUEST MODEL
# ==================================================

class HeartDiseaseRequest(BaseModel):

    age: float
    sex: float
    cp: float
    trestbps: float
    chol: float
    fbs: float
    restecg: float
    thalch: float
    exang: float
    oldpeak: float
    slope: float
    ca: float
    thal: float


# ==================================================
# HEART DISEASE PREDICTION
# ==================================================

@router.post("/predict")
def predict_heart_disease(data: HeartDiseaseRequest):

    try:

        # Load model only when prediction is requested

        model = get_heart_disease_model()

        import pandas as pd

        input_data = pd.DataFrame([{

            "age": data.age,
            "sex": data.sex,
            "cp": data.cp,
            "trestbps": data.trestbps,
            "chol": data.chol,
            "fbs": data.fbs,
            "restecg": data.restecg,
            "thalch": data.thalch,
            "exang": data.exang,
            "oldpeak": data.oldpeak,
            "slope": data.slope,
            "ca": data.ca,
            "thal": data.thal

        }])

        # Prediction

        prediction = model.predict(input_data)[0]

        # Probability

        probability = None

        if hasattr(model, "predict_proba"):

            probability = float(
                model.predict_proba(input_data)[0][1]
            )

        # Final response

        return {

            "prediction": int(prediction),

            "predicted_class": (
                "Heart disease predicted"
                if prediction == 1
                else "No heart disease predicted"
            ),

            "probability": probability,

            "notice": (
                "This is an educational ML prediction and "
                "not a medical diagnosis."
            )
        }

    except HTTPException:

        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Prediction failed: {str(e)}"
        )