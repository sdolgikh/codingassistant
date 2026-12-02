from fastapi import FastAPI
from fastapi.responses import RedirectResponse


app = FastAPI(
    title="Dashboard API",
    description="API for the Dashboard",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
)

tags = [
    {"name": "System", "description": "System endpoints"},
]


@app.get("/", include_in_schema=False)
async def redirect_main_to_docs():
    return RedirectResponse(url='/docs', status_code=302)


@app.get("/health", tags=["System"], operation_id='healthcheck')
async def health_check():
    return {"status": "ok"}
