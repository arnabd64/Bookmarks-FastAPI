from datetime import datetime

from sqlmodel import Field, SQLModel, func


class Bookmark(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    url: str = Field(unique=True)
    name: str = Field(index=True)
    created_on: datetime | None = Field(default_factory=func.now)


class BookmarkCreate(SQLModel):
    """Request schema for creating/updating a bookmark.

    Keeps ``id`` and ``created_on`` out of the request body so that Pydantic
    can enforce ``url`` and ``name`` as truly required fields before the
    payload ever reaches the database layer.
    """

    url: str
    name: str
