# AGENTS.md — Tornado 6.x Native Asyncio Template

## Architecture & Conventions

- **Stack**: Python 3.12+, Tornado 6.x (native `asyncio`), Pydantic v2, `pydantic-settings`, `apispec` (OpenAPI 3.1), self-hosted `swagger-ui-dist`.
- **Async Rules**: ALWAYS use `async def get/post/patch/delete` with `asyncio`. NEVER use `@tornado.gen.coroutine`, `yield` generators, old callback patterns, or blocking I/O on the IOLoop.
- **Typing**: Use modern Python 3.12+ syntax (`list[T]`, `dict[K, V]`, `X | None`). Strict `mypy` (`strict = true`) and `ruff` checks must pass before commit.
- **Validation & Errors**: Validate all request bodies, query params, and path params via Pydantic v2 DTOs. Raise `AppError` subclasses for domain/HTTP errors; let `BaseHandler.write_error` serialize standardized JSON responses.

## Directory Layout

- `src/config/env.py`: Fail-fast environment validation via `pydantic-settings`.
- `src/common/`: Shared constants, `AppError`, `RequestID` & security/rate-limit helpers, OpenAPI 3.1 + Swagger UI, `ApiResponse`, structured logger.
- `src/modules/<feature>/`: Modular feature slice (`controllers/`, `dto/`, `entities/`, `routes/`, `services/`).
- `src/routes/index.py`: Central route registry combining health, Swagger, and module routes.
- `src/app.py` & `src/main.py`: `tornado.web.Application` factory and `asyncio` entrypoint.

## Quality Gates

- `npm run type-check`: Runs `uv run mypy src`.
- `npm run lint`: Runs `uv run ruff check src` and `uv run ruff format --check src`.
- `npm run build`: Compiles bytecode (`python -m compileall src`) and verifies OpenAPI spec generation.
- `npm run format`: Formats Python (`ruff format`) and config/docs (`prettier`).

## Environment & Ports

- Default port in `.env` is `3000`. NEVER hardcode ports or commit `.env`.
- Keep `.env.example` synchronized with `src/config/env.py`.
