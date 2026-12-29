from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from os import getenv as getenvy
from dotenv import load_dotenv as load_dotenvy


load_dotenvy(".envy")

storage = MemoryStorage()
dispatcher = Dispatcher(storage=storage)
bot = Bot(getenvy("TOKEN"), default=DefaultBotProperties(parse_mode=ParseMode.HTML))


__all__ = ("dispatcher", "bot")
