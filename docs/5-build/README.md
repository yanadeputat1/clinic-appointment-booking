# Lab 5 — Build and implementation

## 1. Project overview

**Project:** Clinic Appointment Booking

The project is a web-based prototype of a clinic appointment booking system. Patients can register their details, view doctors, book appointments and cancel their own appointments. The application validates requests, prevents double booking and stores appointment information in an SQLite database.

The application is implemented using Python, Flask, SQLite, HTML, CSS and JavaScript.

## 2. Technologies

| Technology | Purpose |
|---|---|
| Python 3.13 | Application logic |
| Flask | Web application and REST API |
| SQLite | Data storage |
| HTML | Web page structure |
| CSS | Web page styling |
| JavaScript | User interface interactions and API requests |
| pytest | Automated testing |
| curl | Manual API testing |

## 3. Project structure

```text
starter/
├── docs/
│   ├── 1-requirements/
│   ├── 2-structure/
│   ├── 3-behavior/
│   ├── 4-architecture/
│   └── 5-build/
│       ├── README.md
│       └── screenshots/
├── src/
│   ├── __init__.py
│   ├── db.py
│   ├── appointments.py
│   ├── api.py
│   ├── templates/
│   │   └── index.html
│   └── static/
│       ├── css/
│       │   └── style.css
│       └── js/
│           └── app.js
├── tests/
│   ├── README.md
│   └── test_appointments.py
├── requirements.txt
└── README.md
```

The local SQLite database is generated in the `data/` directory when the application is initialized. It is not included in the Git repository.

## 4. Database

The application uses SQLite. The database contains four tables:

- `patients` — patient information;
- `doctors` — doctor information and specialties;
- `appointments` — appointment dates, times and statuses;
- `notifications` — stored notification messages.

Appointment statuses:

- `Confirmed`;
- `Cancelled`;
- `Completed`.

A unique partial index prevents a doctor from having two confirmed appointments at the same date and time.

## 5. Implemented functionality

- Display the list of doctors and their specialties.
- Register a new patient.
- Display registered patients.
- Book an appointment with a selected doctor.
- View the appointment list.
- Cancel an appointment belonging to the selected patient.
- Complete an appointment after its scheduled time.
- Prevent double booking of a doctor's time slot.
- Validate appointment dates and times.
- Store notification messages in the database.

The prototype does not implement password-based authentication or a real doctor availability calendar. The patient is selected from the patient list in the demonstration interface.

## 6. API endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Display the web interface |
| GET | `/api` | Check API status |
| GET | `/patients` | Get the list of patients |
| POST | `/patients` | Register a new patient |
| GET | `/doctors` | Get the list of doctors |
| GET | `/appointments` | Get all appointments |
| POST | `/appointments` | Create an appointment |
| POST | `/appointments/<id>/cancel` | Cancel an appointment |
| POST | `/appointments/<id>/complete` | Complete an appointment |
| GET | `/notifications` | Get stored notifications |

### Example: booking an appointment

Request:

```json
{
  "patient_id": 1,
  "doctor_id": 1,
  "appointment_datetime": "2027-01-15 10:00"
}
```

A successful request returns HTTP status `201 Created` and the created appointment with status `Confirmed`.

## 7. Business rules

**BR-1.** A doctor cannot have more than one confirmed appointment in the same time slot. This rule is enforced by a unique partial index in the database.

**BR-2.** A patient can cancel only their own appointment and only before the appointment takes place. The application checks the patient ID, appointment status and scheduled time.

## 8. Notifications

When an appointment is booked or cancelled, the application stores a notification in the `notifications` table with status `Pending`.

The prototype does not connect to a real SMS provider. Actual SMS delivery is not implemented. The SMS Service is an external system in the planned architecture.

## 9. Automated testing

Automated tests are implemented using pytest.

Command:

```bash
python -m pytest -v
```

Latest test result:

**9 passed in 0.23s**

The tests cover:

1. Successful appointment booking.
2. Rejection of duplicate bookings.
3. Rejection of a nonexistent patient.
4. Successful cancellation of the patient's own appointment.
5. Rejection of cancellation of another patient's appointment.
6. Rejection of appointments in the past.
7. Successful completion of an appointment after its scheduled time.
8. Rejection of early appointment completion.
9. Creation of a pending notification after booking.

## 10. Running the application

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Initialize the database and add demonstration data:

```bash
python -m src.db
```

Run the application:

```bash
python -m src.api
```

Open the application in a browser:

`http://127.0.0.1:5000/`

## 11. Manual testing

The API and web interface were manually tested.

The following operations were checked:

- Opening the web interface.
- Loading the list of doctors and patients.
- Registering a new patient.
- Creating an appointment.
- Displaying the appointment in the appointment list.
- Rejecting a duplicate booking for the same doctor and time.
- Cancelling an appointment.
- Displaying the updated appointment status.

The database also stores pending notification records for booking and cancellation events.

## 12. Screenshots

Screenshots of manual API testing and the web interface are stored in the `screenshots/` directory.

They demonstrate the application interface, appointment operations and stored notification information.

## 13. Conclusion

The Clinic Appointment Booking prototype was implemented using Flask and SQLite, with a web interface built using HTML, CSS and JavaScript.

The application supports patient registration, appointment booking, cancellation and completion. It validates input data, prevents double booking and stores notification messages.

All 9 automated tests passed. The main operations were also checked manually through the web interface and API.
