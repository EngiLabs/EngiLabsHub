from aiogram import Router
from aiogram import F as mF
from aiogram.types import Message
from aiogram.filters.command import Command, CommandStart


rtr = Router(name="base")


@rtr.message(CommandStart())
async def start(message: Message):
    await message.answer("hi, the server is online")
