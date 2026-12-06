# Clinic Appointment Booking

Clinic Appointment Booking is a web-based prototype for managing clinic appointments. Patients can register their details, view doctors, book appointments and cancel their own appointments. Doctors are represented in the system with their names and specialties.

The application validates appointment data, prevents a doctor from receiving two confirmed appointments at the same time, and stores notification requests in the database. The prototype uses Flask and SQLite and provides a simple web interface.

| | |
|---|---|
| **Author** | Депутат Яна Василівна, ІПЗ-23 |
| **Roles** | Patient, Doctor |
| **Main use case** | Book Appointment |
| **Entity with a life cycle** | Appointment: Confirmed → Cancelled or Completed |
| **External system** | SMS Service (planned integration) |

## Labs

| Lab | What is in it | Page |
|---|---|---|
| 1 — Requirements | use case diagram; the specification of one use case | [docs/1-requirements](docs/1-requirements/README.md) |
| 2 — Structure and data | class diagram; ERD; how one maps to the other | [docs/2-structure](docs/2-structure/README.md) |
| 3 — Behavior | sequence diagram; state machine and state-event table | [docs/3-behavior](docs/3-behavior/README.md) |
| 4 — Architecture | C4 model: system context and container views; one decision record | [docs/4-architecture](docs/4-architecture/README.md) |
| 5 — Build and check | implementation of the main use case and tests | [docs/5-build](docs/5-build/README.md) |

How AI was used: [docs/ai-log.md](docs/ai-log.md).

## Business rules

| # | Rule |
|---|---|
| BR-1 | A doctor cannot have more than one confirmed appointment in the same time slot. |
| BR-2 | A patient can cancel only their own appointment, and only before the appointment takes place. |
