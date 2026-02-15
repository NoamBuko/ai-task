from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from api.router import api_router
from automation.browser import browser_manager
from config import settings


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: launch browser
    await browser_manager.start()
    # Ensure screenshots directory exists
    Path(settings.SCREENSHOT_DIR).mkdir(exist_ok=True)
    yield
    # Shutdown: close browser
    await browser_manager.stop()


app = FastAPI(
    title="AutomationExercise E-Commerce Automation",
    description="Playwright-based browser automation for AutomationExercise.com e-commerce flow",
    version="2.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router)

# Serve screenshots as static files
app.mount(
    "/api/screenshots",
    StaticFiles(directory=settings.SCREENSHOT_DIR),
    name="screenshots",
)
