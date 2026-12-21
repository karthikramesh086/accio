# ACCIO — Cricket Intelligence Platform

ACCIO is a full-stack cricket intelligence platform
built using Django, Django REST Framework, WebSockets,
PostgreSQL, Redis and Docker.

## Features

- Real-time cricket scoreboard
- Ball-by-ball commentary
- Cricket match simulation
- User registration and authentication
- JWT authentication
- Real-time fan chat
- Match winner predictions
- Prediction leaderboard
- Cricket analytics
- Advanced scorecards
- REST API integration
- Docker containerization
- Automated testing

## Technology Stack

| Layer | Technology |
|-------|------------|
| Backend | Python, Django |
| API | Django REST Framework |
| Frontend | HTML, CSS, JavaScript |
| Real-time | Django Channels, WebSockets |
| Database | PostgreSQL, SQLite |
| Cache | Redis |
| Containerization | Docker, Docker Compose |
| Testing | Django Test Framework |
| CI/CD | GitHub Actions |

## Architecture

Browser
  -> Django / Daphne
  -> Django REST Framework
  -> PostgreSQL

WebSocket Client
  -> Django Channels
  -> Redis Channel Layer

## Docker Setup

1. Clone the repository.
2. Copy .env.example to .env.
3. Configure the environment variables.
4. Start the application:

    docker compose up --build -d

5. Open http://127.0.0.1:8001/

## Testing

Run the automated test suite:

    docker compose exec web python manage.py test

## Project Status

- 44 automated tests passing locally in Docker.
- PostgreSQL and Redis integration completed.
- Docker infrastructure completed.
- Cloud deployment planned.

## Author

Karthik P R

Computer Science and Engineering Graduate
Python Full Stack Developer

## Disclaimer

ACCIO is an educational cricket intelligence project.
Simulated match data is not official live cricket data.