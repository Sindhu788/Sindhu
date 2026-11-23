"""uvicorn entry point: `python -m uvicorn demo_mirror.main:app`. Creating the app runs the startup guard, so a process without
DEMO_MODE=1, or with any real-system variable in its environment, exits here (names only are logged)."""
from demo_mirror.app import create_app

app = create_app()
