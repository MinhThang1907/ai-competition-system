from fastapi import FastAPI
from app.routes import submissions

app = FastAPI(title="AI Competition Backend")

app.include_router(submissions.router, prefix="/api")
