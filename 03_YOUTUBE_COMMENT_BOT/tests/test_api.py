def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_user_channel_comment_flow(client):
    user = client.post("/users", json={"email": "a@example.com"}).json()
    uid = user["id"]
    assert user["youtube_connected"] is False

    channel = client.post(
        f"/users/{uid}/channels",
        json={"youtube_channel_id": "UC123", "title": "My Channel"},
    ).json()
    cid = channel["id"]

    resp = client.post(
        f"/users/{uid}/comments",
        json={"text": "Great video!", "channel_ids": [cid]},
    )
    assert resp.status_code == 201
    comment = resp.json()
    assert comment["channel_ids"] == [cid]

    listed = client.get(f"/users/{uid}/comments").json()
    assert len(listed) == 1

    updated = client.patch(
        f"/users/{uid}/comments/{comment['id']}",
        json={"active": False, "text": "Updated"},
    ).json()
    assert updated["active"] is False
    assert updated["text"] == "Updated"

    assert client.delete(f"/users/{uid}/comments/{comment['id']}").status_code == 204
    assert client.get(f"/users/{uid}/comments").json() == []


def test_duplicate_email_conflicts(client):
    assert client.post("/users", json={"email": "dup@example.com"}).status_code == 201
    assert client.post("/users", json={"email": "dup@example.com"}).status_code == 409


def test_duplicate_channel_conflicts(client):
    uid = client.post("/users", json={"email": "b@example.com"}).json()["id"]
    body = {"youtube_channel_id": "UCdup"}
    assert client.post(f"/users/{uid}/channels", json=body).status_code == 201
    assert client.post(f"/users/{uid}/channels", json=body).status_code == 409


def test_missing_user_returns_404(client):
    assert client.get("/users/999").status_code == 404
    assert client.get("/users/999/channels").status_code == 404


def test_auth_connect_requires_existing_user(client):
    assert client.get("/auth/connect/999", follow_redirects=False).status_code == 404
