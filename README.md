# Live Deployment

https://accio-production-5cdeb2b9.up.railway.app/

# ACCIO - Krikbuzz Live

A real-time cricket intelligence platform developed for
the AccioJob India AI Open competition.

## Features

- Live cricket scoreboard and ball-by-ball feed
- Automatic continuous cricket simulation
- Persistent delivery sequence numbers
- WebSocket reconnection and missed-ball recovery
- Fan and admin authentication
- Next-over run predictions and automatic scoring
- Prediction leaderboard
- Real-time fan chat
- Redis-based chat rate limiting
- Gemini AI chat moderation
- Asynchronous AI commentary
- AI-powered Ask the Match
- Responsive web interface

## Technology Stack

- Python and Django
- Django REST Framework
- Django Channels and Daphne
- PostgreSQL
- Redis
- Google Gemini
- HTML, CSS and JavaScript
- Docker Compose
- GitHub Actions

## Local Setup

Requirements: Git, Docker and Docker Compose.

1. Clone the repository:

   git clone https://github.com/karthikramesh086/accio.git

2. Enter the project directory:

   cd accio

3. Create .env from .env.example:

   Copy-Item .env.example .env

4. Configure the environment variables, including
   PostgreSQL password, Django secret and Gemini API key.

5. Start the application:

   docker compose up -d --build

6. Open the application:

   http://127.0.0.1:8001/

The demo simulator starts automatically.

## Mandatory Feature Status

| Requirement | Status |
|---|---|
| M1 Authentication and roles | Implemented |
| M2 Live feed and scoreboard | Implemented |
| M3 WebSocket and reconnection | Local tests passed |
| M4 Predictions and leaderboard | Implemented |
| M5 Fan chat and moderation | Rate limiting verified; live AI moderation retest pending |
| M6 AI commentary and Q&A | Implemented; live retest blocked by Gemini quota |
| M7 Responsive interface | Implemented; accessibility review pending |

## API Endpoints

| Method | Endpoint |
|---|---|
| GET | /api/health |
| POST | /api/auth/signup |
| POST | /api/auth/login |
| GET | /api/matches |
| GET | /api/matches/:id/balls?since=0 |
| POST | /api/matches/:id/predictions |
| GET | /api/matches/:id/leaderboard |
| POST | /api/matches/:id/chat |
| POST | /api/matches/:id/ask |
| POST | /api/matches/:id/simulate |

WebSocket:

    /ws?matchId=demo&since=0

## Testing

    docker compose exec web python manage.py test --noinput

Verified local results:

- Automated tests: 57 passed
- Concurrent WebSocket clients: 50/50 successful
- Maximum client delivery spread: 136 milliseconds
- Ordered delivery: Passed
- Reconnection and missed-ball recovery: Passed
- 90-second idle WebSocket connection: Passed
- Five-message chat rate limit: Passed
- Ten-second rate-limit recovery: Passed

Delivery spread is not absolute server-to-client latency.

## Documentation

- ARCHITECTURE.md - System architecture and trade-offs
- AI_USAGE.md - AI usage and limitations
- PERFORMANCE.md - Verified performance results
- .env.example - Environment configuration template

## Known Limitations

- Public deployment verification is pending.
- AI functionality depends on Gemini availability and quota. The latest live request returned HTTP 429.
- Basic commentary is retained if AI generation fails.
- Large-scale production performance has not been validated.
- Evaluator accounts can be created using create_demo_users.

## Author

Karthik P R
Computer Science and Engineering Graduate

## Disclaimer

All cricket match data is simulated for demonstration.

## Evaluator Test Accounts

Create dedicated demonstration accounts:

    docker compose exec web python manage.py create_demo_users

Enter passwords when prompted.

| Email | Role |
|---|---|
| fan@example.com | Fan |
| admin@example.com | Application Admin |

The admin account has application-level permissions only.
Passwords are configured during setup and are not stored
in the source code.


## Final Testing - 25 December 2026

- Django system check: No issues identified.
- Automated tests: 57 out of 57 passed.
- Failed tests: 0.
- Test execution time: 18.597 seconds.
- Test database created and removed successfully.
- Local automated testing completed successfully.
