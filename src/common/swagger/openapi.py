import json
from pathlib import Path
from typing import Any

import tornado.web
from apispec import APISpec

from common.utils.api_response import BaseHandler
from config.env import BASE_DIR, env
from modules.example.dto.example_dto import CreateExampleDto, UpdateExampleDto
from modules.example.entities.example_entity import ExampleEntity

SWAGGER_DIST_DIR = BASE_DIR / "node_modules" / "swagger-ui-dist"


def _clean_pydantic_schema(schema: dict[str, Any]) -> dict[str, Any]:
    """Strip nested $defs from Pydantic v2 JSON schema for OpenAPI components."""
    cleaned = dict(schema)
    cleaned.pop("$defs", None)
    return cleaned


def build_openapi_spec() -> dict[str, Any]:
    """Build OpenAPI 3.1.0 specification using apispec and Pydantic v2 schemas."""
    spec = APISpec(
        title="Tornado 6.x Native Asyncio API",
        version="0.1.0",
        openapi_version="3.1.0",
        info={
            "description": (
                "Production-ready Tornado 6.x API with native asyncio, "
                "Pydantic v2 validation, and self-hosted Swagger UI."
            ),
        },
        servers=[{"url": env.APP_URL, "description": f"{env.APP_ENV} server"}],
    )

    spec.components.security_scheme(
        "bearerAuth",
        {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
            "description": "Enter JWT Bearer token",
        },
    )

    for model in (CreateExampleDto, UpdateExampleDto, ExampleEntity):
        schema = model.model_json_schema(ref_template="#/components/schemas/{model}")
        spec.components.schema(model.__name__, _clean_pydantic_schema(schema))

    api_prefix = env.API_PREFIX.rstrip("/")

    spec.path(
        path=f"{api_prefix}/health",
        operations={
            "get": {
                "tags": ["Health"],
                "summary": "Health check",
                "description": "Return service health, uptime, environment, and version.",
                "responses": {
                    "200": {
                        "description": "Service is healthy",
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "success": {"type": "boolean", "example": True},
                                        "data": {
                                            "type": "object",
                                            "properties": {
                                                "status": {"type": "string", "example": "ok"},
                                                "uptime": {"type": "number", "example": 12.34},
                                                "environment": {
                                                    "type": "string",
                                                    "example": "development",
                                                },
                                                "version": {"type": "string", "example": "0.1.0"},
                                            },
                                        },
                                        "message": {
                                            "type": "string",
                                            "example": "Service is healthy",
                                        },
                                        "timestamp": {"type": "string", "format": "date-time"},
                                    },
                                }
                            }
                        },
                    }
                },
            }
        },
    )

    spec.path(
        path=f"{api_prefix}/examples",
        operations={
            "get": {
                "tags": ["Examples"],
                "summary": "List examples",
                "security": [{"bearerAuth": []}],
                "parameters": [
                    {
                        "name": "page",
                        "in": "query",
                        "required": False,
                        "schema": {"type": "integer", "minimum": 1, "default": 1},
                    },
                    {
                        "name": "limit",
                        "in": "query",
                        "required": False,
                        "schema": {"type": "integer", "minimum": 1, "maximum": 100, "default": 20},
                    },
                    {
                        "name": "search",
                        "in": "query",
                        "required": False,
                        "schema": {"type": "string"},
                    },
                ],
                "responses": {
                    "200": {
                        "description": "Paginated list of examples",
                        "content": {
                            "application/json": {
                                "schema": {
                                    "type": "object",
                                    "properties": {
                                        "success": {"type": "boolean"},
                                        "data": {
                                            "type": "array",
                                            "items": {"$ref": "#/components/schemas/ExampleEntity"},
                                        },
                                        "message": {"type": "string"},
                                        "timestamp": {"type": "string", "format": "date-time"},
                                    },
                                }
                            }
                        },
                    }
                },
            },
            "post": {
                "tags": ["Examples"],
                "summary": "Create example",
                "security": [{"bearerAuth": []}],
                "requestBody": {
                    "required": True,
                    "content": {
                        "application/json": {
                            "schema": {"$ref": "#/components/schemas/CreateExampleDto"}
                        }
                    },
                },
                "responses": {
                    "201": {
                        "description": "Example created",
                        "content": {
                            "application/json": {
                                "schema": {"$ref": "#/components/schemas/ExampleEntity"}
                            }
                        },
                    },
                    "409": {"description": "Duplicate example name"},
                    "422": {"description": "Validation error"},
                },
            },
        },
    )

    spec.path(
        path=f"{api_prefix}/examples/{{id}}",
        operations={
            "get": {
                "tags": ["Examples"],
                "summary": "Get example by ID",
                "security": [{"bearerAuth": []}],
                "parameters": [
                    {
                        "name": "id",
                        "in": "path",
                        "required": True,
                        "schema": {"type": "string"},
                    }
                ],
                "responses": {
                    "200": {
                        "description": "Example found",
                        "content": {
                            "application/json": {
                                "schema": {"$ref": "#/components/schemas/ExampleEntity"}
                            }
                        },
                    },
                    "404": {"description": "Example not found"},
                },
            },
            "patch": {
                "tags": ["Examples"],
                "summary": "Update example by ID",
                "security": [{"bearerAuth": []}],
                "parameters": [
                    {
                        "name": "id",
                        "in": "path",
                        "required": True,
                        "schema": {"type": "string"},
                    }
                ],
                "requestBody": {
                    "required": True,
                    "content": {
                        "application/json": {
                            "schema": {"$ref": "#/components/schemas/UpdateExampleDto"}
                        }
                    },
                },
                "responses": {
                    "200": {"description": "Example updated"},
                    "404": {"description": "Example not found"},
                    "422": {"description": "Validation error"},
                },
            },
            "delete": {
                "tags": ["Examples"],
                "summary": "Delete example by ID",
                "security": [{"bearerAuth": []}],
                "parameters": [
                    {
                        "name": "id",
                        "in": "path",
                        "required": True,
                        "schema": {"type": "string"},
                    }
                ],
                "responses": {
                    "200": {"description": "Example deleted"},
                    "404": {"description": "Example not found"},
                },
            },
        },
    )

    result: dict[str, Any] = spec.to_dict()
    return result


