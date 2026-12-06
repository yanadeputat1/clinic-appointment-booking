from datetime import datetime

from src.db import DB_PATH, get_connection


DATETIME_FORMAT = "%Y-%m-%d %H:%M"


class AppointmentError(Exception):
    """Base exception for appointment operations."""


class NotFoundError(AppointmentError):
    """Raised when a patient, doctor or appointment does not exist."""


class ValidationError(AppointmentError):
    """Raised when appointment data is invalid."""


class SlotUnavailableError(AppointmentError):
    """Raised when the selected time slot is already occupied."""


class PermissionError(AppointmentError):
    """Raised when a patient tries to cancel another patient's appointment."""


def parse_datetime(value):
    """Validates and converts an appointment date and time."""
    try:
        appointment_time = datetime.strptime(value, DATETIME_FORMAT)
    except (TypeError, ValueError):
        raise ValidationError(
            "Date and time must have the format YYYY-MM-DD HH:MM."
        )

    if appointment_time <= datetime.now():
        raise ValidationError("Appointment time must be in the future.")

    return appointment_time


def save_notification(connection, appointment_id, message):
    """Stores a notification for later sending."""
    connection.execute(
        """
        INSERT INTO notifications (appointment_id, message, status)
        VALUES (?, ?, 'Pending')
        """,
        (appointment_id, message),
    )


def book_appointment(patient_id, doctor_id, appointment_datetime,
                     db_path=DB_PATH):
    """Books an appointment if the selected time slot is available."""
    parse_datetime(appointment_datetime)

    connection = get_connection(db_path)

    try:
        patient = connection.execute(
            "SELECT * FROM patients WHERE id = ?",
            (patient_id,),
        ).fetchone()

        if patient is None:
            raise NotFoundError("Patient not found.")

        doctor = connection.execute(
            "SELECT * FROM doctors WHERE id = ?",
            (doctor_id,),
        ).fetchone()

        if doctor is None:
            raise NotFoundError("Doctor not found.")

        try:
            cursor = connection.execute(
                """
                INSERT INTO appointments
                    (patient_id, doctor_id, appointment_datetime, status)
                VALUES (?, ?, ?, 'Confirmed')
                """,
                (patient_id, doctor_id, appointment_datetime),
            )
        except Exception as error:
            if "uq_confirmed_doctor_slot" in str(error):
                raise SlotUnavailableError(
                    "This doctor's time slot is already occupied."
                )
            if "UNIQUE constraint failed" in str(error):
                raise SlotUnavailableError(
                    "This doctor's time slot is already occupied."
                )
            raise

        appointment_id = cursor.lastrowid

        message = (
            f"Appointment confirmed with {doctor['full_name']} "
            f"on {appointment_datetime}."
        )

        save_notification(connection, appointment_id, message)
        connection.commit()

        return dict(
            connection.execute(
                "SELECT * FROM appointments WHERE id = ?",
                (appointment_id,),
            ).fetchone()
        )

    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def cancel_appointment(appointment_id, patient_id, db_path=DB_PATH):
    """Cancels only the patient's own appointment before its scheduled time."""
    connection = get_connection(db_path)

    try:
        appointment = connection.execute(
            "SELECT * FROM appointments WHERE id = ?",
            (appointment_id,),
        ).fetchone()

        if appointment is None:
            raise NotFoundError("Appointment not found.")

        if appointment["patient_id"] != patient_id:
            raise PermissionError(
                "A patient can cancel only their own appointment."
            )

        if appointment["status"] != "Confirmed":
            raise ValidationError(
                "Only confirmed appointments can be cancelled."
            )

        appointment_time = datetime.strptime(
            appointment["appointment_datetime"],
            DATETIME_FORMAT,
        )

        if datetime.now() >= appointment_time:
            raise ValidationError(
                "An appointment cannot be cancelled after it has started."
            )

        connection.execute(
            """
            UPDATE appointments
            SET status = 'Cancelled'
            WHERE id = ?
            """,
            (appointment_id,),
        )

        save_notification(
            connection,
            appointment_id,
            f"Appointment {appointment_id} has been cancelled.",
        )

        connection.commit()

        return dict(
            connection.execute(
                "SELECT * FROM appointments WHERE id = ?",
                (appointment_id,),
            ).fetchone()
        )

    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def complete_appointment(appointment_id, db_path=DB_PATH):
    """Marks a confirmed appointment as completed after its scheduled time."""
    connection = get_connection(db_path)

    try:
        appointment = connection.execute(
            "SELECT * FROM appointments WHERE id = ?",
            (appointment_id,),
        ).fetchone()

        if appointment is None:
            raise NotFoundError("Appointment not found.")

        if appointment["status"] != "Confirmed":
            raise ValidationError(
                "Only confirmed appointments can be completed."
            )

        appointment_time = datetime.strptime(
            appointment["appointment_datetime"],
            DATETIME_FORMAT,
        )

        if datetime.now() < appointment_time:
            raise ValidationError(
                "An appointment cannot be completed before its scheduled time."
            )

        connection.execute(
            """
            UPDATE appointments
            SET status = 'Completed'
            WHERE id = ?
            """,
            (appointment_id,),
        )

        connection.commit()

        return dict(
            connection.execute(
                "SELECT * FROM appointments WHERE id = ?",
                (appointment_id,),
            ).fetchone()
        )

    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()


def get_appointment(appointment_id, db_path=DB_PATH):
    """Returns an appointment by its ID."""
    connection = get_connection(db_path)

    try:
        appointment = connection.execute(
            "SELECT * FROM appointments WHERE id = ?",
            (appointment_id,),
        ).fetchone()

        if appointment is None:
            raise NotFoundError("Appointment not found.")

        return dict(appointment)
    finally:
        connection.close()


def get_appointments(db_path=DB_PATH):
    """Returns all appointments."""
    connection = get_connection(db_path)

    try:
        rows = connection.execute(
            "SELECT * FROM appointments ORDER BY appointment_datetime"
        ).fetchall()

        return [dict(row) for row in rows]
    finally:
        connection.close()
