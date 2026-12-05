from tornado.routing import URLSpec

from modules.example.controllers.example_controller import (
    ExampleDetailHandler,
    ExampleListHandler,
)
from modules.example.services.example_service import example_service


def get_example_routes(api_prefix: str) -> list[URLSpec]:
    """Return Tornado URLSpec routes for the Example module."""
    base = api_prefix.rstrip("/")
    return [
        URLSpec(rf"{base}/examples/?", ExampleListHandler, {"service": example_service}),
        URLSpec(
            rf"{base}/examples/(?P<example_id>[^/]+)/?",
            ExampleDetailHandler,
            {"service": example_service},
        ),
    ]
