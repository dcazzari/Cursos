# youtube-comment-bot

A continuous service that publishes comments on YouTube videos. Users register
comment templates and the channels they want to target; a background worker
polls those channels for new uploads and posts the registered comments on behalf
of a connected Google/YouTube account.

## How it works

```
┌────────────┐     register users / channels / comments      ┌────────────┐
│  FastAPI   │◄───────────────────────────────────────────── │   client   │
│    API     │                                                └────────────┘
│            │  connect account (OAuth2)  ┌──────────────────────────────┐
│            │ ─────────────────────────► │ Google OAuth / YouTube Data  │
└─────┬──────┘                            │           API v3             │
      │ shares DB                         └──────────────▲───────────────┘
┌─────▼──────┐   every N minutes: find new videos,       │ commentThreads.insert
│ APScheduler│   post pending comments, log results ─────┘
│   worker   │
└─────┬──────┘
┌─────▼──────┐
│ PostgreSQL │  users, youtube_accounts, channels, comments, post_logs
└────────────┘
```

- **Publishing requires OAuth2**, not just an API key: each user connects their
  Google account (`GET /auth/connect/{user_id}` → consent → `/auth/callback`),
  and the refresh token is stored to post as that account.
- The worker de-duplicates via `post_logs` (unique on `comment_id` + `video_id`),
  so a comment is posted at most once per video.

## ⚠️ Usage / policy note

Automated or repetitive commenting can be treated as spam under the
[YouTube API Services Terms](https://developers.google.com/youtube/terms/api-services-terms-of-service)
and get the account restricted. Use only for legitimate engagement (e.g. your
own channels). Defaults include a per-account throttle
(`MIN_SECONDS_BETWEEN_POSTS`). The default API quota (~10k units/day) allows
roughly 200 comments/day (`commentThreads.insert` costs ~50 units each).

## Setup

1. **Google Cloud**: create a project, enable **YouTube Data API v3**, configure
   the OAuth consent screen, and create an **OAuth client ID** of type *Web
   application* with redirect URI `http://localhost:8000/auth/callback`.
2. Copy env and fill credentials:
   ```bash
   cp .env.example .env   # set GOOGLE_CLIENT_ID / GOOGLE_CLIENT_SECRET
   ```
3. Run with Docker (API + PostgreSQL):
   ```bash
   docker compose up --build
   ```
   Or locally:
   ```bash
   pip install -r requirements-dev.txt
   uvicorn app.main:app --reload
   ```

API docs: http://localhost:8000/docs

## Typical flow

```bash
# 1. Register a user
curl -X POST localhost:8000/users -H 'content-type: application/json' \
  -d '{"email":"me@example.com"}'          # -> {"id":1,...}

# 2. Connect the YouTube account (open in a browser)
open http://localhost:8000/auth/connect/1

# 3. Add a target channel
curl -X POST localhost:8000/users/1/channels -H 'content-type: application/json' \
  -d '{"youtube_channel_id":"UCxxxx","title":"Some channel"}'   # -> {"id":10,...}

# 4. Register a comment for that channel
curl -X POST localhost:8000/users/1/comments -H 'content-type: application/json' \
  -d '{"text":"Loved this!","channel_ids":[10]}'

# 5. Inspect what was posted
curl localhost:8000/users/1/logs
```

The worker runs automatically every `POLL_INTERVAL_MINUTES`.

## Development

```bash
pip install -r requirements-dev.txt
ruff check .
pytest
```

Tests use a throwaway SQLite database and fake the YouTube service, so they need
no network access or real credentials.
