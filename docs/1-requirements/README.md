# Lab 1 — Requirements

## Use case diagram

![Use case diagram](use-case-diagram.svg)

Source: [use-case-diagram.puml](use-case-diagram.puml)

| Actor | Kind | What they want from the system |
|---|---|---|
| **Patient** | primary, a person | find doctors, select an appointment time, book and cancel appointments |
| **Doctor** | primary, a person | view the appointment schedule and manage available appointment times |
| **SMS Service** | supporting, an external system | send SMS notifications to patients about booking and cancellation |

## Use case specification: UC3 Book Appointment

| Field | Content |
|---|---|
| **Primary actor** | Patient |
| **Level** | user goal |
| **Precondition** | The patient is registered in the system, and doctor information is stored in the database. |
| **Success guarantee** | A confirmed appointment is stored in the system with the selected doctor, patient, date and time. A confirmation notification is saved for later delivery. |

**Main success scenario**

1. Patient selects a doctor.
2. System shows the doctor's information.
3. Patient selects a future date and time.
4. System checks that the selected time slot is not occupied by another confirmed appointment.
5. Patient confirms the appointment.
6. System creates the appointment with the status **Confirmed**.
7. System saves a confirmation notification with the status **Pending**.
8. System shows the patient the confirmed appointment details.

**Extensions**

- **4a.** The selected time slot is already occupied: System informs the patient that the time is unavailable. The patient selects another date and time, and the use case continues at step 3.
- **7a.** The notification cannot be delivered because no SMS provider is connected: System keeps the confirmed appointment and stores the notification with the status Pending. The use case continues at step 8.

**Words used above**

- **Available appointment time** — a future date and time that does not have a confirmed appointment for the selected doctor.
- **Confirmed appointment** — an appointment successfully created by the system and assigned the status Confirmed.
- **Pending notification** — a notification stored in the database and awaiting delivery.
