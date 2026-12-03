from collections.abc import AsyncGenerator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import RedirectResponse
from sqlalchemy.engine.interfaces import IsolationLevel
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from backend.dashboard.config import AppConfig
from backend.dashboard.routers import pipeline_templates, pipelines


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator:
    config = AppConfig.from_settings()
    engine = create_async_engine(
        config.DATABASE_URL,
        pool_pre_ping=True,
        isolation_level="SERIALIZABLE")
    app.state.main_db_session_maker = async_sessionmaker(
        engine,
        expire_on_commit=False,
    )

    try:
        yield
    finally:
        app.state.main_db_session_maker = None
        await engine.dispose()


app = FastAPI(
    title="Dashboard API",
    description="API for the Dashboard",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

app.include_router(pipeline_templates.router)
app.include_router(pipelines.router)

tags = [
    {"name": "System", "description": "System endpoints"},
    {"name": "Pipelines", "description": "Pipelines"}
]


@app.get(
    "/",
    include_in_schema=False,
    operation_id="redirect_main_to_docs",
)
async def redirect_main_to_docs():
    return RedirectResponse(url='/docs', status_code=302)


@app.get(
    "/health",
    tags=["System"],
    name="healthcheck",
    operation_id="healthcheck",
)
async def health_check():
    return {"status": "ok"}
