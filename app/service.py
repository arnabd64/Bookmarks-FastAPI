from sqlmodel import delete, select, update
from sqlmodel.orm.session import Session

from app.exceptions import ItemNotFound
from database.models import Bookmark, BookmarkCreate


class BookmarkService:
    def __init__(self, session: Session) -> None:
        self.session = session

    def create(self, bookmark: BookmarkCreate):
        db_bookmark = Bookmark(url=bookmark.url, name=bookmark.name)
        self.session.add(db_bookmark)
        self.session.commit()

    def list(self, id: int | None = None) -> list[Bookmark]:
        # build query
        query = select(Bookmark)
        if id is not None:
            query = query.where(Bookmark.id == id)

        # execute query
        bookmarks = self.session.scalars(query).fetchall()

        # Only treat empty results as 404 when filtering by a specific ID.
        # An empty table on "list all" should return 200 [].
        if len(bookmarks) == 0 and id is not None:
            raise ItemNotFound(id=id)

        return bookmarks

    def update(self, id: int, bookmark: BookmarkCreate):
        # build query
        query = (
            update(Bookmark)
            .where(Bookmark.id == id)
            .values(**bookmark.model_dump(exclude_none=True))
        )

        # execute and check that a row was actually updated
        result = self.session.execute(query)
        if result.rowcount == 0:
            raise ItemNotFound(id=id)
        self.session.commit()

    def delete(self, id: int):
        # query
        query = delete(Bookmark).where(Bookmark.id == id)

        # execute and check that a row was actually deleted
        result = self.session.execute(query)
        if result.rowcount == 0:
            raise ItemNotFound(id=id)
        self.session.commit()
