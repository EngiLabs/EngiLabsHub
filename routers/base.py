from aiogram import Router
from aiogram.types import Message
from aiogram.filters.command import CommandStart


import logging
from scripts.logs import log_wrap
logger = logging.getLogger(__name__)
log = log_wrap(logger)

rtr = Router(name="base")


@rtr.message(CommandStart())
@log("start", "green")
async def start(message: Message):
    await message.answer("hi, the server is online")
