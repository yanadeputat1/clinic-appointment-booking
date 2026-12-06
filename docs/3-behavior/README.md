# Lab 3 — Behavior

## Sequence diagram: UC3 Book Appointment

```mermaid
sequenceDiagram
    actor Patient
    participant Web as Web App
    participant API
    participant DB as Database

    Patient->>Web: Select doctor and appointment date and time
    Web->>API: POST /appointments
    API->>DB: Check patient, doctor and time slot
    DB-->>API: Validation and availability result

    alt The time slot is already occupied
        API-->>Web: 409 Conflict, slot is unavailable
        Web-->>Patient: Show an error message
        Patient->>Web: Select another date and time
    else The time slot is available
        API->>DB: Create appointment with status Confirmed
        DB-->>API: Appointment saved
        API->>DB: Save booking notification with status Pending
        DB-->>API: Notification saved
        API-->>Web: 201 Created, appointment details
        Web-->>Patient: Show confirmed appointment details
    end
```

**How it follows the use case**

| Use case | In the diagram |
|---|---|
| Steps 1–3 | Patient selects a doctor and an appointment date and time through the Web App. |
| Step 4 | API checks whether the selected time slot is occupied. |
| Steps 5–6 | API creates the appointment with status Confirmed if the time slot is available. |
| Step 7 | API stores a booking notification with status Pending in the database. |
| Step 8 | Web App shows the confirmed appointment details to the patient. |
| Extension 4a | The first `alt` branch handles a time slot that is already occupied and returns an error. |

The prototype stores notification records in the database. It does not currently send SMS messages through an external provider.

## State machine: Appointment

```mermaid
stateDiagram-v2
    direction LR

    [*] --> Confirmed : create appointment

    Confirmed --> Cancelled : cancel [patient ID matches and current time is before appointment time] / create pending cancellation notification

    Confirmed --> Completed : complete [appointment time has passed]

    Cancelled --> [*]
    Completed --> [*]
```

The states are the values of the AppointmentStatus enumeration in the [class diagram](../2-structure/README.md).

- **Confirmed** — the appointment has been created and confirmed.
- **Cancelled** — the appointment has been cancelled by the patient before its scheduled time.
- **Completed** — the appointment has taken place and its status has been updated.

## State-event table

Every state meets every event. A cell says what happens: **→ State** (a transition), **reject** (the request is rejected and the state does not change), **ignore** (nothing changes) or **n/a** (the event cannot occur in this state).

| State / Event | cancel | complete | createNotification |
|---|---|---|---|
| **Confirmed** | → Cancelled, if the patient ID matches and the appointment has not started; otherwise reject | → Completed, if the appointment time has passed; otherwise reject | A Pending booking notification can be created |
| **Cancelled** | ignore | n/a | A Pending cancellation notification can be created; no booking reminder is sent |
| **Completed** | reject | ignore | No new appointment notification is required |

## Findings

| # | Cell | What the table showed | Decision |
|---|---|---|---|
| **F1** | Confirmed × cancel | A patient might try to cancel another patient's appointment or cancel after its scheduled time. | Added a guard to the cancellation transition: the patient ID must match and the current time must be before the appointment time. Otherwise, the request is rejected. |
| **F2** | Cancelled × createNotification | A cancelled appointment needs a cancellation notification, but must not receive a booking reminder. | The application stores a cancellation notification with status Pending and does not create booking reminders for cancelled appointments. |

## Tests that follow from the model

| Test | Events | Expected | Covers |
|---|---|---|---|
| TC1 | Create appointment → cancel before scheduled time | Appointment changes from Confirmed to Cancelled and a cancellation notification is stored with status Pending. | Main cancellation path |
| TC2 | Create appointment → cancel after scheduled time | The cancellation request is rejected. The appointment remains Confirmed until it is completed. | A reject condition in Confirmed × cancel |
| TC3 | Create appointment → complete before scheduled time | The completion request is rejected and the appointment remains Confirmed. | A reject condition in Confirmed × complete |
| TC4 | Create appointment → complete after scheduled time | Appointment changes from Confirmed to Completed. | Main completion path |
