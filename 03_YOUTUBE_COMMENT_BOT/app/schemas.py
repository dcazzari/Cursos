from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class UserCreate(BaseModel):
    email: EmailStr


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: EmailStr
    created_at: datetime
    youtube_connected: bool = False


class ChannelCreate(BaseModel):
    youtube_channel_id: str = Field(min_length=1, max_length=64)
    title: str | None = None


class ChannelOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    youtube_channel_id: str
    title: str | None
    active: bool
    last_checked_at: datetime | None


class CommentCreate(BaseModel):
    text: str = Field(min_length=1, max_length=10000)
    channel_ids: list[int] = Field(default_factory=list)


class CommentUpdate(BaseModel):
    text: str | None = Field(default=None, max_length=10000)
    active: bool | None = None
    channel_ids: list[int] | None = None


class CommentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    text: str
    active: bool
    created_at: datetime
    channel_ids: list[int]


class PostLogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    comment_id: int
    channel_id: int
    video_id: str
    youtube_comment_id: str | None
    status: str
    error: str | None
    posted_at: datetime
