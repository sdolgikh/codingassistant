from contextlib import asynccontextmanager
from collections.abc import AsyncGenerator

from fastapi import FastAPI
from fastapi.responses import RedirectResponse

from backend.dashboard.database import engine
from backend.dashboard.routers import pipelines, pipeline_templates


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncGenerator[None, None]:
    yield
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
]


@app.get("/", include_in_schema=False)
async def redirect_main_to_docs():
    return RedirectResponse(url='/docs', status_code=302)


@app.get("/health", tags=["System"], operation_id='healthcheck')
async def health_check():
    return {"status": "ok"}
