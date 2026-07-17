from app import crud, models, schemas
from app.worker import run_poll_cycle


class _Executable:
    def __init__(self, result):
        self._result = result

    def execute(self):
        return self._result


class _InsertResource:
    def __init__(self, service):
        self._service = service

    def insert(self, **_kwargs):
        self._service.posted += 1
        return _Executable({"id": f"yt-comment-{self._service.posted}"})


class _ListResource:
    def __init__(self, result):
        self._result = result

    def list(self, **_kwargs):
        return _Executable(self._result)


class FakeYouTube:
    """Minimal stand-in for a googleapiclient YouTube service."""

    def __init__(self, video_ids):
        self.posted = 0
        self._channels = {
            "items": [{"contentDetails": {"relatedPlaylists": {"uploads": "UU1"}}}]
        }
        self._playlist_items = {
            "items": [
                {
                    "contentDetails": {"videoId": vid, "videoPublishedAt": "2099-01-01T00:00:00Z"},
                    "snippet": {"title": vid},
                }
                for vid in video_ids
            ]
        }

    def channels(self):
        return _ListResource(self._channels)

    def playlistItems(self):  # noqa: N802 - mirrors googleapiclient API
        return _ListResource(self._playlist_items)

    def commentThreads(self):  # noqa: N802 - mirrors googleapiclient API
        return _InsertResource(self)


def _seed(db, *, video_ids, min_delay=0):
    user = crud.create_user(db, schemas.UserCreate(email="w@example.com"))
    account = models.YouTubeAccount(user_id=user.id, refresh_token="refresh-token")
    db.add(account)
    channel = crud.create_channel(
        db, user, schemas.ChannelCreate(youtube_channel_id="UC1", title="C1")
    )
    crud.create_comment(
        db, user, schemas.CommentCreate(text="nice!", channel_ids=[channel.id])
    )
    db.commit()
    return FakeYouTube(video_ids)


def test_poll_cycle_posts_and_logs(db, monkeypatch):
    from app import config

    settings = config.get_settings()
    monkeypatch.setattr(settings, "min_seconds_between_posts", 0)

    fake = _seed(db, video_ids=["vidA", "vidB"])
    posted = run_poll_cycle(db, service_factory=lambda _account: fake)

    assert posted == 2
    logs = crud.list_logs(db, user_id=1)
    assert {log.video_id for log in logs} == {"vidA", "vidB"}
    assert all(log.status == "posted" for log in logs)


def test_poll_cycle_is_idempotent(db, monkeypatch):
    from app import config

    settings = config.get_settings()
    monkeypatch.setattr(settings, "min_seconds_between_posts", 0)

    fake = _seed(db, video_ids=["vidA"])
    assert run_poll_cycle(db, service_factory=lambda _account: fake) == 1
    # Second cycle: last_checked_at advanced and the post is already logged.
    assert run_poll_cycle(db, service_factory=lambda _account: fake) == 0
    assert len(crud.list_logs(db, user_id=1)) == 1


def test_poll_cycle_skips_users_without_connected_account(db):
    user = crud.create_user(db, schemas.UserCreate(email="noauth@example.com"))
    channel = crud.create_channel(
        db, user, schemas.ChannelCreate(youtube_channel_id="UC9", title="C9")
    )
    crud.create_comment(db, user, schemas.CommentCreate(text="hi", channel_ids=[channel.id]))

    called = False

    def factory(_account):
        nonlocal called
        called = True
        return FakeYouTube([])

    assert run_poll_cycle(db, service_factory=factory) == 0
    assert called is False
