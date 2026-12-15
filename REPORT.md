# Full-Stack Application Developer Report

## 1. Project Summary

I developed Aadukalam Sports Arena, a web-based sports court booking application using Python, Flask, SQLite, HTML, CSS and JavaScript. Users can register, log in, view available courts, check prices, book slots and cancel bookings.

**GitHub:** https://github.com/thilagavathim438-web/jrba-fullstack-412623149024

**Live Website:** https://jrba-fullstack-412623149024.onrender.com

## 2. Database Design

The application uses SQLite to store user and booking information. The database schema and seed files are used to create and populate the database.

**Evidence:**
- Insert the database ER diagram here.
- Insert the Task 1 Q3 SQL query result screenshot here.

## 3. Login and Security

The application includes user registration, login and logout functionality. Protected API routes require authentication. HttpOnly cookies help protect session information from JavaScript access. Booking prices are calculated on the server to prevent users from modifying prices through the browser.

**Evidence:**
- Insert 401 Unauthorized screenshot.
- Insert 403 Forbidden screenshot.
- Insert 409 Conflict screenshot.

## 4. Deployment

The application is deployed using Render. Environment variables are configured on the hosting platform, and the secret key is not stored in the public repository.

**Health Check:** https://jrba-fullstack-412623149024.onrender.com/api/health

The free hosting setup uses temporary SQLite storage. Data may reset after a restart or redeployment unless persistent storage is configured.

**Evidence:**
- Insert Render environment-variable screenshot with secrets hidden.
- Insert health API response screenshot.

## 5. Bug Fix Summary

The hardest bug was the closing-time validation issue. A one-hour booking starting at 9 PM was incorrectly rejected. I identified the issue in the time validation condition and changed it to allow bookings ending exactly at 10 PM. I added a test to verify the correction.

All 13 Python tests and 5 JavaScript tests passed. The latest GitHub Actions workflow also completed successfully.

**Evidence:** Insert the green GitHub Actions screenshot here.

## 6. Next Improvements

1. Integrate a persistent database to prevent data loss after server restarts.
2. Add email notifications for successful bookings and cancellations.

## 7. AI Use Declaration

I used ChatGPT to understand errors, improve code, create test cases and prepare documentation. I tested the suggested changes and modified the code based on the actual test results.