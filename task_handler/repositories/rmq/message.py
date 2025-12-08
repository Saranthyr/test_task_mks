import json
from typing import Any, Awaitable, Callable

from aio_pika import DeliveryMode, Message, RobustChannel
from aio_pika.abc import AbstractIncomingMessage


class MessageRepository:
    def __init__(self, *, channel: RobustChannel, max_priority: int) -> None:
        self._channel = channel
        self._max_priority = max_priority
        
    async def consume(
        self,
        *,
        callback: Callable[[AbstractIncomingMessage], Awaitable[None]],
        queue_name: str = "jobs",
        prefetch: int = 10,
    ):
        await self._channel.set_qos(prefetch_count=prefetch)
        queue = await self._channel.declare_queue(
            queue_name,
            durable=True,
            arguments={"x-max-priority": self._max_priority},
        )
        await queue.consume(callback)
