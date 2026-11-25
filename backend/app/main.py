
from fastapi import FastAPI

app = FastAPI(
    title="Task Runner API",
    description="API for scheduling and executing distributed tasks.",
    version="0.1.0",
)


@app.get("/health")
async def health_check():
    return {"status": "healthy"}