class OpenApiJsonHandler(BaseHandler):
    """Serve OpenAPI 3.1.0 specification JSON at /docs-json."""

    async def get(self) -> None:
        spec = build_openapi_spec()
        await self.finish(json.dumps(spec, ensure_ascii=False))


class SwaggerUiHandler(BaseHandler):
    """Serve self-hosted Swagger UI HTML using local swagger-ui-dist assets."""

    def set_default_headers(self) -> None:
        super().set_default_headers()
        self.set_header("Content-Type", "text/html; charset=utf-8")

    async def get(self) -> None:
        swagger_path = env.SWAGGER_PATH.rstrip("/") or "/docs"
        spec_url = f"{swagger_path}-json"
        assets_base = f"{swagger_path}-assets"
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Tornado API — Swagger UI</title>
  <link rel="stylesheet" href="{assets_base}/swagger-ui.css" />
  <link rel="icon" type="image/png" href="{assets_base}/favicon-32x32.png" sizes="32x32" />
</head>
<body>
  <div id="swagger-ui"></div>
  <script src="{assets_base}/swagger-ui-bundle.js"></script>
  <script src="{assets_base}/swagger-ui-standalone-preset.js"></script>
  <script>
    window.onload = function () {{
      window.ui = SwaggerUIBundle({{
        url: "{spec_url}",
        dom_id: "#swagger-ui",
        deepLinking: true,
        persistAuthorization: true,
        presets: [
          SwaggerUIBundle.presets.apis,
          SwaggerUIStandalonePreset
        ],
        layout: "StandaloneLayout"
      }});
    }};
  </script>
</body>
</html>
"""
        await self.finish(html)


def get_swagger_routes() -> list[tuple[str, type[tornado.web.RequestHandler], dict[str, Any]]]:
    """Return Swagger UI, OpenAPI JSON, and self-hosted static asset routes."""
    swagger_path = env.SWAGGER_PATH.rstrip("/") or "/docs"
    assets_dir: Path = SWAGGER_DIST_DIR
    return [
        (rf"{swagger_path}/?", SwaggerUiHandler, {}),
        (rf"{swagger_path}-json/?", OpenApiJsonHandler, {}),
        (
            rf"{swagger_path}-assets/(.*)",
            tornado.web.StaticFileHandler,
            {"path": str(assets_dir)},
        ),
    ]
