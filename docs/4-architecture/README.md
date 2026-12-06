# Lab 4 — Architecture

The architecture is described using the C4 model. The Structurizr DSL model is stored in [workspace.dsl](workspace.dsl). Both diagrams are views exported from this model.

The architecture describes the target system. The current prototype implements patient registration, viewing doctors, appointment booking and cancellation. Doctor schedule management and SMS delivery are planned features.

## System context view

![System context view](context.svg)

The Clinic Appointment Booking system allows patients to register, view doctors, book appointments and cancel their own appointments. Doctors are included as users who will be able to view their schedules and manage availability in the planned system.

The SMS Service is an external system planned for delivering appointment notifications. The current prototype does not connect to an SMS provider. Instead, it stores notification records in the database with the status `Pending`.

## Container view

![Container view](containers.svg)

| Container | Technology | What it is responsible for |
|---|---|---|
| **Web App** | HTML, CSS, JavaScript; browser | Provides the interface for patient registration, appointment booking and appointment management. |
| **API** | Python / Flask | Processes requests, validates data, applies booking and cancellation rules, manages appointments and stores notification records. |
| **Database** | SQLite | Stores patients, doctors, appointments and notification records. |

### External system

| System | Purpose | Current status |
|---|---|---|
| **SMS Service** | Delivers booking and cancellation notifications to patients. | Planned integration; the prototype only stores notifications with status `Pending`. |

## ADR-001 — Enforce booking rules in the API and database

**Status:** accepted

**Context.** During UC3 Book Appointment, the system must check whether a doctor's selected time slot is available before creating an appointment. Business rule BR-1 states that a doctor cannot have more than one confirmed appointment in the same time slot. Two patients could try to book the same slot at nearly the same time, so an API check alone may not be sufficient.

**Decision.** The API validates booking requests, while the database enforces a unique partial index on the doctor's ID and appointment date and time for appointments with status `Confirmed`.

**Consequences.**

- ✓ The system reduces the risk of double booking, including when two requests arrive almost simultaneously.
- ✓ Business rules are handled centrally by the API.
- ✗ The database requires an additional index and careful schema maintenance.
- ✗ The API must handle database constraint errors and return a clear message when a time slot has already been booked.

**Alternatives that were rejected.** Checking availability only in the Web App was rejected because users could bypass the interface. Checking availability only in the API was also rejected because two simultaneous requests could both pass the check before either appointment is saved. Moving all booking logic into the database was rejected because it would make application logic harder to maintain.
