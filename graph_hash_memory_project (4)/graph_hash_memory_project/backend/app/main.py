from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import routes
from app.core.config import config

app = FastAPI(
    title=config.PROJECT_NAME,
    version=config.VERSION,
    description="Graph-Based Knowledge Memory and Hash-Indexed Retrieval Framework"
)

# CORS Middleware
origins = [
    "http://localhost:5173",  # Vite default
    "http://localhost:3000",
    "*"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API router
app.include_router(routes.router)

@app.get("/")
def root():
    return {"message": "Graph+Hash Memory API"}
