from pydantic import ValidationError

from common.constants.http_status import HttpStatus
from common.exceptions.app_error import ValidationAppError
from common.utils.api_response import BaseHandler, format_validation_errors
from modules.example.dto.example_dto import (
    CreateExampleDto,
    ExampleIdParamDto,
    ExampleQueryDto,
    UpdateExampleDto,
)
from modules.example.services.example_service import ExampleService, example_service


class ExampleListHandler(BaseHandler):
    """Handler for /api/examples (list and create)."""

    _service: ExampleService

    def initialize(self, service: ExampleService = example_service) -> None:
        self._service = service

    async def get(self) -> None:
        """List examples with pagination and optional search."""
        query = self.parse_query(ExampleQueryDto)
        items, total = await self._service.list_examples(query)
        await self.send_success(
            data=[item.model_dump(mode="json") for item in items],
            message="Examples retrieved successfully",
            meta={"page": query.page, "limit": query.limit, "total": total},
        )

    async def post(self) -> None:
        """Create a new example."""
        dto = self.parse_json_body(CreateExampleDto)
        created = await self._service.create_example(dto)
        await self.send_success(
            data=created.model_dump(mode="json"),
            message="Example created successfully",
            status_code=HttpStatus.CREATED,
        )


class ExampleDetailHandler(BaseHandler):
    """Handler for /api/examples/{id} (get, patch, delete)."""

    _service: ExampleService

    def initialize(self, service: ExampleService = example_service) -> None:
        self._service = service

    def _validate_id(self, example_id: str) -> str:
        try:
            return ExampleIdParamDto(example_id=example_id).example_id
        except ValidationError as exc:
            raise ValidationAppError(
                message="Invalid example ID",
                details=format_validation_errors(exc),
            ) from exc

    async def get(self, example_id: str) -> None:
        """Get a single example by ID."""
        valid_id = self._validate_id(example_id)
        entity = await self._service.get_example_by_id(valid_id)
        await self.send_success(
            data=entity.model_dump(mode="json"),
            message="Example retrieved successfully",
        )

    async def patch(self, example_id: str) -> None:
        """Partially update an example by ID."""
        valid_id = self._validate_id(example_id)
        dto = self.parse_json_body(UpdateExampleDto)
        updated = await self._service.update_example(valid_id, dto)
        await self.send_success(
            data=updated.model_dump(mode="json"),
            message="Example updated successfully",
        )

    async def delete(self, example_id: str) -> None:
        """Delete an example by ID."""
        valid_id = self._validate_id(example_id)
        await self._service.delete_example(valid_id)
        await self.send_success(
            data=None,
            message="Example deleted successfully",
        )
