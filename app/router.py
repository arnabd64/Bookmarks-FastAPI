from typing import Annotated

from fastapi import Depends, status
from fastapi.routing import APIRouter
from sqlmodel.orm.session import Session

from app.service import BookmarkService
from database import get_session
from database.models import Bookmark, BookmarkCreate

router = APIRouter(prefix="/bookmarks", tags=["Bookmarks"])


@router.get("/", response_model=list[Bookmark])
def get_all_bookmarks(session: Annotated[Session, Depends(get_session)]):
    service = BookmarkService(session)
    response = service.list()
    return response


@router.get("/{id}", response_model=list[Bookmark])
def get_bookmark_by_id(id: int, session: Annotated[Session, Depends(get_session)]):
    service = BookmarkService(session)
    response = service.list(id)
    return response


@router.post("/", status_code=status.HTTP_204_NO_CONTENT)
def add_bookmark(
    bookmark: BookmarkCreate, session: Annotated[Session, Depends(get_session)]
):
    service = BookmarkService(session)
    service.create(bookmark)


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_bookmark_by_id(id: int, session: Annotated[Session, Depends(get_session)]):
    service = BookmarkService(session)
    service.delete(id)


@router.patch("/{id}", status_code=status.HTTP_204_NO_CONTENT)
def update_bookmark(
    id: int, bookmark: BookmarkCreate, session: Annotated[Session, Depends(get_session)]
):
    service = BookmarkService(session)
    service.update(id, bookmark)
