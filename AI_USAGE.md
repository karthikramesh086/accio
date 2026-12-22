# AI Usage Log

## AI Tools Used

- ChatGPT: Development assistance
- Google Gemini: Application AI functionality

## Development Assistance

ChatGPT was used to assist with:

- Django project architecture
- Database model design
- REST API implementation
- WebSocket communication
- Cricket simulation logic
- Authentication and authorization
- Redis integration
- Docker configuration
- Frontend development
- Automated test creation
- Debugging and documentation

## Runtime AI Features

Google Gemini is integrated for:

- Ball-by-ball cricket commentary
- Match question answering
- Fan chat moderation

## Human Involvement

The developer configured the local environment,
executed commands, integrated generated code,
tested application functionality, investigated errors
and managed the GitHub repository.

## AI Limitations

AI-generated responses may contain inaccuracies.

Stored match data is supplied to the AI model
to reduce unsupported claims.

API quotas and service availability can affect
AI commentary and question answering.

The application uses basic commentary as a fallback
when enhanced AI commentary is unavailable.

## Credential Handling

API credentials must be supplied through environment
variables and must not be included in the public repository.

## AI Quota Management

- Equivalent delivery outcomes reuse cached AI commentary.
- Successful commentary is cached for seven days.
- New commentary requests have a fixed-window budget of 300 requests per 24 hours.
- HTTP 429 triggers a shared Redis cooldown of 15 minutes.
- Chat moderation rejects requests with HTTP 503 when AI is unavailable.
- Basic fallback commentary is not AI-generated.

The latest Gemini connectivity test returned HTTP 429.
Full live AI integration retesting remains pending.
