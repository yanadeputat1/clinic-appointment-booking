# AI usage log

ChatGPT was used as an assistant during the preparation, modelling, implementation and testing of the Clinic Appointment Booking project. The proposed results were reviewed and adapted to the project scope.

## Lab 1 — Requirements

| | |
|---|---|
| **Tool** | ChatGPT |
| **What I asked** | I asked ChatGPT to help prepare the system description, identify actors and use cases, create a PlantUML use case diagram, and write the specification of the main use case for Clinic Appointment Booking. |
| **What I accepted** | I accepted the proposed actors, use cases, the Book Appointment scenario, and the structure of the specification. I checked the result against the Lab 1 checklist and the assignment requirements. |
| **What I rejected, and why** | I did not include online payment or medical record management because these functions are outside the selected system scope and are not necessary for booking clinic appointments. |

## Lab 2 — Structure and data

| | |
|---|---|
| **Tool** | ChatGPT |
| **What I asked** | I asked ChatGPT to help create a domain class diagram, an entity-relationship diagram (ERD), define the relationships between patients, doctors and appointments, and explain how the class diagram maps to database tables. |
| **What I accepted** | I accepted the Patient, Doctor and Appointment entities, their one-to-many relationships, and the AppointmentStatus enumeration. I also accepted the use of foreign keys and a unique partial index to prevent duplicate confirmed appointments. |
| **What I rejected, and why** | I did not add unnecessary entities such as payments and medical records because they are not required for the selected booking process. |

## Lab 3 — Behavior

| | |
|---|---|
| **Tool** | ChatGPT |
| **What I asked** | I asked ChatGPT to help create a sequence diagram for booking an appointment, an appointment state machine, and a state-event table. |
| **What I accepted** | I accepted the main booking sequence, the Confirmed, Cancelled and Completed states, and the cancellation conditions. I used the state-event table to identify cases that should be rejected or ignored. |
| **What I rejected, and why** | I did not treat a cancelled appointment as a completed appointment. I also rejected allowing cancellation by a different patient because this would violate business rule BR-2. |

## Lab 4 — Architecture

| | |
|---|---|
| **Tool** | ChatGPT |
| **What I asked** | I asked ChatGPT to help prepare a C4 architecture model using Structurizr DSL, create system context and container views, and write an architecture decision record (ADR). |
| **What I accepted** | I accepted the separation into Web App, API and Database containers, the external SMS Service, and the decision to enforce booking rules in both the API and database. |
| **What I rejected, and why** | I did not introduce additional application containers or infrastructure because they would make the architecture unnecessarily complex for this prototype. |

## Lab 5 — Build and implementation

| | |
|---|---|
| **Tool** | ChatGPT |
| **What I asked** | I asked ChatGPT to help implement the appointment booking logic in Python, create an SQLite database, develop Flask API endpoints, build a web interface, and prepare automated tests using pytest. |
| **What I accepted** | I accepted the database structure, appointment validation, duplicate booking protection, patient registration, cancellation logic, notification records and the HTML, CSS and JavaScript interface. I ran the application manually and executed the automated tests. |
| **What I rejected, and why** | I did not claim that SMS messages were actually delivered because the prototype only stores pending notification records and does not connect to a real SMS provider. I also kept authentication and a full doctor availability calendar outside the prototype scope. |

## Final note

ChatGPT suggestions were reviewed and tested during the work. The final diagrams, documentation and implementation were adapted to the selected project scope. The application was checked manually, and all 9 automated tests passed.
