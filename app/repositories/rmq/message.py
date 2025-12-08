import json
from typing import Any

from aio_pika import DeliveryMode, Message, RobustChannel

class MessageRepository:
    def __init__(self, *, channel, max_priority) -> None:
        self._channel: RobustChannel = channel
        self._max_priority = max_priority

    def _encode(self, payload: Any) -> tuple[bytes, str]:
        return (json.dumps(payload, ensure_ascii=False).encode("utf-8"), "application/json; charset=utf-8")
    
    async def send(self, *, payload: Any, priority: int):
        body, content_type = self._encode(payload)
        
        async with self._channel as ch:
            await ch.declare_queue(
                "jobs",
                durable=True,
                arguments={"x-max-priority": self._max_priority}
            )
            
            msg = Message(
                body,
                content_type=content_type,
                delivery_mode=DeliveryMode.PERSISTENT,
                priority=priority
            )
            
            await ch.default_exchange.publish(msg, routing_key="jobs")