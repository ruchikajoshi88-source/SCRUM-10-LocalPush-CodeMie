from enum import Enum
from pathlib import Path
from fastapi import FastAPI
from fastapi.responses import FileResponse
from pydantic import BaseModel, ConfigDict, Field

app = FastAPI(title="SCRUM-10 BMI & Daily Calorie Estimator")
BASE_DIR = Path(__file__).resolve().parent.parent


class ActivityLevel(str, Enum):
    sedentary = "sedentary"
    moderate = "moderate"
    active = "active"


MULTIPLIERS = {
    ActivityLevel.sedentary: 1.2,
    ActivityLevel.moderate: 1.55,
    ActivityLevel.active: 1.725,
}


class HealthMetricsRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    height_cm: float = Field(..., ge=50, le=250)
    weight_kg: float = Field(..., ge=20, le=300)
    age: int = Field(..., ge=10, le=120)
    activity_level: ActivityLevel


class HealthMetricsResponse(BaseModel):
    bmi: float
    bmi_category: str
    daily_calories: int


def classify_bmi(rounded_bmi: float) -> str:
    if rounded_bmi < 18.5:
        return "Underweight"
    if rounded_bmi <= 24.9:
        return "Normal weight"
    if rounded_bmi <= 29.9:
        return "Overweight"
    return "Obese"


@app.get("/")
def serve_ui() -> FileResponse:
    return FileResponse(BASE_DIR / "static" / "index.html")


@app.post("/api/health-metrics", response_model=HealthMetricsResponse)
def calculate_health_metrics(payload: HealthMetricsRequest) -> HealthMetricsResponse:
    raw_bmi = payload.weight_kg / ((payload.height_cm / 100.0) ** 2)
    bmi = round(raw_bmi, 1)
    bmi_category = classify_bmi(bmi)
    bmr = (10.0 * payload.weight_kg) + (6.25 * payload.height_cm) - (5.0 * payload.age) + 5.0
    daily_calories = int(round(bmr * MULTIPLIERS[payload.activity_level]))
    return HealthMetricsResponse(
        bmi=bmi,
        bmi_category=bmi_category,
        daily_calories=daily_calories,
    )
