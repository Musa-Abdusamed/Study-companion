
from contextlib import asynccontextmanager

from fastapi import FastAPI

from backend.app.config import settings
from backend.app.database import Base, engine

# Import models so SQLAlchemy registers their tables
from backend.app import models

# Import all route modules
from backend.app.routes import (
    home,
    health,
    auth,
    courses,
    documents,
    chat,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title=settings.PROJECT_NAME,
    description=settings.PROJECT_DESCRIPTION,
    version=settings.PROJECT_VERSION,
    debug=settings.DEBUG,
    lifespan=lifespan,
)


# Register routers
app.include_router(home.router, prefix=settings.API_PREFIX)
app.include_router(health.router, prefix=settings.API_PREFIX)
app.include_router(auth.router, prefix=settings.API_PREFIX)
app.include_router(courses.router, prefix=settings.API_PREFIX)
app.include_router(documents.router, prefix=settings.API_PREFIX)
app.include_router(chat.router, prefix=settings.API_PREFIX)


print("\n========== OPENAPI PATHS ==========")

for path, methods in app.openapi()["paths"].items():
    print(path, list(methods.keys()))

print("==================================\n")
