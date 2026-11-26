"""
Module: app.lifespan
"""

import logging.config
from contextlib import asynccontextmanager
from pathlib import Path

import yaml
from fastapi import FastAPI

from database import engine, init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    # load logging configuration
    with open("./logger/log_config.yml") as yml:
        config = yaml.load(yml, yaml.SafeLoader)

    # create logs directories
    for cnf in config["handlers"].values():
        if "filename" in cnf:
            filename = Path(cnf["filename"])
            filename.parent.mkdir(parents=True, exist_ok=True)
            filename.touch()

    # init logger
    logging.config.dictConfig(config)

    # init database
    init_db()

    yield

    engine.dispose()
