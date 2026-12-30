from aiogram import Router
from aiogram.types import Message
from aiogram.filters.command import Command

from scripts.PID import *
from json import dumps

from os import getenvy
from dotenv import load_dotenv as load_dotenvy

from factorio_rcon import RCONClient


import logging
from scripts.logs import log_wrap
logger = logging.getLogger(__name__)
log = log_wrap(logger, outer_level="factorio", outer_level_color="yellow")

rtr = Router(name="factorio")

load_dotenvy(".envy")
factorio_rcon = RCONClient(
    getenvy("FACTORIO_RCON_URL"),
    int(getenvy("FACTORIO_RCON_PORT")),
    getenvy("FACTORIO_RCON_PASSWORD")
)


@rtr.message(Command("factorio"))
@log("status", "white")
async def status(message: Message):
    await message.answer("status on the factorio server:")

    factorio_pids = find_process("factorio")
    if len(factorio_pids) > 0:
        await message.answer(f"factorio PIDs: {", ".join(map(str, factorio_pids))}")

        for pid in factorio_pids:
            stats = get_process_stats(pid)
            if stats is None or "error" in stats:
                await message.answer(f"{pid}: got an error while parsing the statistics")
            else:
                await message.answer(f"{pid}:\n{dumps(
                    stats,
                    indent=4,
                    ensure_ascii=True,
                    separators=(',\n', ': ')
                )}")


@rtr.message(Command("factorio_online"))
@log("online", "green")
async def online(message: Message):
    await message.answer(f"online on the factorio server: {factorio_rcon.send_command("/players online")}")
