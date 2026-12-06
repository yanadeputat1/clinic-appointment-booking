# Lab 2 — Structure and data

## Class diagram (domain model)

```mermaid
classDiagram
    direction LR

    class Patient {
        +int id
        +string fullName
        +string phone
    }

    class Doctor {
        +int id
        +string fullName
        +string specialty
    }

    class Appointment {
        +int id
        +datetime appointmentDateTime
        +AppointmentStatus status
    }

    class AppointmentStatus {
        <<enumeration>>
        Confirmed
        Cancelled
        Completed
    }

    Patient "1" -- "0..*" Appointment : books
    Doctor "1" -- "0..*" Appointment : receives
    Appointment ..> AppointmentStatus : has
```

**How to read it**

- A patient can have zero or many appointments; each appointment belongs to exactly one patient.
- A doctor can receive zero or many appointments; each appointment is assigned to exactly one doctor.
- Each appointment has exactly one status: Confirmed, Cancelled or Completed.

**A rule that the diagram cannot show**

A doctor cannot have more than one confirmed appointment at the same date and time. A patient can cancel only their own appointment and only before the appointment takes place. These rules are enforced by the application and database constraints.

## ERD

```mermaid
erDiagram
    patients ||--o{ appointments : books
    doctors ||--o{ appointments : receives

    patients {
        integer id PK
        text full_name
        text phone
    }

    doctors {
        integer id PK
        text full_name
        text specialty
    }

    appointments {
        integer id PK
        integer patient_id FK
        integer doctor_id FK
        datetime appointment_datetime
        text status
        datetime created_at
    }
```

## From the class diagram to the ERD

| In the class diagram | In the ERD | Rule used |
|---|---|---|
| class `Patient` | table `patients` | A class becomes a table; its name is plural and lower-case. |
| class `Doctor` | table `doctors` | A class becomes a table; its name is plural and lower-case. |
| class `Appointment` | table `appointments` | A class becomes a table; its name is plural and lower-case. |
| `Patient "1" -- "0..*" Appointment` | `appointments.patient_id` FK | In a one-to-many relationship, the foreign key is on the many side. |
| `Doctor "1" -- "0..*" Appointment` | `appointments.doctor_id` FK | In a one-to-many relationship, the foreign key is on the many side. |
| `AppointmentStatus` enumeration | `appointments.status` text column | An enumeration is stored as text with a CHECK constraint allowing only Confirmed, Cancelled or Completed. |

## Additional database table

The implementation also contains a `notifications` table. It is a technical table used to store notification messages related to appointments.

| Column | Purpose |
|---|---|
| `id` | Primary key |
| `appointment_id` | Foreign key referencing an appointment |
| `message` | Notification message |
| `status` | Notification status: Pending, Sent or Failed |
| `created_at` | Date and time when the notification was created |

The `notifications` table is an implementation detail and is not included in the main domain class diagram. It supports the notification functionality without changing the main relationships between patients, doctors and appointments.

## Rules that the ERD cannot express — and where they are enforced

- A doctor cannot have two confirmed appointments at the same date and time. This is enforced by a unique partial database index on `doctor_id` and `appointment_datetime` for appointments with status `Confirmed`. The application also checks availability before booking.
- A patient can cancel only their own appointment and only before its scheduled date and time. The application compares the patient ID supplied in the request with the patient ID associated with the appointment, and checks its status and scheduled time. The prototype does not implement password-based authentication.
