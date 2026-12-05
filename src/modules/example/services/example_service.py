import asyncio
import uuid
from datetime import UTC, datetime

from common.exceptions.app_error import ConflictError, NotFoundError
from modules.example.dto.example_dto import CreateExampleDto, ExampleQueryDto, UpdateExampleDto
from modules.example.entities.example_entity import ExampleEntity


class ExampleService:
    """Async in-memory service managing Example resources."""

    def __init__(self) -> None:
        self._lock = asyncio.Lock()
        now = datetime.now(UTC)
        seed_id = str(uuid.uuid4())
        self._store: dict[str, ExampleEntity] = {
            seed_id: ExampleEntity(
                id=seed_id,
                name="Sample Example",
                description="Initial seeded example resource",
                is_active=True,
                created_at=now,
                updated_at=now,
            )
        }

    async def list_examples(self, query: ExampleQueryDto) -> tuple[list[ExampleEntity], int]:
        """Return paginated examples and total matching count."""
        async with self._lock:
            items = list(self._store.values())

        if query.search:
            needle = query.search.lower()
            items = [
                item
                for item in items
                if needle in item.name.lower()
                or (item.description is not None and needle in item.description.lower())
            ]

        total = len(items)
        start = (query.page - 1) * query.limit
        end = start + query.limit
        return items[start:end], total

    async def get_example_by_id(self, example_id: str) -> ExampleEntity:
        """Retrieve a single example by ID or raise NotFoundError."""
        async with self._lock:
            entity = self._store.get(example_id)
        if entity is None:
            raise NotFoundError(f"Example '{example_id}' not found")
        return entity

    async def create_example(self, dto: CreateExampleDto) -> ExampleEntity:
        """Create a new example, enforcing unique name."""
        async with self._lock:
            for existing in self._store.values():
                if existing.name.lower() == dto.name.lower():
                    raise ConflictError(f"Example with name '{dto.name}' already exists")

            now = datetime.now(UTC)
            entity = ExampleEntity(
                id=str(uuid.uuid4()),
                name=dto.name,
                description=dto.description,
                is_active=dto.is_active,
                created_at=now,
                updated_at=now,
            )
            self._store[entity.id] = entity
            return entity

    async def update_example(self, example_id: str, dto: UpdateExampleDto) -> ExampleEntity:
        """Partially update an existing example."""
        async with self._lock:
            entity = self._store.get(example_id)
            if entity is None:
                raise NotFoundError(f"Example '{example_id}' not found")

            if dto.name is not None:
                for other_id, other in self._store.items():
                    if other_id != example_id and other.name.lower() == dto.name.lower():
                        raise ConflictError(f"Example with name '{dto.name}' already exists")

            update_data = dto.model_dump(exclude_unset=True)
            updated = entity.model_copy(
                update={
                    **update_data,
                    "updated_at": datetime.now(UTC),
                }
            )
            self._store[example_id] = updated
            return updated

    async def delete_example(self, example_id: str) -> None:
        """Delete an example by ID or raise NotFoundError."""
        async with self._lock:
            if example_id not in self._store:
                raise NotFoundError(f"Example '{example_id}' not found")
            del self._store[example_id]


example_service = ExampleService()
