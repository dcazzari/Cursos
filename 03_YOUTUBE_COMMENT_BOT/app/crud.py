from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models, schemas

# --- Users ---------------------------------------------------------------

def create_user(db: Session, data: schemas.UserCreate) -> models.User:
    user = models.User(email=str(data.email))
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def get_user(db: Session, user_id: int) -> models.User | None:
    return db.get(models.User, user_id)


def get_user_by_email(db: Session, email: str) -> models.User | None:
    return db.scalar(select(models.User).where(models.User.email == email))


def list_users(db: Session) -> list[models.User]:
    return list(db.scalars(select(models.User)))


# --- Channels ------------------------------------------------------------

def create_channel(db: Session, user: models.User, data: schemas.ChannelCreate) -> models.Channel:
    channel = models.Channel(
        user_id=user.id,
        youtube_channel_id=data.youtube_channel_id,
        title=data.title,
    )
    db.add(channel)
    db.commit()
    db.refresh(channel)
    return channel


def get_channel(db: Session, channel_id: int) -> models.Channel | None:
    return db.get(models.Channel, channel_id)


def list_channels(db: Session, user_id: int) -> list[models.Channel]:
    return list(db.scalars(select(models.Channel).where(models.Channel.user_id == user_id)))


def active_channels(db: Session) -> list[models.Channel]:
    return list(db.scalars(select(models.Channel).where(models.Channel.active.is_(True))))


def delete_channel(db: Session, channel: models.Channel) -> None:
    db.delete(channel)
    db.commit()


# --- Comments ------------------------------------------------------------

def _resolve_channels(db: Session, user_id: int, channel_ids: list[int]) -> list[models.Channel]:
    if not channel_ids:
        return []
    channels = list(
        db.scalars(
            select(models.Channel).where(
                models.Channel.id.in_(channel_ids),
                models.Channel.user_id == user_id,
            )
        )
    )
    return channels


def create_comment(db: Session, user: models.User, data: schemas.CommentCreate) -> models.Comment:
    comment = models.Comment(user_id=user.id, text=data.text)
    comment.channels = _resolve_channels(db, user.id, data.channel_ids)
    db.add(comment)
    db.commit()
    db.refresh(comment)
    return comment


def get_comment(db: Session, comment_id: int) -> models.Comment | None:
    return db.get(models.Comment, comment_id)


def list_comments(db: Session, user_id: int) -> list[models.Comment]:
    return list(db.scalars(select(models.Comment).where(models.Comment.user_id == user_id)))


def update_comment(
    db: Session, comment: models.Comment, data: schemas.CommentUpdate
) -> models.Comment:
    if data.text is not None:
        comment.text = data.text
    if data.active is not None:
        comment.active = data.active
    if data.channel_ids is not None:
        comment.channels = _resolve_channels(db, comment.user_id, data.channel_ids)
    db.commit()
    db.refresh(comment)
    return comment


def delete_comment(db: Session, comment: models.Comment) -> None:
    db.delete(comment)
    db.commit()


# --- Post logs -----------------------------------------------------------

def already_posted(db: Session, comment_id: int, video_id: str) -> bool:
    stmt = select(models.PostLog.id).where(
        models.PostLog.comment_id == comment_id,
        models.PostLog.video_id == video_id,
    )
    return db.scalar(stmt) is not None


def record_post(
    db: Session,
    *,
    comment_id: int,
    channel_id: int,
    video_id: str,
    status: str,
    youtube_comment_id: str | None = None,
    error: str | None = None,
) -> models.PostLog:
    log = models.PostLog(
        comment_id=comment_id,
        channel_id=channel_id,
        video_id=video_id,
        status=status,
        youtube_comment_id=youtube_comment_id,
        error=error,
    )
    db.add(log)
    db.commit()
    db.refresh(log)
    return log


def list_logs(db: Session, user_id: int) -> list[models.PostLog]:
    stmt = (
        select(models.PostLog)
        .join(models.Comment, models.Comment.id == models.PostLog.comment_id)
        .where(models.Comment.user_id == user_id)
        .order_by(models.PostLog.posted_at.desc())
    )
    return list(db.scalars(stmt))
