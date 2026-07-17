"""Core polling logic: find new videos on monitored channels and post comments.

The logic is kept free of scheduler/framework concerns so it can be unit tested
by injecting a fake YouTube service via ``service_factory``.
"""

from __future__ import annotations

import logging
import time
from collections.abc import Callable
from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app import crud, models, youtube
from app.config import get_settings

logger = logging.getLogger(__name__)

ServiceFactory = Callable[[models.YouTubeAccount], object]


def _default_service_factory(account: models.YouTubeAccount) -> object:
    creds = youtube.credentials_from_account(
        youtube.ConnectedAccount(
            access_token=account.access_token,
            refresh_token=account.refresh_token,
            token_expiry=account.token_expiry,
        )
    )
    creds = youtube.ensure_fresh(creds)
    return youtube.build_service(creds)


def process_channel(
    db: Session,
    channel: models.Channel,
    service,
    now: datetime,
) -> int:
    """Post pending comments for one channel. Returns number of comments posted."""
    settings = get_settings()

    if channel.uploads_playlist_id is None:
        channel.uploads_playlist_id = youtube.get_uploads_playlist_id(
            service, channel.youtube_channel_id
        )
        if channel.uploads_playlist_id is None:
            logger.warning("No uploads playlist for channel %s", channel.youtube_channel_id)
            channel.last_checked_at = now
            db.commit()
            return 0

    published_after = channel.last_checked_at or (now - timedelta(hours=settings.lookback_hours))
    videos = youtube.list_recent_videos(service, channel.uploads_playlist_id, published_after)

    active_comments = [c for c in channel.comments if c.active]
    posted = 0
    for video in videos:
        video_id = video["video_id"]
        for comment in active_comments:
            if crud.already_posted(db, comment.id, video_id):
                continue
            try:
                yt_comment_id = youtube.post_comment(service, video_id, comment.text)
                crud.record_post(
                    db,
                    comment_id=comment.id,
                    channel_id=channel.id,
                    video_id=video_id,
                    status="posted",
                    youtube_comment_id=yt_comment_id,
                )
                posted += 1
                if settings.min_seconds_between_posts > 0:
                    time.sleep(settings.min_seconds_between_posts)
            except Exception as exc:  # noqa: BLE001 - log and continue with next comment
                logger.exception("Failed to post comment %s on %s", comment.id, video_id)
                crud.record_post(
                    db,
                    comment_id=comment.id,
                    channel_id=channel.id,
                    video_id=video_id,
                    status="error",
                    error=str(exc),
                )

    channel.last_checked_at = now
    db.commit()
    return posted


def run_poll_cycle(db: Session, service_factory: ServiceFactory = _default_service_factory) -> int:
    """Iterate over all active channels and post pending comments."""
    now = datetime.now(timezone.utc)
    total = 0
    for channel in crud.active_channels(db):
        account = channel.user.youtube_account
        if account is None or not account.refresh_token:
            logger.info("Skipping channel %s: owner has no connected account", channel.id)
            continue
        try:
            service = service_factory(account)
        except Exception:  # noqa: BLE001
            logger.exception("Could not build YouTube service for user %s", channel.user_id)
            continue
        total += process_channel(db, channel, service, now)
    return total
