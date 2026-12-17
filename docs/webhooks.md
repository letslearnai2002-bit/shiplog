# Release webhooks (planned)

ShipLog will post a message to Slack (or any URL) when a release is published.

## Settings

Add these to your `.env` (and document them in `.env.example`):

| Name | What it is | Example |
|---|---|---|
| `SHIPLOG_WEBHOOK_URL` | Where to send the message | `https://hooks.slack.com/services/T000/B000/XXXX` |
| `SHIPLOG_WEBHOOK_SECRET` | Shared secret used to sign each message | `change-me` |
| `SHIPLOG_WEBHOOK_TIMEOUT` | Seconds to wait before giving up | `5` |

## Message format

```json
{"project": "aurora", "version": "1.10.0", "url": "http://localhost:8000/projects/aurora"}
```

The `X-ShipLog-Signature` header holds an HMAC-SHA256 of the body, made with the secret.
