const doctorsList = document.getElementById("doctors-list");
const patientSelect = document.getElementById("patient-select");
const doctorSelect = document.getElementById("doctor-select");
const appointmentDate = document.getElementById("appointment-date");
const bookingForm = document.getElementById("booking-form");
const bookingMessage = document.getElementById("booking-message");
const registrationMessage = document.getElementById("registration-message");
const newPatientName = document.getElementById("new-patient-name");
const newPatientPhone = document.getElementById("new-patient-phone");
const registerPatientButton = document.getElementById("register-patient-button");
const appointmentsPatient = document.getElementById("appointments-patient");
const appointmentsList = document.getElementById("appointments-list");

function showMessage(element, message, type) {
    element.textContent = message;
    element.className = `form-message ${type}`;
}

async function apiRequest(url, options = {}) {
    const response = await fetch(url, {
        headers: {
            "Content-Type": "application/json",
            ...(options.headers || {})
        },
        ...options
    });

    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.error || "Сталася помилка. Спробуйте ще раз.");
    }

    return data;
}

function createOption(value, text) {
    const option = document.createElement("option");
    option.value = value;
    option.textContent = text;
    return option;
}

async function loadPatients(selectedPatientId = "") {
    const patients = await apiRequest("/patients");

    patientSelect.replaceChildren(
        createOption("", "Оберіть пацієнта")
    );

    appointmentsPatient.replaceChildren(
        createOption("", "Оберіть пацієнта")
    );

    patients.forEach(patient => {
        const label = `${patient.full_name} — ${patient.phone}`;

        patientSelect.appendChild(
            createOption(patient.id, label)
        );

        appointmentsPatient.appendChild(
            createOption(patient.id, label)
        );
    });

    if (selectedPatientId) {
        patientSelect.value = String(selectedPatientId);
        appointmentsPatient.value = String(selectedPatientId);
    }
}

async function registerPatient() {
    const fullName = newPatientName.value.trim();
    const phone = newPatientPhone.value.trim();

    if (!fullName || !phone) {
        showMessage(
            registrationMessage,
            "Заповніть ім’я, прізвище та номер телефону.",
            "error"
        );
        return;
    }

    registerPatientButton.disabled = true;

    try {
        const result = await apiRequest("/patients", {
            method: "POST",
            body: JSON.stringify({
                full_name: fullName,
                phone: phone
            })
        });

        await loadPatients(result.patient.id);

        newPatientName.value = "";
        newPatientPhone.value = "";

        showMessage(
            registrationMessage,
            "Реєстрація успішна! Тепер ви вибрані як пацієнт.",
            "success"
        );
    } catch (error) {
        showMessage(registrationMessage, error.message, "error");
    } finally {
        registerPatientButton.disabled = false;
    }
}

async function loadDoctors() {
    const doctors = await apiRequest("/doctors");

    doctorSelect.replaceChildren(
        createOption("", "Оберіть лікаря")
    );

    doctorsList.replaceChildren();

    doctors.forEach(doctor => {
        doctorSelect.appendChild(
            createOption(doctor.id, `${doctor.full_name} — ${doctor.specialty}`)
        );

        const card = document.createElement("article");
        card.className = "doctor-card";

        const avatar = document.createElement("div");
        avatar.className = "doctor-avatar";
        avatar.textContent = doctor.full_name
            .split(" ")
            .map(part => part[0])
            .slice(0, 2)
            .join("");

        const info = document.createElement("div");

        const name = document.createElement("h3");
        name.textContent = doctor.full_name;

        const specialty = document.createElement("p");
        specialty.textContent = doctor.specialty;

        info.append(name, specialty);
        card.append(avatar, info);

        card.addEventListener("click", () => {
            doctorSelect.value = doctor.id;
            document.getElementById("booking").scrollIntoView({
                behavior: "smooth"
            });
        });

        card.style.cursor = "pointer";
        card.title = "Натисніть, щоб обрати цього лікаря";
        doctorsList.appendChild(card);
    });
}

