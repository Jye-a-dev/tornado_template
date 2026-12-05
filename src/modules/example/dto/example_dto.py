from pydantic import BaseModel, Field


class CreateExampleDto(BaseModel):
    """Payload for creating a new Example."""

    name: str = Field(..., min_length=2, max_length=100, description="Unique example name")
    description: str | None = Field(
        default=None,
        max_length=500,
        description="Optional description",
    )
    is_active: bool = Field(default=True, description="Whether the example is active")


class UpdateExampleDto(BaseModel):
    """Payload for partially updating an existing Example."""

    name: str | None = Field(default=None, min_length=2, max_length=100)
    description: str | None = Field(default=None, max_length=500)
    is_active: bool | None = Field(default=None)


class ExampleQueryDto(BaseModel):
    """Query parameters for listing Examples."""

    page: int = Field(default=1, ge=1)
    limit: int = Field(default=20, ge=1, le=100)
    search: str | None = Field(default=None, max_length=100)


class ExampleIdParamDto(BaseModel):
    """Path parameter validation for Example ID."""

    example_id: str = Field(..., min_length=1, max_length=64)
