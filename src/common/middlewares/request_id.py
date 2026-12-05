import uuid

import tornado.web

REQUEST_ID_HEADER = "X-Request-Id"


def assign_request_id(handler: tornado.web.RequestHandler) -> str:
    """Resolve incoming X-Request-Id or generate a new UUIDv4 and attach it to the response."""
    incoming = handler.request.headers.get(REQUEST_ID_HEADER, "").strip()
    request_id = incoming if incoming else str(uuid.uuid4())
    handler.set_header(REQUEST_ID_HEADER, request_id)
    return request_id
