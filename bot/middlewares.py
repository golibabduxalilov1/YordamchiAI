from typing import Any, Awaitable, Callable, Dict
from aiogram import BaseMiddleware
from aiogram.types import Message
from config import settings
from utils.security import rate_limiter


class AuthMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: Message,
        data: Dict[str, Any],
    ) -> Any:
        if event.from_user.id != settings.OWNER_USER_ID:
            return
        if not rate_limiter.is_allowed(event.from_user.id):
            await event.answer("Juda ko'p so'rov. Biroz kuting.")
            return
        return await handler(event, data)
