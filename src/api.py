import re
import sqlite3

from flask import Flask, jsonify, request, render_template

from src.db import DB_PATH, get_connection, init_db, seed_demo_data
from src.appointments import (
    AppointmentError,
    book_appointment,
    cancel_appointment,
    complete_appointment,
)


def create_app(test_config=None):
    app = Flask(__name__)

    app.config["DATABASE"] = str(DB_PATH)

    if test_config:
        app.config.update(test_config)

    if app.config.get("INIT_DB", True):
        init_db(app.config["DATABASE"])
        seed_demo_data(app.config["DATABASE"])

    @app.get("/")
    def index():
        return render_template("index.html")

    @app.get("/api")
    def api_status():
        return jsonify({
            "system": "Clinic Appointment Booking",
            "message": "Appointment booking API is running."
        })

    @app.get("/patients")
    def patients():
        connection = get_connection(app.config["DATABASE"])
        try:
            rows = connection.execute(
                "SELECT * FROM patients ORDER BY full_name"
            ).fetchall()
            return jsonify([dict(row) for row in rows])
        finally:
            connection.close()

    @app.post("/patients")
    def create_patient():
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({"error": "Request body must be valid JSON."}), 400

        full_name = str(data.get("full_name", "")).strip()
        phone = str(data.get("phone", "")).strip()

        if len(full_name) < 3 or len(full_name) > 100:
            return jsonify({
                "error": "Введіть ім’я та прізвище (від 3 до 100 символів)."
            }), 400

        if len(full_name.split()) < 2:
            return jsonify({
                "error": "Вкажіть і ім’я, і прізвище."
            }), 400

        if not re.fullmatch(r"\+?[0-9()\-\s]{7,20}", phone):
            return jsonify({
                "error": "Введіть коректний номер телефону."
            }), 400

        if sum(character.isdigit() for character in phone) < 7:
            return jsonify({
                "error": "Номер телефону має містити щонайменше 7 цифр."
            }), 400

        connection = get_connection(app.config["DATABASE"])

        try:
            cursor = connection.execute(
                """
                INSERT INTO patients (full_name, phone)
                VALUES (?, ?)
                """,
                (full_name, phone),
            )
            connection.commit()

            patient = connection.execute(
                "SELECT * FROM patients WHERE id = ?",
                (cursor.lastrowid,),
            ).fetchone()

            return jsonify({
                "message": "Пацієнта успішно зареєстровано.",
                "patient": dict(patient)
            }), 201

        except sqlite3.IntegrityError:
            connection.rollback()
            return jsonify({
                "error": "Пацієнт із таким номером телефону вже зареєстрований."
            }), 409

        finally:
            connection.close()

    @app.get("/doctors")
    def doctors():
        connection = get_connection(app.config["DATABASE"])
        try:
            rows = connection.execute(
                "SELECT * FROM doctors ORDER BY full_name"
            ).fetchall()
            return jsonify([dict(row) for row in rows])
        finally:
            connection.close()

    @app.get("/appointments")
    def appointments():
        connection = get_connection(app.config["DATABASE"])
        try:
            rows = connection.execute(
                "SELECT * FROM appointments ORDER BY appointment_datetime"
            ).fetchall()
            return jsonify([dict(row) for row in rows])
        finally:
            connection.close()

    @app.post("/appointments")
    def create_appointment():
        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({"error": "Request body must be valid JSON."}), 400

        required_fields = [
            "patient_id",
            "doctor_id",
            "appointment_datetime"
        ]

        if not all(field in data for field in required_fields):
            return jsonify({
                "error": "patient_id, doctor_id and appointment_datetime are required."
            }), 400

        try:
            appointment = book_appointment(
                patient_id=data["patient_id"],
                doctor_id=data["doctor_id"],
                appointment_datetime=data["appointment_datetime"],
                db_path=app.config["DATABASE"],
            )

            return jsonify({
                "message": "Appointment successfully booked.",
                "appointment": appointment
            }), 201

        except AppointmentError as error:
            status_code = 400

            if error.__class__.__name__ == "NotFoundError":
                status_code = 404
            elif error.__class__.__name__ == "SlotUnavailableError":
                status_code = 409
            elif error.__class__.__name__ == "PermissionError":
                status_code = 403

            return jsonify({"error": str(error)}), status_code

    @app.post("/appointments/<int:appointment_id>/cancel")
    def cancel(appointment_id):
        data = request.get_json(silent=True)

        if not isinstance(data, dict) or "patient_id" not in data:
            return jsonify({"error": "patient_id is required."}), 400

        try:
            appointment = cancel_appointment(
                appointment_id=appointment_id,
                patient_id=data["patient_id"],
                db_path=app.config["DATABASE"],
            )

            return jsonify({
                "message": "Appointment successfully cancelled.",
                "appointment": appointment
            })

        except AppointmentError as error:
            status_code = 400

            if error.__class__.__name__ == "NotFoundError":
                status_code = 404
            elif error.__class__.__name__ == "PermissionError":
                status_code = 403

            return jsonify({"error": str(error)}), status_code

    @app.post("/appointments/<int:appointment_id>/complete")
    def complete(appointment_id):
        try:
            appointment = complete_appointment(
                appointment_id=appointment_id,
                db_path=app.config["DATABASE"],
            )

            return jsonify({
                "message": "Appointment successfully completed.",
                "appointment": appointment
            })

        except AppointmentError as error:
            status_code = (
                404 if error.__class__.__name__ == "NotFoundError" else 400
            )
            return jsonify({"error": str(error)}), status_code

    @app.get("/notifications")
    def notifications():
        connection = get_connection(app.config["DATABASE"])
        try:
            rows = connection.execute(
                "SELECT * FROM notifications ORDER BY created_at, id"
            ).fetchall()
            return jsonify([dict(row) for row in rows])
        finally:
            connection.close()

    return app


app = create_app()


if __name__ == "__main__":
    app.run(debug=True)
