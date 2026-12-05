import time

from tornado.routing import Rule, URLSpec

from common.swagger.openapi import get_swagger_routes
from common.utils.api_response import BaseHandler
from config.env import env
from modules.example.routes.example_routes import get_example_routes

APP_START_TIME = time.monotonic()
APP_VERSION = "0.1.0"


class HealthHandler(BaseHandler):
    """Health check endpoint handler."""

    async def get(self) -> None:
        uptime_seconds = round(time.monotonic() - APP_START_TIME, 3)
        await self.send_success(
            data={
                "status": "ok",
                "uptime": uptime_seconds,
                "environment": env.APP_ENV,
                "version": APP_VERSION,
            },
            message="Service is healthy",
        )


def get_routes() -> list[Rule]:
    """Assemble all application routes."""
    api_prefix = env.API_PREFIX.rstrip("/")
    routes: list[Rule] = [
        URLSpec(rf"{api_prefix}/health/?", HealthHandler),
        *get_example_routes(api_prefix),
    ]

    for pattern, handler_cls, kwargs in get_swagger_routes():
        routes.append(URLSpec(pattern, handler_cls, kwargs))

    return routes
