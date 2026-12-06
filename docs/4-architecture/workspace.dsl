workspace "Clinic Appointment Booking" "A clinic appointment booking system with a Flask web application and a planned SMS integration." {

    model {
        patient = person "Patient" "Registers personal details, views doctors, books appointments and cancels their own appointments."
        doctor = person "Doctor" "Views the appointment schedule and manages available appointment times in the planned system."

        smsService = softwareSystem "SMS Service" "Planned external service for delivering appointment booking and cancellation notifications." "External"

        clinic = softwareSystem "Clinic Appointment Booking" "Allows patients to register, book and manage clinic appointments." {
            webApp = container "Web App" "Provides the browser interface for patient registration, appointment booking and appointment management." "HTML, CSS, JavaScript" "Browser"
            api = container "API" "Validates requests, applies booking and cancellation rules, manages appointments and stores notification records." "Python / Flask"
            database = container "Database" "Stores patients, doctors, appointments and notification records." "SQLite" "Database"
        }

        patient -> webApp "Registers and manages appointments" "HTTP"
        doctor -> webApp "Views and manages the schedule (planned functionality)" "HTTP"

        webApp -> api "Sends requests and receives responses" "JSON/HTTP"
        api -> database "Reads and writes application data" "SQL"
        api -> smsService "Will request delivery of appointment notifications (planned integration)" "HTTPS"
    }

    views {
        systemContext clinic "context" {
            include *
            autolayout tb
        }

        container clinic "containers" {
            include *
            autolayout tb
        }

        styles {
            element "Person" {
                shape Person
                background #08427b
                color #ffffff
            }
            element "Software System" {
                background #1168bd
                color #ffffff
            }
            element "External" {
                background #8a8a8a
                color #ffffff
            }
            element "Container" {
                background #438dd5
                color #ffffff
            }
            element "Database" {
                shape Cylinder
            }
            element "Browser" {
                shape WebBrowser
            }
        }
    }
}
