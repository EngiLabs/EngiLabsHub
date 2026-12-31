from aiogram import Router
from aiogram import F
from aiogram.types import Message, CallbackQuery
from aiogram.filters.command import Command
from aiogram.fsm.context import FSMContext
from asyncio import to_thread

from scripts.PID import *
from json import dumps

from os import getenv as getenvy
from subprocess import run as subprocess_run
from dotenv import load_dotenv as load_dotenvy

from factorio_rcon import RCONClient, RCONConnectError


from .states import TURNOFF, CLI
from .keyboards import TURNOFF_k


import logging
from scripts.logs import log_wrap
logger = logging.getLogger(__name__)
log = log_wrap(logger, outer_level="factorio", outer_level_color="yellow")

rtr = Router(name="factorio")

load_dotenvy(".envy")
RCON_HOST = getenvy("FACTORIO_RCON_CLIENT")
RCON_PORT = int(getenvy("FACTORIO_RCON_PORT"))
RCON_PASSWORD = getenvy("FACTORIO_RCON_PASSWORD")

def _send_rcon(cmd: str) -> str | None:
    try:
        with RCONClient(RCON_HOST, RCON_PORT, RCON_PASSWORD) as client:
            result = client.send_command(cmd)
            return "" if result is None else result
    except (RCONConnectError, ConnectionRefusedError, TimeoutError, OSError) as e:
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
                    separators=(', ', ': ')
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



@rtr.message(Command("factorio_turn_off"))
@log("turn_off_request", "dim red")
async def turn_off(message: Message, state: FSMContext):
    await state.set_state(TURNOFF.PROCEED)
    await message.answer("you are going to turn off the factorio server\nwould you like to proceed?", reply_markup=TURNOFF_k)


@rtr.callback_query(TURNOFF.PROCEED, F.data == "TURNOFF:okay_go")
@log("turn_off_proceed", "dim green")
async def turn_off_proceed(callback: CallbackQuery, state: FSMContext):
    result = await to_thread(_send_rcon, "/quit")
    if result is None:
        await callback.message.edit_text(callback.message.text + "\n> TURNOFF:okay_go\n\nfactorio server is not online")
    else:
        await callback.message.edit_text(callback.message.text + "\n> TURNOFF:okay_go\n\nfactorio server is gonna be offline soon")
    await callback.answer()
    await state.clear()


@rtr.callback_query(TURNOFF.PROCEED, F.data == "TURNOFF:nevermind")
@log("turn_off_cancel", "dim yellow")
async def turn_off_cancel(callback: CallbackQuery, state: FSMContext):
    await callback.message.edit_text(callback.message.text + "\n> TURNOFF:nevermind\n\nleaving it for now...")
    await callback.answer()
    await state.clear()



@rtr.message(Command("factorio_startup"))
@log("startup", "bright yellow")
async def startup(message: Message):
    factorio_pids = find_process("factorio")
    if len(factorio_pids) > 0:
        await message.answer("factorio server is already online")
    else:
        await message.answer("factorio server is preparing...")
        result = subprocess_run(["systemctl", "--user", "start", "factorio"], check=True)
        await message.answer(f"systemctl command executed with exit code {result.returncode}")



async def _do_cli_send(message: Message, state: FSMContext, parsed_message: list[str]) -> None:
    await state.clear()
    result = await to_thread(_send_rcon, " ".join(parsed_message[1:]))
    if result is None:
        await message.answer("factorio server is not online")
    else:
        await message.answer(f"a command has been executed and returned the following data: {result}")


@rtr.message(Command("factorio_cli"))
@log("cli", "dim yellow")
async def cli(message: Message, state: FSMContext):
    parsed_message = message.text.split()
    if len(parsed_message) < 2:
        await state.set_state(CLI.AWAITING)
        await message.answer("type the command below")
    else:
        await _do_cli_send(message, state, parsed_message)


@rtr.message(F.text, CLI.AWAITING)
@log("cli_input", "dim yellow")
async def cli_input(message: Message, state: FSMContext):
    await _do_cli_send(message, state, message.text.split())
