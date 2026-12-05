# Tornado 6.x Native Asyncio API Template

Template API chuẩn production xây dựng trên **Tornado 6.x** với **native `asyncio`**, **Python 3.12+**, **Pydantic v2**, và **OpenAPI 3.1 / Swagger UI** tự host (không phụ thuộc CDN).

## Công nghệ & Phiên bản đã cài đặt

### Python (`uv` + `pyproject.toml`)

- **Python**: `3.12.16` (`>=3.12`)
- **tornado**: `6.6.2`
- **pydantic**: `2.14.4`
- **pydantic-settings**: `2.16.4`
- **python-dotenv**: `1.2.4`
- **apispec**: `6.10.1`
- **ruff** (dev): `0.17.6`
- **mypy** (dev): `2.4.1`
- **pytest** (dev): `9.2.0`
- **httpx** (dev): `0.29.0`

### Node.js Tooling & Swagger Assets (`package.json`)

- **swagger-ui-dist**: `^5.36.0`
- **prettier**: `^3.10.2`
- **husky**: `^9.1.7`
- **lint-staged**: `^17.6.3`
- **@commitlint/cli** & **@commitlint/config-conventional**: `^21.3.0`

## Kiến trúc & Quy chuẩn

- **Native Asyncio**: Toàn bộ HTTP handler sử dụng `async def get/post/patch/delete` trên event loop `asyncio` của Tornado 6.x. Không sử dụng `@tornado.gen.coroutine`, `yield` generator, callback cũ hay blocking I/O trên IOLoop.
- **Fail-fast Environment**: `src/config/env.py` nạp `.env` qua `python-dotenv` và validate qua `pydantic-settings`. Nếu thiếu hoặc sai kiểu biến môi trường, tiến trình thoát ngay với mã lỗi `1`.
- **Chuẩn hóa Response & Error**: `BaseHandler` (`src/common/utils/api_response.py`) cung cấp `send_success` và `write_error` tập trung, trả về JSON thống nhất kèm `X-Request-Id`, security headers, CORS, và sliding-window rate limiter theo IP.
- **OpenAPI 3.1 & Self-hosted Swagger UI**:
  - `GET /docs-json`: Sinh đặc tả OpenAPI 3.1.0 từ Pydantic v2 schemas bằng `apispec`.
  - `GET /docs`: Giao diện Swagger UI (hỗ trợ nút **Authorize** Bearer JWT) phục vụ hoàn toàn từ `node_modules/swagger-ui-dist`.

## Cấu trúc thư mục

```text
tornado_template/
├── .github/pull_request_template.md
├── .husky/
│   ├── commit-msg
│   └── pre-commit
├── .vscode/
│   ├── extensions.json
│   └── settings.json
├── scripts/
│   └── run.mjs
├── src/
│   ├── common/
│   │   ├── constants/http_status.py
│   │   ├── exceptions/app_error.py
│   │   ├── middlewares/
│   │   │   ├── request_id.py
│   │   │   └── security.py
│   │   ├── swagger/openapi.py
│   │   └── utils/
│   │       ├── api_response.py
│   │       └── logger.py
│   ├── config/env.py
│   ├── modules/example/
│   │   ├── controllers/example_controller.py
│   │   ├── dto/example_dto.py
│   │   ├── entities/example_entity.py
│   │   ├── routes/example_routes.py
│   │   └── services/example_service.py
│   ├── routes/index.py
│   ├── app.py
│   └── main.py
├── .env
├── .env.example
├── .gitignore
├── .nvmrc
├── .prettierrc
├── .python-version
├── AGENTS.md
├── CLAUDE.md
├── commitlint.config.js
├── package.json
└── pyproject.toml
```

## Cài đặt & Chạy dự án

```bash
# 1. Cài đặt Python dependencies
uv sync

# 2. Cài đặt Node tooling & Swagger UI assets
npm install

# 3. Kiểm tra file môi trường (.env mặc định PORT=3000)
cp .env.example .env

# 4. Chạy development server (http://localhost:3000)
npm run dev
```

## Các lệnh Quality Gates

| Lệnh                 | Mô tả                                                            |
| :------------------- | :--------------------------------------------------------------- |
| `npm run dev`        | Chạy Tornado server chế độ development (`PORT=3000`)             |
| `npm run start`      | Chạy Tornado server chế độ production                            |
| `npm run type-check` | Kiểm tra type nghiêm ngặt với `mypy --strict`                    |
| `npm run lint`       | Kiểm tra lint và format với `ruff check` + `ruff format --check` |
| `npm run build`      | Biên dịch bytecode và xác thực sinh OpenAPI 3.1 spec             |
| `npm run format`     | Tự động format Python (`ruff`) và config/docs (`prettier`)       |

## Endpoints mặc định

- `GET /api/health` — Kiểm tra trạng thái hệ thống (`status`, `uptime`, `environment`, `version`)
- `GET /api/examples` — Danh sách examples (hỗ trợ `page`, `limit`, `search`)
- `POST /api/examples` — Tạo mới example (Pydantic v2 validation)
- `GET /api/examples/{id}` — Chi tiết example theo ID
- `PATCH /api/examples/{id}` — Cập nhật một phần example theo ID
- `DELETE /api/examples/{id}` — Xóa example theo ID
- `GET /docs` — Swagger UI (self-hosted)
- `GET /docs-json` — OpenAPI 3.1.0 JSON schema
