"""
awailable RICH colors, bright_*-comptible:
black (0), red (1), green (2), yellow (3), blue (4), magenta (5), cyan (6), white (7)
"""


from aiogram.types import CallbackQuery, Message, TelegramObject
from collections.abc import Awaitable, Callable
from typing import Any, Protocol

from functools import wraps
import logging

from rich.markup import escape


Handler = Callable[..., Awaitable[Any]]
class LogDecoratorFactory(Protocol):
    def __call__(self, label: str, color: str) -> Callable[[Handler], Handler]: ...


def _extract_user_id(args: tuple[Any, ...], kwargs: dict[str, Any]) -> int | str:
    event = args[0] if args else kwargs.get("event") or kwargs.get("message") or kwargs.get("callback")
    if isinstance(event, (Message, CallbackQuery)) and event.from_user:
        return event.from_user.id
    if isinstance(event, TelegramObject):
        user = getattr(event, "from_user", None)
        if user is not None:
            return user.id
    return "unknown"


def log_wrap(
        logger: logging.Logger, *,
        outer_level: str | None = None,
        outer_level_color: str | None = None
) -> LogDecoratorFactory:
    def outer_wrap(label: str, color: str ) -> Callable[[Handler], Handler]:
        label = escape(str(label)).upper()
        if outer_level is None:
            label_constructor = f"[ [{color}]{label}[/] ]"
            error_constructor = f"[ [bold red]{label}[/] ]"
        else:
            label_constructor = f"[ [bright_{outer_level_color}]{outer_level}[/]:[{color}]{label}[/] ]"
            error_constructor = f"[ [bright_{outer_level_color}]{outer_level}[/]:[bold red]{label}[/] ]"

        def decorator(func: Callable[..., Awaitable[Any]]) -> Handler:

            @wraps(func)
            async def inner_wrap(*args: Any, **kwargs: Any) -> Any:
                user_id = _extract_user_id(args, kwargs)
                logger.info(
                    f"{label_constructor} | [cyan]UID:{user_id}[/]",
                    extra={"markup": True, "highlighter": None}
                )
                try:
                    return await func(*args, **kwargs)
                except Exception as e:
                    logger.exception(
                        f"{error_constructor} | [cyan]UID:{user_id}[/] | [dim]{escape(repr(e.args))}[/]",
                        extra={"markup": True, "highlighter": None}
                    )
                    raise

            return inner_wrap

        return decorator

    return outer_wrap


__all__ = ("log_wrap",)
