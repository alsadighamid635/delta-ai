"""Run the local Delta AI API with: python -m delta_platform."""

import uvicorn

from .settings import settings


if __name__ == "__main__":
    uvicorn.run(
        "delta_platform.api:app",
        host=settings.host,
        port=settings.port,
        reload=False,
        access_log=False,
    )
