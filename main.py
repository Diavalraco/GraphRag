import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database import init_db
from routers.chat import router as chat_router
from routers.providers import router as providers_router
from routers.relationships import router as relationships_router
from utils.logging import configure_logging


configure_logging()
logger = logging.getLogger("credentialing")


@asynccontextmanager
async def lifespan(app: FastAPI):
    await init_db()
    logger.info("database initialized")
    yield


app = FastAPI(
    title="GraphRAG Healthcare Credentialing AI",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(providers_router)
app.include_router(relationships_router)
app.include_router(chat_router)


@app.get("/")
async def root() -> dict[str, str]:
    return {"name": "GraphRAG Healthcare Credentialing AI", "status": "ready"}


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "healthy"}
