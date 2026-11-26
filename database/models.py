from datetime import datetime

from sqlmodel import Field, SQLModel, func


class Bookmark(SQLModel, table=True):
    __tablename__ = "bookmarks"

    id: int | None = Field(primary_key=True)
    url: str = Field(unique=True)
    name: str = Field(index=True)
    created_on: datetime | None = Field(default_factory=func.now)
