from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import crud, schemas
from app.database import get_db

router = APIRouter(prefix="/users/{user_id}/comments", tags=["comments"])


def _get_user_or_404(db: Session, user_id: int):
    user = crud.get_user(db, user_id)
    if user is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found")
    return user


def _to_out(comment) -> schemas.CommentOut:
    return schemas.CommentOut(
        id=comment.id,
        text=comment.text,
        active=comment.active,
        created_at=comment.created_at,
        channel_ids=[c.id for c in comment.channels],
    )


@router.post("", response_model=schemas.CommentOut, status_code=status.HTTP_201_CREATED)
def create_comment(user_id: int, data: schemas.CommentCreate, db: Session = Depends(get_db)):
    user = _get_user_or_404(db, user_id)
    return _to_out(crud.create_comment(db, user, data))


@router.get("", response_model=list[schemas.CommentOut])
def list_comments(user_id: int, db: Session = Depends(get_db)):
    _get_user_or_404(db, user_id)
    return [_to_out(c) for c in crud.list_comments(db, user_id)]


@router.patch("/{comment_id}", response_model=schemas.CommentOut)
def update_comment(
    user_id: int, comment_id: int, data: schemas.CommentUpdate, db: Session = Depends(get_db)
):
    _get_user_or_404(db, user_id)
    comment = crud.get_comment(db, comment_id)
    if comment is None or comment.user_id != user_id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Comment not found")
    return _to_out(crud.update_comment(db, comment, data))


@router.delete("/{comment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_comment(user_id: int, comment_id: int, db: Session = Depends(get_db)):
    _get_user_or_404(db, user_id)
    comment = crud.get_comment(db, comment_id)
    if comment is None or comment.user_id != user_id:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Comment not found")
    crud.delete_comment(db, comment)
