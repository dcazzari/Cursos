from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import crud, schemas
from app.database import get_db

router = APIRouter(prefix="/users/{user_id}/channels", tags=["channels"])


def _get_user_or_404(db: Session, user_id: int):
    user = crud.get_user(db, user_id)
    if user is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found")
    return user


@router.post("", response_model=schemas.ChannelOut, status_code=status.HTTP_201_CREATED)
def add_channel(user_id: int, data: schemas.ChannelCreate, db: Session = Depends(get_db)):
    user = _get_user_or_404(db, user_id)
    try:
        return crud.create_channel(db, user, data)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status.HTTP_409_CONFLICT, "Channel already registered for this user"
        ) from None


@router.get("", response_model=list[schemas.ChannelOut])
def list_channels(user_id: int, db: Session = Depends(get_db)):
    _get_user_or_404(db, user_id)
    return crud.list_channels(db, user_id)


@router.delete("/{channel_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_channel(user_id: int, channel_id: int, db: Session = Depends(get_db)):
    _get_user_or_404(db, user_id)
    channel = crud.get_channel(db, channel_id)
    if channel is None or channel.user_id != user_id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Channel not found")
    crud.delete_channel(db, channel)
