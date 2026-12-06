from datetime import datetime, timedelta

import pytest

from src.api import create_app
from src.db import get_connection


@pytest.fixture
def client(tmp_path):
    """Creates a Flask test client with a separate temporary database."""
    db_path = tmp_path / "test_clinic.sqlite3"

    app = create_app({
        "TESTING": True,
        "DATABASE": str(db_path),
        "INIT_DB": True,
    })

    with app.test_client() as test_client:
        yield test_client


def future_appointment_time():
    """Returns an appointment time one day in the future."""
    return (datetime.now() + timedelta(days=1)).replace(
        second=0,
        microsecond=0,
    ).strftime("%Y-%m-%d %H:%M")


def test_successful_booking(client):
    response = client.post("/appointments", json={
        "patient_id": 1,
        "doctor_id": 1,
        "appointment_datetime": future_appointment_time(),
    })

    assert response.status_code == 201
    assert response.json["appointment"]["status"] == "Confirmed"


def test_duplicate_booking_is_rejected(client):
    appointment_time = future_appointment_time()

    first_response = client.post("/appointments", json={
        "patient_id": 1,
        "doctor_id": 1,
        "appointment_datetime": appointment_time,
    })

    second_response = client.post("/appointments", json={
        "patient_id": 2,
        "doctor_id": 1,
        "appointment_datetime": appointment_time,
    })

    assert first_response.status_code == 201
    assert second_response.status_code == 409
    assert "occupied" in second_response.json["error"].lower()


def test_nonexistent_patient_is_rejected(client):
    response = client.post("/appointments", json={
        "patient_id": 999,
        "doctor_id": 1,
        "appointment_datetime": future_appointment_time(),
    })

    assert response.status_code == 404


def test_patient_can_cancel_own_appointment(client):
    booking = client.post("/appointments", json={
        "patient_id": 1,
        "doctor_id": 1,
        "appointment_datetime": future_appointment_time(),
    })

    appointment_id = booking.json["appointment"]["id"]

    response = client.post(
        f"/appointments/{appointment_id}/cancel",
        json={"patient_id": 1},
    )

    assert response.status_code == 200
    assert response.json["appointment"]["status"] == "Cancelled"


def test_patient_cannot_cancel_another_patients_appointment(client):
    booking = client.post("/appointments", json={
        "patient_id": 1,
        "doctor_id": 1,
        "appointment_datetime": future_appointment_time(),
    })

    appointment_id = booking.json["appointment"]["id"]

    response = client.post(
        f"/appointments/{appointment_id}/cancel",
        json={"patient_id": 2},
    )

    assert response.status_code == 403


def test_past_appointment_is_rejected(client):
    past_time = (datetime.now() - timedelta(days=1)).strftime(
        "%Y-%m-%d %H:%M"
    )

    response = client.post("/appointments", json={
        "patient_id": 1,
        "doctor_id": 1,
        "appointment_datetime": past_time,
    })

    assert response.status_code == 400


def test_appointment_can_be_completed_after_its_time(client):
    connection = get_connection(client.application.config["DATABASE"])

    try:
        cursor = connection.execute(
            """
            INSERT INTO appointments
                (patient_id, doctor_id, appointment_datetime, status)
            VALUES (?, ?, ?, 'Confirmed')
            """,
            (
                1,
                1,
                (datetime.now() - timedelta(days=1)).strftime(
                    "%Y-%m-%d %H:%M"
                ),
            ),
        )
        appointment_id = cursor.lastrowid
        connection.commit()
    finally:
        connection.close()

    response = client.post(
        f"/appointments/{appointment_id}/complete"
    )

    assert response.status_code == 200
    assert response.json["appointment"]["status"] == "Completed"


def test_appointment_cannot_be_completed_early(client):
    booking = client.post("/appointments", json={
        "patient_id": 1,
        "doctor_id": 1,
        "appointment_datetime": future_appointment_time(),
    })

    appointment_id = booking.json["appointment"]["id"]

    response = client.post(
        f"/appointments/{appointment_id}/complete"
    )

    assert response.status_code == 400
    assert "before" in response.json["error"].lower()


def test_booking_creates_pending_notification(client):
    booking = client.post("/appointments", json={
        "patient_id": 1,
        "doctor_id": 1,
        "appointment_datetime": future_appointment_time(),
    })

    assert booking.status_code == 201

    response = client.get("/notifications")

    assert response.status_code == 200
    assert len(response.json) == 1
    assert response.json[0]["status"] == "Pending"
    assert "Appointment confirmed" in response.json[0]["message"]
