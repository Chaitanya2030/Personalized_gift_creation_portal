from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from backend.routers import artwork
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="Idealake API")

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure directories exist
os.makedirs("backend/uploads", exist_ok=True)
os.makedirs("backend/generated", exist_ok=True)

# Include routers
app.include_router(artwork.router)

# Mount static files
app.mount("/generated", StaticFiles(directory="backend/generated"), name="generated")
app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")
