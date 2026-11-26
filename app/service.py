from sqlmodel import delete, select, update
from sqlmodel.orm.session import Session

from app.exceptions import ItemNotFound
from database.models import Bookmark


class BookmarkService:
    def __init__(self, session: Session) -> None:
        self.session = session

    def create(self, bookmark: Bookmark):
        self.session.add(bookmark)
        self.session.commit()

    def list(self, id: int | None = None) -> list[Bookmark]:
        # build query
        query = select(Bookmark)
        if id is not None:
            query = query.where(Bookmark.id == id)

        # execute query
        bookmarks = self.session.scalars(query).fetchall()

        if len(bookmarks) == 0:
            raise ItemNotFound(id=id)

        return bookmarks

    def update(self, id: int, bookmark: Bookmark):
        # build query
        query = update(Bookmark).where(Bookmark.id == id).values(**bookmark)

        # execute
        response = self.session.scalar(query)

    def delete(self, id: int):
        # query
        query = delete(Bookmark).where(Bookmark.id == id)

        # execute
        response = self.session.scalar(query)

        self.session.commit()
