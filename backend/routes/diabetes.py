from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from pathlib import Path
from functools import lru_cache


router = APIRouter(
    prefix="/diabetes",
    tags=["Diabetes Prediction"]
)


# ==================================================
# MODEL PATHS
# ==================================================

BASE_DIR = Path(__file__).resolve().parents[2]

MODEL_PATH = (
    BASE_DIR
    / "models"
    / "diabetes_model.pkl"
)

SCALER_PATH = (
    BASE_DIR
    / "models"
    / "diabetes_scaler.pkl"
)


# ==================================================
# LAZY LOAD MODEL AND SCALER
# ==================================================

@lru_cache(maxsize=1)
def get_diabetes_resources():

    try:
        import joblib

        print("Loading Diabetes Model and Scaler...")

        model = joblib.load(MODEL_PATH)
        scaler = joblib.load(SCALER_PATH)

        print("Diabetes Model and Scaler loaded successfully.")

        return model, scaler

    except Exception as e:

        print(
            "Diabetes model/scaler could not be loaded:",
            repr(e)
        )

        raise HTTPException(
            status_code=500,
            detail="Diabetes model or scaler is not available"
        )


# ==================================================
# REQUEST MODEL
# ==================================================

class DiabetesRequest(BaseModel):

    Pregnancies: float
    Glucose: float
    BloodPressure: float
    SkinThickness: float
    Insulin: float
    BMI: float
    DiabetesPedigreeFunction: float
    Age: float


# ==================================================
# DIABETES PREDICTION
# ==================================================

@router.post("/predict")
def predict_diabetes(data: DiabetesRequest):

    try:

        # Load model and scaler only when prediction is requested

        model, scaler = get_diabetes_resources()

        import pandas as pd

        # ==================================================
        # CREATE INPUT DATAFRAME
        # ==================================================

        input_data = pd.DataFrame([{

            "Pregnancies": data.Pregnancies,
            "Glucose": data.Glucose,
            "BloodPressure": data.BloodPressure,
            "SkinThickness": data.SkinThickness,
            "Insulin": data.Insulin,
            "BMI": data.BMI,
            "DiabetesPedigreeFunction": data.DiabetesPedigreeFunction,
            "Age": data.Age

        }])

        # ==================================================
        # SCALE INPUT
        # ==================================================

        input_scaled = scaler.transform(input_data)

        # ==================================================
        # PREDICTION
        # ==================================================

        prediction = model.predict(input_scaled)[0]

        # ==================================================
        # PROBABILITY
        # ==================================================

        probability = None

        if hasattr(model, "predict_proba"):

            probability = float(
                model.predict_proba(input_scaled)[0][1]
            )

        # ==================================================
        # FINAL RESPONSE
        # ==================================================

        return {

            "prediction": int(prediction),

            "predicted_class": (
                "Diabetes predicted"
                if prediction == 1
                else "No diabetes predicted"
            ),

            "probability": probability,

            "notice": (
                "This is an educational ML prediction "
                "and not a medical diagnosis."
            )
        }

    except HTTPException:

        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Prediction failed: {str(e)}"
        )