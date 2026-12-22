# ACCIO - Cricket Intelligence Platform

## 1. System Overview

ACCIO is a real-time cricket intelligence platform featuring
live scores, ball-by-ball commentary, over predictions,
fan chat, leaderboards and AI-powered match assistance.

The demonstration uses simulated cricket data.

## 2. Architecture Diagram

```mermaid
flowchart TD
    A[Mobile and Desktop Browser] --> B[Daphne ASGI Server]
    B --> C[Django REST Framework]
    B --> D[Django Channels]
    C --> E[PostgreSQL]
    D --> F[Redis Channel Layer]
    G[Automatic Ball Simulator] --> E
    G --> F
    G --> H[Background AI Worker]
    H --> I[Gemini API]
    H --> E
    H --> F
    C --> I
```

## 3. Technology Stack

- Frontend: HTML, CSS and JavaScript
- Backend: Python and Django
- REST API: Django REST Framework
- Real-time communication: Django Channels and WebSockets
- Database: PostgreSQL
- Channel layer and rate limiting: Redis
- Authentication: JWT and Django sessions
- Artificial intelligence: Google Gemini
- Application server: Daphne
- Containerization: Docker Compose
- Version control and CI: GitHub and GitHub Actions

## 4. Data Model

| Entity | Responsibility |
|---|---|
| User | Authentication and fan/admin roles |
| Match | Current score, innings, target and match cycle |
| Ball | Persistent delivery history and sequence number |
| Prediction | Legacy match winner predictions |
| OverPrediction | Cycle-aware over predictions and points |
| MatchResult | Legacy match result |
| ChatMessage | Persistent fan chat messages |

## 5. Real-Time Data Flow

1. The automatic simulator generates cricket deliveries.
2. Each delivery is persisted in PostgreSQL.
3. Redis distributes update notifications.
4. Django Channels delivers ball events to connected clients.
5. The background AI worker generates enhanced commentary.
6. Commentary is persisted and broadcast separately.
7. The simulator starts a new match cycle after completion.

## 6. Reconnection Strategy

Every ball has an increasing sequence number.

The client maintains its last received sequence number.
After reconnection, the client supplies that sequence number
to the WebSocket server.

The server retrieves missed deliveries from PostgreSQL
in sequence order before continuing live updates.

## 7. AI Safety and Reliability

Gemini receives stored match information for commentary
and question answering.

Prompts instruct the model not to invent statistics.
Unavailable information should be acknowledged.

AI commentary runs in a bounded background worker pool
so that model response times do not block ball generation.

Basic commentary remains available when AI generation fails.

AI moderation checks fan chat before messages are accepted.

Prompt-based safeguards reduce hallucination risk but do
not guarantee factual accuracy.

## 8. Security

- Password hashing through Django authentication
- JWT authentication for API clients
- Server-side role-based authorization
- CSRF protection for browser session requests
- WebSocket origin validation
- Redis-based chat rate limiting
- Environment variables for sensitive credentials
- Server-side prediction locking and validation

## 9. Engineering Trade-offs

PostgreSQL is the persistent source of truth.

Redis provides communication across application processes.

The current replay implementation queries PostgreSQL
for each connected client. This is simple and reliable
at demonstration scale but creates database overhead.

AI commentary uses a bounded worker pool to protect
the simulator from excessive AI requests. Some deliveries
may retain basic commentary when the queue is saturated.

## 10. Scaling to 100,000 Fans

The current implementation is not validated for this scale.

A production architecture would require:

- Multiple ASGI application instances
- Load-balanced WebSocket connections
- Shared Redis infrastructure
- Cached score snapshots
- Direct event fan-out without per-client database queries
- Partitioned match event history
- Dedicated background AI workers
- Monitoring, metrics and distributed tracing

## 11. Testing

The project includes automated Django tests covering
authentication, cricket simulation, predictions,
scorecards, analytics and admin API permissions.

The latest confirmed automated test run passed 57 tests.

Separate scripts are provided for 50-client WebSocket
testing and missed-delivery recovery.

Local testing passed with 50 concurrent clients, 136 ms maximum delivery spread and complete missed-ball recovery. Public deployment testing remains pending.

## 12. Future Improvements

- Push notifications for wickets
- Progressive Web App support
- Offline scorecards
- Voice-based match questions
- AI innings summaries
- Large-scale performance optimization
- Production monitoring and alerting

## 13. Reliability and AI Availability

Production Redis channel connections use an unrestricted
socket read timeout to support idle WebSocket connections.

A 90-second idle connection test passed locally.

Redis also provides AI commentary caching, request budgeting
and a shared cooldown when the AI provider returns HTTP 429.

Chat moderation fails closed when AI is unavailable.
Fallback commentary preserves the live feed but does not
replace verified AI-generated commentary.
