# NEXOS Gateway — Prototype

Status: Prototype / Not production-ready.

## Current behavior
- Binds to 127.0.0.1:8765.
- GET /health returns gateway status.
- POST /task accepts a bearer-token authenticated task.
- Generates a local token at ~/.config/nexus/gateway.token.
- Appends accepted tasks to ~/.config/nexus/inbox.jsonl.

## Important limitations
- This prototype uses a standalone JSONL inbox.
- It is NOT integrated with the NEXOS Core task inbox or Worker.
- It does not provide HTTPS by itself.
- Cloudflare Tunnel is not configured or started by this code.
- No Worker, Dispatcher, Watchdog, or task execution is activated.

Do not expose this service publicly until authentication,
transport security, request validation, replay protection,
audit logging, and integration with the canonical task queue
have been reviewed and tested.

## Local validation
Run:
    python -m py_compile gateway.py

Never commit gateway.token, GitHub tokens, API keys, or logs.
