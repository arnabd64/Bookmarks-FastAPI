import logging

from fastapi import FastAPI, status
from fastapi.requests import Request
from fastapi.responses import PlainTextResponse
from sqlalchemy.exc import IntegrityError

from app.exceptions import ItemNotFound
from app.lifespan import lifespan
from app.middleware import CorrelationId, IPDetector, LoggingMiddleware
from app.router import router

app = FastAPI(lifespan=lifespan)

logger = logging.getLogger("error")

app.add_middleware(LoggingMiddleware, included=["/bookmarks"])
app.add_middleware(CorrelationId)
app.add_middleware(IPDetector)
app.include_router(router)


@app.get("/", response_class=PlainTextResponse)
def root():
    return "FastAPI is Running!!"


@app.exception_handler(ItemNotFound)
async def handle_itemnotfound(request: Request, e: ItemNotFound):
    logger.error("Bookmark(s) not Found", extra={"id": e.id, "error": "ItemNotFound"})
    return PlainTextResponse(
        "Bookmark(s) not Found", status_code=status.HTTP_404_NOT_FOUND
    )


@app.exception_handler(IntegrityError)
async def handle_integrity(request: Request, e: IntegrityError):
    logger.error("Failed database integrity", extra={"error": "IntegrityError"})
    return PlainTextResponse("Duplicate Entry", status_code=status.HTTP_409_CONFLICT)
