from datetime import datetime, timezone

from app import youtube


class _Executable:
    def __init__(self, result):
        self._result = result

    def execute(self):
        return self._result


class _Resource:
    def __init__(self, result):
        self._result = result

    def list(self, **_kwargs):
        return _Executable(self._result)

    def insert(self, **_kwargs):
        return _Executable(self._result)


class FakeService:
    def __init__(self, *, channels=None, playlist_items=None, insert=None):
        self._channels = channels
        self._playlist_items = playlist_items
        self._insert = insert

    def channels(self):
        return _Resource(self._channels)

    def playlistItems(self):  # noqa: N802 - mirrors googleapiclient API
        return _Resource(self._playlist_items)

    def commentThreads(self):  # noqa: N802 - mirrors googleapiclient API
        return _Resource(self._insert)


def test_parse_ts_handles_z_suffix():
    assert youtube._parse_ts("2024-01-01T00:00:00Z") == datetime(
        2024, 1, 1, tzinfo=timezone.utc
    )
    assert youtube._parse_ts("not-a-date") is None


def test_get_uploads_playlist_id():
    service = FakeService(
        channels={"items": [{"contentDetails": {"relatedPlaylists": {"uploads": "UU123"}}}]}
    )
    assert youtube.get_uploads_playlist_id(service, "UC123") == "UU123"


def test_get_uploads_playlist_id_empty():
    service = FakeService(channels={"items": []})
    assert youtube.get_uploads_playlist_id(service, "UC123") is None


def test_list_recent_videos_filters_by_published_after():
    service = FakeService(
        playlist_items={
            "items": [
                {
                    "contentDetails": {
                        "videoId": "new1",
                        "videoPublishedAt": "2024-06-02T00:00:00Z",
                    },
                    "snippet": {"title": "New"},
                },
                {
                    "contentDetails": {
                        "videoId": "old1",
                        "videoPublishedAt": "2024-05-01T00:00:00Z",
                    },
                    "snippet": {"title": "Old"},
                },
            ]
        }
    )
    cutoff = datetime(2024, 6, 1, tzinfo=timezone.utc)
    videos = youtube.list_recent_videos(service, "UU123", cutoff)
    assert [v["video_id"] for v in videos] == ["new1"]


def test_post_comment_returns_id():
    service = FakeService(insert={"id": "comment-xyz"})
    assert youtube.post_comment(service, "vid1", "hi") == "comment-xyz"
