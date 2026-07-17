"""OAuth2 endpoints to connect a user's YouTube account.

Flow:
  GET /auth/connect/{user_id}  -> redirects to Google's consent screen
  GET /auth/callback           -> Google redirects here; we store the tokens
"""

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app import crud, models, youtube
from app.config import get_settings
from app.database import get_db

router = APIRouter(prefix="/auth", tags=["auth"])


def _require_oauth_configured() -> None:
    settings = get_settings()
    if not settings.google_client_id or not settings.google_client_secret:
        raise HTTPException(
            status.HTTP_503_SERVICE_UNAVAILABLE,
            "Google OAuth is not configured (set GOOGLE_CLIENT_ID/GOOGLE_CLIENT_SECRET)",
        )


@router.get("/connect/{user_id}")
def connect(user_id: int, db: Session = Depends(get_db)):
    _require_oauth_configured()
    if crud.get_user(db, user_id) is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found")
    url = youtube.authorization_url(state=str(user_id))
    return RedirectResponse(url)


@router.get("/callback")
def callback(
    state: str = Query(...),
    code: str | None = Query(default=None),
    error: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    _require_oauth_configured()
    if error:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, f"Authorization failed: {error}")
    if not code:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Missing authorization code")

    try:
        user_id = int(state)
    except ValueError:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Invalid state") from None

    user = crud.get_user(db, user_id)
    if user is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found")

    creds = youtube.exchange_code(code)
    snap = youtube.snapshot_credentials(creds)

    account = user.youtube_account or models.YouTubeAccount(user_id=user.id)
    account.access_token = snap.access_token
    account.refresh_token = snap.refresh_token or account.refresh_token
    account.token_expiry = snap.token_expiry
    if user.youtube_account is None:
        db.add(account)
    db.commit()
    return {"detail": "YouTube account connected", "user_id": user_id}
