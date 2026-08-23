from fastapi import FastAPI

from app.database import Base, engine
from app.routers import auth, tasks, users

# Creates tables automatically if they don't exist yet.
# (For a project this size, plain create_all is enough - no Alembic needed here.)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Task Management REST API",
    description="A backend API for task creation, assignment, and status tracking, "
    "with JWT-based authentication and role-based access control.",
    version="1.0.0",
)

app.include_router(auth.router)
app.include_router(tasks.router)
app.include_router(users.router)


@app.get("/", tags=["Health"])
def health_check():
    return {"status": "ok", "message": "Task Management API is running"}
