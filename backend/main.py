from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.auth.routes import router as auth_router
from app.api.partners.routes import router as partners_router
from app.api.entities.routes import router as entities_router
from app.api.feature_suggestions.routes import router as feature_suggestions_router
from app.core.database import init_db

app = FastAPI(
    title="Partner Management API",
    description="API for managing partners and user authentication",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth_router)
app.include_router(partners_router)
app.include_router(entities_router)
app.include_router(feature_suggestions_router)


@app.on_event("startup")
def on_startup():
    """Initialize database on startup"""
    init_db()


@app.get("/")
def root():
    return {
        "message": "Partner Management API",
        "docs": "/docs"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
