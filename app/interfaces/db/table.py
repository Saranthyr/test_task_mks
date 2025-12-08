from typing import Any
from uuid import UUID


class TableInterface:
    async def create(self, *, name: str, description: str|None, priority: int, status: int):
        raise NotImplementedError
    
    async def read(self, *, id: UUID) -> Any:
        raise NotImplementedError
        
    async def update(self, *, id: UUID, values: dict[str, Any]):
        raise NotImplementedError
        
    async def delete(self, *, id: UUID):
        raise NotImplementedError
        
    async def read_all(self, *, params: Any) -> Any:
        raise NotImplementedError
        
