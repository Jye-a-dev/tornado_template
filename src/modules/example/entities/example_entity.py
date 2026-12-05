from datetime import datetime

from pydantic import BaseModel


class ExampleEntity(BaseModel):
    """Domain entity representing an Example resource."""

    id: str
    name: str
    description: str | None = None
    is_active: bool = True
    created_at: datetime
    updated_at: datetime
