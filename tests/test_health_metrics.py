from pathlib import Path
import pytest
from fastapi.testclient import TestClient
from app.main import app, classify_bmi

client = TestClient(app)


def test_happy_path_moderate():
    res = client.post(
        "/api/health-metrics",
        json={"height_cm": 170, "weight_kg": 65, "age": 30, "activity_level": "moderate"},
    )
    assert res.status_code == 200
    assert res.json() == {"bmi": 22.5, "bmi_category": "Normal weight", "daily_calories": 2430}


@pytest.mark.parametrize(
    "activity,expected_calories",
    [
        ("sedentary", 1881),
        ("moderate", 2430),
        ("active", 2704),
    ],
)
def test_activity_multipliers(activity, expected_calories):
    res = client.post(
        "/api/health-metrics",
        json={"height_cm": 170, "weight_kg": 65, "age": 30, "activity_level": activity},
    )
    assert res.status_code == 200
    assert res.json()["daily_calories"] == expected_calories


@pytest.mark.parametrize(
    "bmi_val,expected_cat",
    [
        (18.4, "Underweight"),
        (18.5, "Normal weight"),
        (24.9, "Normal weight"),
        (25.0, "Overweight"),
        (29.9, "Overweight"),
        (30.0, "Obese"),
    ],
)
def test_bmi_thresholds(bmi_val, expected_cat):
    assert classify_bmi(bmi_val) == expected_cat


def test_inclusive_valid_boundaries():
    res_min = client.post(
        "/api/health-metrics",
        json={"height_cm": 50, "weight_kg": 20, "age": 10, "activity_level": "sedentary"},
    )
    res_max = client.post(
        "/api/health-metrics",
        json={"height_cm": 250, "weight_kg": 300, "age": 120, "activity_level": "active"},
    )
    assert res_min.status_code == 200
    assert res_max.status_code == 200


@pytest.mark.parametrize(
    "bad_payload",
    [
        {"height_cm": 49.9, "weight_kg": 65, "age": 30, "activity_level": "moderate"},
        {"height_cm": 250.1, "weight_kg": 65, "age": 30, "activity_level": "moderate"},
        {"height_cm": 170, "weight_kg": 19.9, "age": 30, "activity_level": "moderate"},
        {"height_cm": 170, "weight_kg": 300.1, "age": 30, "activity_level": "moderate"},
        {"height_cm": 170, "weight_kg": 65, "age": 9, "activity_level": "moderate"},
        {"height_cm": 170, "weight_kg": 65, "age": 121, "activity_level": "moderate"},
        {"height_cm": 170, "weight_kg": 65, "age": 30, "activity_level": "MODERATE"},
        {"height_cm": 170, "weight_kg": 65, "age": 30, "activity_level": "moderate", "extra": 1},
    ],
)
def test_invalid_inputs_return_422(bad_payload):
    res = client.post("/api/health-metrics", json=bad_payload)
    assert res.status_code == 422


def test_ui_serves_and_reset_contract():
    res = client.get("/")
    assert res.status_code == 200
    html = res.text
    assert 'id="calculate-btn"' in html
    assert 'id="reset-btn"' in html
    assert "function resetUI()" in html
    assert "form.reset()" in html
