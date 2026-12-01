
from fastapi import FastAPI

from app.api.routes import (
    applications,
    health,
)

app = FastAPI(
    title="Task Runner API",
    description="API for scheduling and executing distributed tasks.",
    version="0.1.0",
)

app.include_router(health.router)
app.include_router(applications.router)