async function loadAppointments() {
    const patientId = appointmentsPatient.value;

    if (!patientId) {
        appointmentsList.innerHTML =
            '<p class="empty-state">Оберіть пацієнта, щоб переглянути записи.</p>';
        return;
    }

    try {
        const appointments = await apiRequest("/appointments");
        const doctors = await apiRequest("/doctors");

        const selectedAppointments = appointments.filter(
            appointment => String(appointment.patient_id) === patientId
        );

        appointmentsList.replaceChildren();

        if (selectedAppointments.length === 0) {
            appointmentsList.innerHTML =
                '<p class="empty-state">У цього пацієнта поки немає записів.</p>';
            return;
        }

        selectedAppointments.forEach(appointment => {
            const doctor = doctors.find(
                item => item.id === appointment.doctor_id
            );

            const card = document.createElement("article");
            card.className = "appointment-card";

            const info = document.createElement("div");

            const title = document.createElement("h3");
            title.textContent = doctor
                ? doctor.full_name
                : `Лікар №${appointment.doctor_id}`;

            const date = document.createElement("p");
            date.textContent = `Дата та час: ${appointment.appointment_datetime}`;

            const status = document.createElement("span");
            status.className = "status";

            const statusNames = {
                Confirmed: "Підтверджено",
                Cancelled: "Скасовано",
                Completed: "Завершено"
            };

            status.textContent =
                statusNames[appointment.status] || appointment.status;

            if (appointment.status === "Cancelled") {
                status.classList.add("cancelled");
            } else if (appointment.status === "Completed") {
                status.classList.add("completed");
            }

            info.append(title, date);

            const meta = document.createElement("div");
            meta.className = "appointment-meta";
            meta.appendChild(status);

            if (appointment.status === "Confirmed") {
                const cancelButton = document.createElement("button");
                cancelButton.className = "cancel-button";
                cancelButton.type = "button";
                cancelButton.textContent = "Скасувати";

                cancelButton.addEventListener("click", async () => {
                    const confirmed = window.confirm(
                        "Ви дійсно хочете скасувати цей запис?"
                    );

                    if (!confirmed) {
                        return;
                    }

                    try {
                        await apiRequest(
                            `/appointments/${appointment.id}/cancel`,
                            {
                                method: "POST",
                                body: JSON.stringify({
                                    patient_id: Number(patientId)
                                })
                            }
                        );

                        await loadAppointments();
                        window.alert("Запис успішно скасовано.");
                    } catch (error) {
                        window.alert(error.message);
                    }
                });

                meta.appendChild(cancelButton);
            }

            card.append(info, meta);
            appointmentsList.appendChild(card);
        });
    } catch (error) {
        appointmentsList.textContent = error.message;
    }
}

bookingForm.addEventListener("submit", async event => {
    event.preventDefault();

    if (!patientSelect.value || !doctorSelect.value || !appointmentDate.value) {
        showMessage(
            bookingMessage,
            "Оберіть пацієнта, лікаря та дату й час прийому.",
            "error"
        );
        return;
    }

    const appointmentDateTime = appointmentDate.value.replace("T", " ");

    try {
        await apiRequest("/appointments", {
            method: "POST",
            body: JSON.stringify({
                patient_id: Number(patientSelect.value),
                doctor_id: Number(doctorSelect.value),
                appointment_datetime: appointmentDateTime
            })
        });

        showMessage(
            bookingMessage,
            "Запис успішно створено!",
            "success"
        );

        appointmentsPatient.value = patientSelect.value;
        await loadAppointments();

        appointmentDate.value = "";
        appointmentDate.min = getLocalDateTime();
    } catch (error) {
        showMessage(bookingMessage, error.message, "error");
    }
});

function getLocalDateTime() {
    const now = new Date();
    const localDate = new Date(
        now.getTime() - now.getTimezoneOffset() * 60000
    );

    return localDate.toISOString().slice(0, 16);
}

registerPatientButton.addEventListener("click", registerPatient);
appointmentsPatient.addEventListener("change", loadAppointments);

async function initializePage() {
    appointmentDate.min = getLocalDateTime();

    try {
        await Promise.all([
            loadPatients(),
            loadDoctors()
        ]);
    } catch (error) {
        doctorsList.textContent = error.message;
        showMessage(bookingMessage, error.message, "error");
    }
}

initializePage();
