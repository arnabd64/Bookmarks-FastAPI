"""
Module: database.__init__
"""

import logging
import time

from sqlalchemy import event
from sqlmodel import create_engine
from sqlmodel.orm.session import Session

from database.models import SQLModel

query_logger = logging.getLogger("app.db.queries")

engine = create_engine("sqlite:///app.db")


@event.listens_for(engine, "before_cursor_execute")
def _before_execute(conn, cursor, statement, parameters, context, executemany):
    conn.info.setdefault("query_start", []).append(time.perf_counter())


@event.listens_for(engine, "after_cursor_execute")
def _after_execute(conn, cursor, statement, parameters, context, executemany):
    start = conn.info["query_start"].pop()
    duration_ms = round((time.perf_counter() - start) * 1000, 2)
    query_logger.info(
        "%s",
        " ".join(statement.split()),  # collapse whitespace/newlines
        extra={
            "duration_ms": duration_ms,
            "params": list(parameters),
            "executemany": executemany,
        },
    )


def init_db():
    SQLModel.metadata.create_all(bind=engine)


def get_session():
    with Session(engine) as session:
        try:
            yield session

        except Exception as e:
            session.rollback()
            raise
