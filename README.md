# jrba-fullstack-412623149024
# Aadukalam Sports Arena

A web application for booking sports courts, checking available slots, and managing bookings.

## Live Link

https://jrba-fullstack-412623149024.onrender.com

## How to Run

1. Install Python.
2. Install the required packages:

```bash
pip install -r requirements.txt
```

3. Run the application:

```bash
python app.py
```

4. Open http://127.0.0.1:5000 in your browser.

## Environment Variables

| Variable | Description | Example |
|---|---|---|
| APP_ENV | Application environment | development |
| SECRET_KEY | Flask session security key | dev-only-secret |
| DATABASE_PATH | SQLite database location | arena.db |

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | /api/health | Check application status |
| GET | /api/courts | Get all active courts |
| GET | /api/courts/{id} | Get court details |
| GET | /api/courts/{id}/slots | Get available slots |
| POST | /api/auth/register | Register a user |
| POST | /api/auth/login | Log in |
| POST | /api/auth/logout | Log out |
| GET | /api/auth/me | Get logged-in user |
| POST | /api/bookings | Create a booking |
| GET | /api/bookings/mine | View own bookings |
| POST | /api/bookings/{id}/cancel | Cancel a booking |
| GET | /api/admin/bookings | View all bookings (staff only) |