import tornado.web

from common.constants.http_status import HttpStatus
from common.utils.api_response import BaseHandler
from config.env import env
from routes.index import get_routes


class NotFoundHandler(BaseHandler):
    """Fallback handler returning standardized JSON 404 for unknown routes."""

    async def get(self, *_args: str) -> None:
        self.send_error(HttpStatus.NOT_FOUND, reason=f"Route '{self.request.path}' not found")

    async def post(self, *_args: str) -> None:
        self.send_error(HttpStatus.NOT_FOUND, reason=f"Route '{self.request.path}' not found")

    async def patch(self, *_args: str) -> None:
        self.send_error(HttpStatus.NOT_FOUND, reason=f"Route '{self.request.path}' not found")

    async def delete(self, *_args: str) -> None:
        self.send_error(HttpStatus.NOT_FOUND, reason=f"Route '{self.request.path}' not found")


def create_app() -> tornado.web.Application:
    """Create and configure the Tornado Application instance."""
    return tornado.web.Application(
        handlers=get_routes(),
        default_handler_class=NotFoundHandler,
        debug=env.APP_DEBUG,
    )
