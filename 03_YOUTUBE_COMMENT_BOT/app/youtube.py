"""Thin wrapper around the YouTube Data API v3 and the OAuth2 flow.

Publishing a comment requires acting on behalf of a real Google account, so an
API key is not enough: each user connects their account through the OAuth2
authorization-code flow and we store the resulting refresh token.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build

from app.config import get_settings

API_SERVICE_NAME = "youtube"
API_VERSION = "v3"


@dataclass
class ConnectedAccount:
    """Snapshot of OAuth token material for a connected account."""

    access_token: str | None
    refresh_token: str | None
    token_expiry: datetime | None
    google_email: str | None = None
    channel_title: str | None = None


def _client_config() -> dict:
    settings = get_settings()
    return {
        "web": {
            "client_id": settings.google_client_id,
            "client_secret": settings.google_client_secret,
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "redirect_uris": [settings.google_redirect_uri],
        }
    }


def build_flow(state: str | None = None) -> Flow:
    settings = get_settings()
    flow = Flow.from_client_config(
        _client_config(),
        scopes=settings.oauth_scopes,
        state=state,
    )
    flow.redirect_uri = settings.google_redirect_uri
    return flow


def authorization_url(state: str) -> str:
    flow = build_flow(state=state)
    url, _ = flow.authorization_url(
        access_type="offline",
        include_granted_scopes="true",
        prompt="consent",
    )
    return url


def exchange_code(code: str) -> Credentials:
    flow = build_flow()
    flow.fetch_token(code=code)
    return flow.credentials


def credentials_from_account(account: ConnectedAccount) -> Credentials:
    settings = get_settings()
    return Credentials(
        token=account.access_token,
        refresh_token=account.refresh_token,
        token_uri="https://oauth2.googleapis.com/token",
        client_id=settings.google_client_id,
        client_secret=settings.google_client_secret,
        scopes=settings.oauth_scopes,
        expiry=_naive_utc(account.token_expiry),
    )


def _naive_utc(dt: datetime | None) -> datetime | None:
    # google.oauth2 credentials expect a naive UTC datetime for expiry.
    if dt is None:
        return None
    if dt.tzinfo is not None:
        return dt.astimezone(timezone.utc).replace(tzinfo=None)
    return dt


def snapshot_credentials(creds: Credentials) -> ConnectedAccount:
    expiry = creds.expiry
    if expiry is not None and expiry.tzinfo is None:
        expiry = expiry.replace(tzinfo=timezone.utc)
    return ConnectedAccount(
        access_token=creds.token,
        refresh_token=creds.refresh_token,
        token_expiry=expiry,
    )


def ensure_fresh(creds: Credentials) -> Credentials:
    if not creds.valid and creds.refresh_token:
        creds.refresh(Request())
    return creds


def build_service(creds: Credentials):
    return build(API_SERVICE_NAME, API_VERSION, credentials=creds, cache_discovery=False)


def get_uploads_playlist_id(service, channel_id: str) -> str | None:
    response = (
        service.channels()
        .list(part="contentDetails", id=channel_id)
        .execute()
    )
    items = response.get("items", [])
    if not items:
        return None
    return items[0]["contentDetails"]["relatedPlaylists"]["uploads"]


def list_recent_videos(
    service, uploads_playlist_id: str, published_after: datetime | None
) -> list[dict]:
    """Return [{'video_id', 'published_at', 'title'}] for the playlist's latest page."""
    response = (
        service.playlistItems()
        .list(part="contentDetails,snippet", playlistId=uploads_playlist_id, maxResults=50)
        .execute()
    )
    if published_after is not None and published_after.tzinfo is None:
        published_after = published_after.replace(tzinfo=timezone.utc)
    videos: list[dict] = []
    for item in response.get("items", []):
        content = item.get("contentDetails", {})
        video_id = content.get("videoId")
        published_raw = content.get("videoPublishedAt") or item.get("snippet", {}).get(
            "publishedAt"
        )
        if not video_id or not published_raw:
            continue
        published_at = _parse_ts(published_raw)
        if (
            published_after is not None
            and published_at is not None
            and published_at <= published_after
        ):
            continue
        videos.append(
            {
                "video_id": video_id,
                "published_at": published_at,
                "title": item.get("snippet", {}).get("title"),
            }
        )
    return videos


def post_comment(service, video_id: str, text: str) -> str:
    """Publish a top-level comment and return the created comment id."""
    body = {
        "snippet": {
            "videoId": video_id,
            "topLevelComment": {"snippet": {"textOriginal": text}},
        }
    }
    response = service.commentThreads().insert(part="snippet", body=body).execute()
    return response["id"]


def _parse_ts(raw: str) -> datetime | None:
    try:
        return datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except (ValueError, AttributeError):
        return None
