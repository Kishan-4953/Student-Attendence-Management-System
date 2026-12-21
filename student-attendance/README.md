<<<<<<< HEAD
# Student Attendance Management System
Add/delete students, mark daily attendance, view attendance percentage.

**Stack:** HTML, CSS, Python Flask, MySQL, GitHub, Jenkins, Docker

## Run
    docker compose up -d --build
Open http://localhost:5000 (demo login: admin / admin123). Stop with `docker compose down`.

## Test
    docker compose run --rm --no-deps web python -m unittest -v

## CI/CD
Jenkins reads `Jenkinsfile`: Checkout, Build, Test, Deploy.

## Settings (environment variables)
DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME, DB_SSL_CA, SECRET_KEY, ADMIN_USER, ADMIN_PASSWORD

## Team
Add 5 names and each member's contribution.
=======
# Student-Attendence-Management-System
>>>>>>> b7be6b983c88c08af2539ee7ae5063c04ff8b278
