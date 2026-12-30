from aiogram import Router
from aiogram.types import Message
from aiogram.filters.command import Command
from asyncio import to_thread

from scripts.PID import *
from json import dumps

from os import getenv as getenvy
from dotenv import load_dotenv as load_dotenvy

from factorio_rcon import RCONClient


import logging
from scripts.logs import log_wrap
logger = logging.getLogger(__name__)
log = log_wrap(logger, outer_level="factorio", outer_level_color="yellow")

rtr = Router(name="factorio")

load_dotenvy(".envy")
RCON_HOST = getenvy("FACTORIO_RCON_URL")
RCON_PORT = int(getenvy("FACTORIO_RCON_PORT"))
RCON_PASSWORD = getenvy("FACTORIO_RCON_PASSWORD")

def _send_rcon(cmd: str) -> str | None:
    try:
        with RCONClient(RCON_HOST, RCON_PORT, RCON_PASSWORD) as client:
            return client.send_command(cmd)
    except (ConnectionRefusedError, TimeoutError, OSError) as e:
        logger.warning("Factorio RCON unavailable: %s", e)
        return None


@rtr.message(Command("factorio"))
@log("status", "white")
async def status(message: Message):
    factorio_pids = find_process("factorio")
    if len(factorio_pids) > 0:
        message_constructor = "status on the factorio server:\n"
        message_constructor += f"factorio PIDs: {", ".join(map(str, factorio_pids))}\n\n"

        for pid in factorio_pids:
            stats = get_process_stats(pid)
            if stats is None or "error" in stats:
                message_constructor += f"{pid}: got an error while parsing the statistics\n"
            else:
                message_constructor += f"{pid}:\n{dumps(
                    stats,
                    indent=4,
                    ensure_ascii=True,
                    separators=(',\n', ': ')
                )}\n"

        await message.answer(message_constructor)
    else:
        await message.answer("factorio server is not online")


@rtr.message(Command("factorio_online"))
@log("online", "green")
async def online(message: Message):
    result = await to_thread(_send_rcon, "/players online")
    if result is not None:
        await message.answer(f"online on the factorio server: {result}")
    else:
        await message.answer("factorio server is not online")
