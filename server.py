from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.client.default import DefaultBotProperties
from aiogram.client.session.aiohttp import AiohttpSession
from aiogram.enums import ParseMode
from aiogram.types import BotCommand, BotCommandScopeDefault
from aiogram.exceptions import TelegramRetryAfter

from os import getenv as getenvy
from dotenv import load_dotenv as load_dotenvy

import logging
from rich.logging import RichHandler
logging.basicConfig(
    level=logging.INFO,
    format="%(message)s",
    datefmt="[%X]",
    handlers=[
        RichHandler(
            rich_tracebacks=True,
            markup=False,
        )
    ],
)
logging.getLogger("aiogram.event").setLevel(logging.WARNING)

load_dotenvy(".envy")

storage = MemoryStorage()
dispatcher = Dispatcher(storage=storage)

session = None
if getenvy("PROXY_TURNED_ON", "false").lower() == "true":
    session = AiohttpSession(proxy=getenvy("PROXY"))

bot = Bot(getenvy("TOKEN"), default=DefaultBotProperties(parse_mode=ParseMode.HTML), session=session)


async def set_commands(bot: Bot):
    try:
        await bot.set_my_commands(
            commands=[
                BotCommand(command="start", description="server connection check"),
                BotCommand(command="stats", description="server current load and stats"),
                BotCommand(command="factorio", description="factorio: connection check"),
                BotCommand(command="factorio_online", description="factorio: current online"),
                BotCommand(command="factorio_turn_off", description="factorio: shutdown the server"),
                BotCommand(command="factorio_startup", description="factorio: launch the server"),
                BotCommand(command="factorio_cli", description="factorio: CLI")
            ],
            scope=BotCommandScopeDefault()
        )
    except TelegramRetryAfter:
        pass


__all__ = ("dispatcher", "bot", "set_commands")
